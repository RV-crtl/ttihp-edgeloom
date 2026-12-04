"""Pin-level differential tests, also suitable for functional gate simulation."""
import sys
from pathlib import Path
import random
import cocotb
from cocotb.triggers import Timer
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from asm import assemble
from model import Machine

class Host:
    def __init__(self,d):self.d=d;self.toggle=0;self.sync=[0,0]
    async def tick(self,pins=0):
        self.d.clk.value=0;self.d.uio_in.value=pins;await Timer(25,unit='ns')
        self.d.clk.value=1;await Timer(25,unit='ns')
        old=self.sync.pop(0);self.sync.append(pins);return old
    async def reset(self):
        self.d.rst_n.value=0;self.d.ena.value=1;self.d.ui_in.value=0;self.toggle=0
        for _ in range(4):await self.tick()
        self.d.rst_n.value=1
        for _ in range(4):await self.tick()
        assert int(self.d.uo_out.value)==0 and int(self.d.uio_oe.value)==0
    async def command(self,cmd,data=0):
        self.d.ui_in.value=(self.toggle<<7)|(cmd<<4)|data
        for _ in range(3):await self.tick()
        self.toggle^=1;self.d.ui_in.value=(self.toggle<<7)|(cmd<<4)|data
        for _ in range(10):
            await self.tick()
            if int(self.d.uo_out.value)&1==self.toggle:return
        raise AssertionError('host ACK timeout')
    async def address(self,addr):
        await self.command(0,addr&15);await self.command(1,addr>>4)
    async def load(self,words,contract=None):
        await self.command(6);await self.address(0)
        for w in words:
            for shift in range(28,-1,-4):await self.command(2,(w>>shift)&15)
        if contract is not None:
            budget,allowed,od=contract;word=budget<<16|allowed<<8|od
            for shift in range(36,-1,-4):await self.command(7,(word>>shift)&15)
        await self.address(0);await self.command(3)
        assert int(self.d.uo_out.value)&2
    async def read_rx(self):
        v=0
        for i in range(4):
            await self.command(5,i);v|=(int(self.d.uo_out.value)>>4)<<(i*4)
        return v
    async def differential(self,words,stim=lambda m:0,bound=15000,contract=None):
        await self.reset();await self.load(words,contract);m=Machine(words)
        if contract is not None:m.budget,m.allowed,m.od_only=contract
        for k in range(bound):
            sampled=await self.tick(stim(m));m.step(sampled)
            status=int(self.d.uo_out.value)&14
            expected={'running':2,'done':4,'fault':8}[m.state]
            assert status==expected,(k,m.pc,status,expected)
            assert int(self.d.observed_data.value)==m.data,(k,'data')
            assert int(self.d.uio_oe.value)==m.oe,(k,'oe')
            if m.state!='running':break
        else:raise AssertionError('test cycle bound exceeded')
        assert await self.read_rx()==m.rx
        await self.command(5,10);assert int(self.d.uo_out.value)>>4==m.reason
        return m

def example(name):return assemble((ROOT/'examples'/f'{name}.asm').read_text())

@cocotb.test()
async def protocol_programs(dut):
    h=Host(dut)
    for name in ['uart','manchester']:
        assert (await h.differential(example(name))).state=='done'
    spi=example('spi')
    # A synthetic SPI slave changes MISO by counting clock rising edges.
    prev=[False];idx=[-1];bits=[1,0,1,1,0,0,1,0]
    def spi_slave(m):
        high=bool(m.data&2)
        if high and not prev[0]:idx[0]+=1
        prev[0]=high
        return (bits[max(0,min(idx[0],7))]<<3)|(m.data&m.oe)
    m=await h.differential(spi,spi_slave);assert (m.state,m.rx)==('done',0xb2)
    i2c=example('i2c');sample=next(i for i,w in enumerate(i2c) if w>>28==6)
    def ack(m):return ((~m.oe)&3)&(2 if sample-3<=m.pc<=sample else 3)
    m=await h.differential(i2c,ack);assert m.state=='done' and m.rx==0
    m=await h.differential(i2c,lambda m:(~m.oe)&3);assert m.state=='fault'
    m=await h.differential(i2c,lambda m:0);assert m.state=='fault'

