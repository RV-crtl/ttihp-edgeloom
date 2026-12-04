"""Diagnostic ONLY, for original routed netlist; no X coercion."""
import cocotb
from test import Host,example
from asm import assemble
def snapshot(dut):
    fields=['uo_out','observed_data','uio_oe','probe_pc','probe_mem0','probe_mem1','probe_allowed','probe_od','probe_ddata','probe_doe']
    return ' '.join(f'{k}={getattr(dut,k).value}' for k in fields if hasattr(dut,k))
def trace_cone(dut,mode):
    import json
    from pathlib import Path
    meta=json.loads(Path('cone.json').read_text())
    values=dict(zip(meta['names'],str(dut.probe_cone.value).lower(),strict=True))
    d=meta['drivers'];seen=set();leaves=[];cells=[]
    def walk(n):
        if n in seen or values[n] in '01':return
        seen.add(n)
        if n not in d or d[n][3]=='Q':
            leaves.append((n,values[n],d.get(n)))
            return
        typ,inst,ins,key=d[n]
        vals={k:values[v] for k,v in ins.items()}
        if all(v in '01' for v in vals.values()):
            cells.append((n,typ,inst,vals,values[n]))
        for v in ins.values():walk(v)
    for n in meta['roots']:walk(n)
    dut._log.info('CONE %s roots=%s unknown_leaves=%s unknown_cells_with_binary_inputs=%s',
        mode,[(n,values[n]) for n in meta['roots']],len(leaves),len(cells))
    for row in leaves[:30]:dut._log.info('CONE_LEAF %s %s',mode,row)
    for row in cells[:30]:dut._log.info('CONE_CELL %s %s',mode,row)
    Path(f'output/cone-{mode}.json').parent.mkdir(exist_ok=True)
    Path(f'output/cone-{mode}.json').write_text(json.dumps({'values':values,'leaves':leaves,'cells':cells},indent=2))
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
            trace_cone(dut,mode)
            for k in range(3):
                await h.tick()
                dut._log.info('PROBE %s cycle %d %s',mode,k+1,snapshot(dut))
            await h.differential(example('uart'))
        except Exception as e:
            dut._log.error('PROBE_FAILED %s %s %s',mode,e,snapshot(dut))
            failed.append(mode)
        else:dut._log.info('PROBE_PASSED %s',mode)
    assert not failed,failed
