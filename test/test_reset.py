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