@cocotb.test()
async def bounded_wait_and_invalid_programs(dut):
    h=Host(dut);rng=random.Random(2401)
    for _ in range(30):
        limit=rng.randrange(1,40);arrival=rng.randrange(0,45)
        m=await h.differential(assemble(f'wait 1 1 {limit}\nhalt'),lambda m:int(m.cycles>=arrival))
        assert m.state==('done' if arrival+2<limit else 'fault')
    for w in [0xe0000000,0x20000000,0x30000000,0x50010001,0x50000000,0x40000000]:
        assert (await h.differential([w])).state=='fault'
    assert (await h.differential(assemble('count 3\na: delay 2\nloop a\nhalt'))).cycles==11

@cocotb.test()
async def loader_and_abort(dut):
    h=Host(dut);await h.reset();await h.command(3);assert int(dut.uo_out.value)&14==8
    await h.command(6);await h.command(2,1);await h.command(3);assert int(dut.uo_out.value)&14==8
    await h.load(assemble('drive 255 85 255\nloop: jmp loop'))
    for _ in range(5):await h.tick()
    assert int(dut.uio_oe.value)==255
    await h.command(2,15);assert int(dut.uio_oe.value)==255
    await h.command(4);assert int(dut.uo_out.value)&14==0 and int(dut.uio_oe.value)==0
    await h.address(0);await h.command(3);assert int(dut.uo_out.value)&2
    dut.ena.value=0;await h.tick();assert int(dut.uio_oe.value)==0
    dut.ena.value=1;dut.ui_in.value=0;h.toggle=0
    for _ in range(4):await h.tick()
    await h.address(0);await h.command(3);assert int(dut.uo_out.value)&14==8

@cocotb.test()
async def contract_enforcement(dut):
    h=Host(dut)
    for n in [1,2,7,20,63]:
        m=await h.differential(assemble('halt' if n==1 else f'delay {n-1}\nhalt'),contract=(n,255,0))
        assert (m.state,m.cycles,m.reason)==('done',n,0)
        m=await h.differential(assemble('drive 1 1 1\nloop: jmp loop'),contract=(n,255,0))
        assert (m.state,m.cycles,m.reason)==('fault',n,4)
    for src,a,od in [('drive 1 1 1\nhalt',0,0),('drive 1 1 1\nhalt',1,1),('drive 1 0 1\nldi tx 1\nout 0 lsb 0 0 2\nhalt',1,1),('ldi tx 0\nodout 0 lsb 0 0 2\nhalt',0,0),('drive 2 0 2\nldi tx 0\nout 0 lsb 2 2 2\nhalt',3,2)]:
        m=await h.differential(assemble(src),contract=(100,a,od));assert m.reason==3
    m=await h.differential(assemble('ldi tx 2\nodout 0 lsb 0 0 3\nodout 0 lsb 0 0 3\nhalt'),contract=(20,1,1));assert m.state=='done'
    # A partial contract must block START, even with a valid word at address 0.
    await h.reset();await h.load(assemble('halt'));await h.tick()
    await h.command(7,1);await h.address(0);await h.command(3)
    assert int(dut.uo_out.value)&14==8
    await h.command(5,10);assert int(dut.uo_out.value)>>4==5
    # Attempt to rewrite the deadline during execution; command is acknowledged but ignored.
    await h.reset();await h.load(assemble('drive 1 0 1\nloop: jmp loop'),(200,1,1))
    for _ in range(10):await h.command(7,15)
    for _ in range(210):await h.tick()
    assert int(dut.uo_out.value)&14==8 and int(dut.uio_oe.value)==0
    await h.command(5,10);assert int(dut.uo_out.value)>>4==4
