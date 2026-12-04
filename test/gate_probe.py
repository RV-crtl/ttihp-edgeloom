"""Diagnostic ONLY: investigate X propagation in the original physical netlist.

Run separately from signoff. Writes zero to every program word via normal
host pins, then CLEARs validity and repeats the original differential checks.
No hierarchical force, X coercion, or waived assertion is used.
"""
import cocotb
from test import Host,example
from asm import assemble

async def prefill(h):
    await h.reset()
    await h.command(6);await h.address(0)
    for _ in range(64*8):await h.command(2,0)
    await h.command(6)

@cocotb.test()
async def investigate_uninitialised_ram(dut):
    h=Host(dut)
    try:
        await h.differential(example('uart'))
    except ValueError as e:
        dut._log.info('COLD_UNKNOWN: %s; status=%s data=%s oe=%s',e,dut.uo_out.value,dut.observed_data.value,dut.uio_oe.value)
    else:
        dut._log.info('COLD_CASE_PASSED')
    await prefill(h)
    for name,words,stim in [
        ('uart',example('uart'),lambda m:0),
        ('wait',assemble('wait 1 1 8\nhalt'),lambda m:int(m.cycles>=2)),
        ('invalid_fetch',[0x40000000],lambda m:0)]:
        try:
            m=await h.differential(words,stim)
        except Exception:
            dut._log.error('PREFILL_CASE_FAILED %s status=%s data=%s oe=%s',name,dut.uo_out.value,dut.observed_data.value,dut.uio_oe.value)
            raise
        dut._log.info('PREFILL_CASE_PASSED %s state=%s reason=%s',name,m.state,m.reason)
