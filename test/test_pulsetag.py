"""Wire-only custom protocol test and adversarial inferred-contract checks."""
import cocotb
from test import Host
from test_bus import words,pins,status,reason
from analyse import analyse

@cocotb.test()
async def pulsetag_wire(dut):
    h=Host(dut);w=words('pulsetag');c=analyse(w)['recommendation']
    assert c['allowed']==4 and c['open_drain']==0
    for selector in (0,1):
        for arrival in (12,31,60):
            await h.reset();await h.load(w,(c['budget'],c['allowed'],c['open_drain']))
            trace=[]
            for k in range(c['budget']):
                await h.tick((int(k>=arrival))|(selector<<1))
                d,o=pins(h)
                assert not o&~4
                trace.append((d,o))
                if status(h)!=2:break
            assert status(h)==4 and pins(h)[1]==0
            start=next(i for i,(_,o) in enumerate(trace) if o&4)+1
            for i,b in enumerate([1-selector,selector,1-selector,selector]):
                assert all((d&4)==b*4 and o==4 for d,o in trace[start+8*i:start+8*(i+1)])
                assert len(trace[start+8*i:start+8*(i+1)])==8
    # Silence, denied output, deliberately inadequate execution budget.
    for budget,allowed,stim,code in [(c['budget'],4,0,2),(c['budget'],0,1,3),(6,4,0,4)]:
        await h.reset();await h.load(w,(budget,allowed,0))
        for k in range(budget):
            await h.tick(stim if k>=12 else 0)
            assert not pins(h)[1]&~allowed
            if status(h)!=2:break
        assert status(h)==8 and pins(h)[1]==0 and await reason(h)==code
