"""Diagnostic ONLY, for original routed netlist; no X coercion."""
import cocotb
from test import Host,example
from asm import assemble
def snapshot(dut):
    fields=['uo_out','observed_data','uio_oe','probe_pc','probe_mem0','probe_mem1','probe_allowed','probe_od','probe_ddata','probe_doe']
    return ' '.join(f'{k}={getattr(dut,k).value}' for k in fields if hasattr(dut,k))
async def prefill(h):
    await h.reset();await h.command(6);await h.address(0)
    for _ in range(64*8):await h.command(2,0)
    await h.command(6)

@cocotb.test()
async def investigate_uninitialised_ram(dut):
    h=Host(dut)
    failed=[]
    for mode in ('cold','prefill'):
        if mode=='prefill':await prefill(h)
        try:
            await h.reset();await h.load(assemble('drive 1 1 1\nhalt'))
            dut._log.info('PROBE %s loaded %s',mode,snapshot(dut))
            for k in range(3):
                await h.tick()
                dut._log.info('PROBE %s cycle %d %s',mode,k+1,snapshot(dut))
            await h.differential(example('uart'))
        except Exception as e:
            dut._log.error('PROBE_FAILED %s %s %s',mode,e,snapshot(dut))
            failed.append(mode)
        else:dut._log.info('PROBE_PASSED %s',mode)
    assert not failed,failed
