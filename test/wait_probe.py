"""Minimal failure reproducer; read-only observation of mapped state."""
import cocotb,json
from pathlib import Path
from test import Host
from asm import assemble

def trace(d,tag):
    m=json.loads(Path('wait_cone.json').read_text())
    v=dict(zip(m['names'],str(d.probe_cone.value).lower(),strict=True))
    seen=set();leaves=[];cells=[]
    def walk(n):
        if n in seen or v[n] in '01':return
        seen.add(n);driver=m['drivers'].get(n)
        if driver is None or driver[3]=='Q':
            leaves.append((n,v[n],driver));return
        ty,inst,ins,key=driver
        x={k:v[q] for k,q in ins.items()}
        if all(q in '01' for q in x.values()):cells.append((n,ty,inst,x,v[n]))
        for q in ins.values():walk(q)
    for n in m['roots']:walk(n)
    d._log.info('WAIT_TRACE %s status=%s misses=%s delay=%s pc=%s remaining=%s unknown_leaves=%s cells=%s',tag,d.uo_out.value,d.probe_misses.value,d.probe_delay_left.value,d.probe_pc.value,d.probe_remaining.value,leaves[:24],cells[:12])
    out=Path('output');out.mkdir(exist_ok=True)
    (out/f'wait-{tag}.json').write_text(json.dumps({'leaves':leaves,'cells':cells,'values':v},indent=2))
@cocotb.test()
async def wait_timeout_probe(dut):
    h=Host(dut);bad=[]
    for limit,arrival in [(3,99),(17,99),(17,4),(33,99)]:
        await h.reset();await h.load(assemble(f'wait 1 1 {limit}\nhalt'))
        trace(dut,f'{limit}-{arrival}-start')
        for k in range(limit+4):
            await h.tick(int(k>=arrival))
            trace(dut,f'{limit}-{arrival}-{k}')
            if not dut.uo_out.value.is_resolvable:
                bad.append((limit,arrival,k));break
            if int(dut.uo_out.value)&14!=2:break
    assert not bad,bad
