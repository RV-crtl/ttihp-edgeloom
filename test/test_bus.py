"""Independent wire-level checks. No Machine/model import or expected PC dependence."""
from pathlib import Path
import sys
import cocotb
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from asm import assemble
from test import Host

def words(name):
    return assemble((ROOT/'examples'/f'{name}.asm').read_text())

def pins(h):
    return int(h.d.observed_data.value),int(h.d.uio_oe.value)

def status(h):
    return int(h.d.uo_out.value)&14

async def reason(h):
    await h.command(5,10)
    return int(h.d.uo_out.value)>>4

async def begin(h,name,contract):
    await h.reset()
    await h.load(words(name),contract)

def bits(value,n,msb=True):
    return [(value>>i)&1 for i in (range(n-1,-1,-1) if msb else range(n))]

@cocotb.test()
async def uart_wire(dut):
    h=Host(dut)
    await begin(h,'uart',(300,1,0))
    trace=[]
    for _ in range(300):
        await h.tick()
        d,o=pins(h); trace.append((d&1,o&1))
        if status(h)!=2: break
    assert status(h)==4 and pins(h)[1]==0
    start=next(i for i,(d,o) in enumerate(trace) if o and not d)
    expected=[0]+bits(0xa5,8,False)+[1]
    for i,b in enumerate(expected):
        cell=trace[start+20*i:start+20*(i+1)]
        assert len(cell)==20 and all(o and d==b for d,o in cell),(i,b,cell)
    # Independent UART source starts at different core-cycle phases and transmits
    # complete frames; deliberately test framing, false start, and idle timeout.
    for val in (0,0xff,0x96,0xa5,0x01,0x80,0x3c,0xc3):
        for start in (21,32,47):
            await begin(h,'uart_rx',(800,0,0))
            frame=[0]+bits(val,8,False)+[1]
            for k in range(800):
                i=(k-start)//20
                line=frame[i] if 0<=i<len(frame) else 1
                await h.tick(line)
                assert pins(h)[1]==0
                if status(h)!=2:break
            assert status(h)==4,(val,start,k,await reason(h))
            assert await h.read_rx()==val<<8,(val,start)
    for name in ('framing','false_start','idle'):
        await begin(h,'uart_rx',(800,0,0))
        for k in range(800):
            if name=='framing': line=int(k<32)
            elif name=='false_start':line=int(not 32<=k<37)
            else:line=1
            await h.tick(line)
            if status(h)!=2:break
        assert status(h)==8 and pins(h)[1]==0
        assert await reason(h)==(2 if name=='idle' else 1)

@cocotb.test()
async def spi16_wire(dut):
    h=Host(dut)
    for response in (0,0xffff,0xb27c,0x1234):
        await begin(h,'spi16',(600,7,0))
        received=[]; rising=[]; falling=[]; prev_sck=0
        for k in range(600):
            d,o=pins(h)
            # Slave presents next bit during SCK low, holds it through high.
            idx=max(0,min(15,len(received)-(1 if prev_sck else 0)))
            miso=bits(response,16)[idx]
            await h.tick(miso<<3)
            d,o=pins(h)
            if status(h)==2:
                assert o&8==0
                sck=(d>>1)&1; cs=(d>>2)&1
                if sck and not prev_sck:
                    assert not cs;received.append(d&1);rising.append(k)
                if not sck and prev_sck:falling.append(k)
                if cs:assert not sck
                prev_sck=sck
            if status(h)!=2:break
        assert status(h)==4
        assert received==bits(0x96a5,16),(response,received)
        assert len(falling)==16
        assert all(b-a==16 for a,b in zip(rising,rising[1:])),rising
        assert all(b-a==8 for a,b in zip(rising,falling)),(rising,falling)
        assert await h.read_rx()==response

class OpenDrainBus:
    """A pin-driven digital slave. Decodes observed SCL edges, not CPU state."""
    def __init__(self,read=None,nack_at=None,stretch=0,stuck=False):
        self.read=read;self.nack_at=nack_at;self.stretch=stretch;self.stuck=stuck
        self.left=0;self.master_low=False
        self.scl=1;self.sda=1;self.active=False;self.starts=0;self.stops=0
        self.samples=[];self.stretches=0
    def observe(self,d,oe):
        assert not (d&oe&3),'open-drain output drove high'
        low=bool(oe&2)
        if self.master_low and not low:
            self.left=self.stretch
            if self.left:self.stretches+=1
        self.master_low=low
        scl=int(not (low or self.left or self.stuck))
        if not low and self.left:self.left-=1
        # Select a bit from actual observed clocks. Hold the same bit during
        # the entire high phase, including stretch release.
        idx=len(self.samples)-(1 if self.scl and scl else 0)
        drive=False
        if self.active and idx>=0:
            if idx==8:drive=self.nack_at!=0
            elif self.read is not None and 9<=idx<=16:
                drive=not bits(self.read,8)[idx-9]
            elif self.read is None and idx==17:drive=self.nack_at!=1
        sda=int(not (oe&1 or drive))
        if self.scl and scl and self.sda and not sda:
            assert not self.active,'unexpected repeated START'
            self.active=True;self.starts+=1
        elif self.scl and scl and not self.sda and sda:
            if self.active:self.stops+=1;self.active=False
        if self.active and not self.scl and scl:self.samples.append(sda)
        self.scl,self.sda=scl,sda
        return sda|(scl<<1)

async def run_i2c(h,program,bus,expected,reason_code=0):
    await begin(h,program,(12000,3,3))
    for k in range(12000):
        await h.tick(bus.observe(*pins(h)))
        if status(h)!=2:
            bus.observe(*pins(h))
            break
    assert status(h)==expected,(k,status(h),bus.samples)
    assert pins(h)[1]==0 and await reason(h)==reason_code
    return bus

@cocotb.test()
async def i2c_wire(dut):
    h=Host(dut)
    for stretch in (0,9,31):
        b=await run_i2c(h,'i2c_write',OpenDrainBus(stretch=stretch),4)
        assert (b.starts,b.stops)==(1,1)
        assert b.samples==bits(0xa0,8)+[0]+bits(0x5a,8)+[0,0],b.samples
        if stretch:assert b.stretches==19,b.stretches
        for val in (0,0xff,0xc7):
            b=await run_i2c(h,'i2c_read',OpenDrainBus(read=val,stretch=stretch),4)
            assert (b.starts,b.stops)==(1,1)
            assert b.samples==bits(0xa1,8)+[0]+bits(val,8)+[1,0],b.samples
            assert await h.read_rx()==val
    for nack_at in (0,1):
        b=await run_i2c(h,'i2c_write',OpenDrainBus(nack_at=nack_at),8,1)
        assert (b.starts,b.stops)==(1,1)
        assert b.samples[8 if nack_at==0 else 17]==1
    await run_i2c(h,'i2c_write',OpenDrainBus(stuck=True),8,2)
    await run_i2c(h,'i2c_write',OpenDrainBus(stretch=200),8,2)
