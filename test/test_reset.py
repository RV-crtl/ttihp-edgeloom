"""Cold-reset and START/ABORT delay-counter regression through external pins."""
import cocotb
from test import Host
from asm import assemble
from test_bus import pins,status,reason

@cocotb.test()
async def delay_reset_restart(dut):
    h=Host(dut)
    # Each case begins with a nonzero value in a different counter bit.
    for bit in (4,10,20,23):
        await h.reset()
        await h.load(assemble(f'drive 1 1 1\ndelay {(1<<bit)+1}\nhalt'))
        await h.tick();await h.tick()
        assert pins(h)==(1,1)
        await h.command(4)
        assert status(h)==0 and pins(h)[1]==0
        await h.differential(assemble('drive 1 1 1\ndelay 2\nhalt'),contract=(4,1,0))
        await h.reset()
        await h.load(assemble(f'drive 1 1 1\ndelay {(1<<bit)+1}\nhalt'))
        await h.tick();await h.tick()
        dut.ena.value=0;await h.tick()
        assert pins(h)[1]==0
        await h.differential(assemble('drive 1 1 1\nhalt'),contract=(2,1,0))

@cocotb.test()
async def wait_counter_boundaries(dut):
    """Timeout and just-in-time success across all counter-bit boundaries."""
    h=Host(dut)
    for limit in (1,2,3,17,33,63,64,65,127,128,129,255,256,257,511,512,513,1023,1024,1025,2047,2048,2049,4095):
        src=assemble(f'wait 1 1 {limit}\nhalt')
        m=await h.differential(src,lambda m:0,bound=limit+3,contract=(limit+2,0,0))
        assert (m.state,m.cycles,m.reason)==('fault',limit,2)
        if limit>=4:
            arrival=limit-3
            m=await h.differential(src,lambda m:int(m.cycles>=arrival),bound=limit+3,contract=(limit+2,0,0))
            assert (m.state,m.cycles,m.reason)==('done',limit+1,0)
    # Two WAIT instructions: second starts with a fresh counter.
    src=assemble('wait 1 1 16\nwait 1 0 16\nhalt')
    m=await h.differential(src,lambda m:int(4<=m.cycles<15),bound=40,contract=(40,0,0))
    assert m.state=='done'
    # Exercise reset and abort after a count that sets bits 6,7,9.
    src=assemble('wait 1 1 4095\nhalt')
    await h.reset();await h.load(src,(5000,0,0))
    for _ in range(704):await h.tick(0)
    await h.command(4)
    assert status(h)==0 and pins(h)[1]==0
    m=await h.differential(assemble('wait 1 1 3\nhalt'),lambda m:0,contract=(5,0,0))
    assert (m.state,m.reason)==('fault',2)
    await h.reset();await h.load(src,(5000,0,0))
    for _ in range(704):await h.tick(0)
    dut.ena.value=0;await h.tick()
    assert pins(h)[1]==0
    m=await h.differential(assemble('wait 1 1 3\nhalt'),lambda m:0,contract=(5,0,0))
    assert (m.state,m.reason)==('fault',2)
