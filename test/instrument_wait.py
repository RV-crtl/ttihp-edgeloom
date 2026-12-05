"""Read-only instrumentation of the Phase 7 archived routed netlist."""
from pathlib import Path
import re,json
p=Path('test/tb.v');s=p.read_text()
net=Path('test/gate_level_netlist.v').read_text()
drivers={}
for m in re.finditer(r'^\s+(sg13cmos5l_\w+)\s+(\S+)\s*\((.*?)\);',net,re.M|re.S):
    typ,inst,body=m.groups()
    ports={k:v.strip() for k,v in re.findall(r'\.(\w+)\(([^()]*)\)',body)}
    for key in ('Q','X','Y','L_HI','L_LO'):
        if key in ports:drivers[ports[key]]=[typ,inst,{k:v for k,v in ports.items() if k!=key},key]
def ref(n):return 'user_project.'+n+(' ' if n.startswith('\\') else '')
def vec(n,w):return ['\\'+n+'['+str(i)+']' for i in range(w-1,-1,-1)]
groups={n:vec(n,w) for n,w in [('misses',12),('delay_left',24),('pc',7),('remaining',24)]}
roots=[]
for n in groups['misses']+['running','done','fault']:
    if n in drivers:roots.append(drivers[n][2]['D'])
assert len(roots)>=12,roots
seen=set()
def visit(n):
    if n in seen:return
    seen.add(n)
    if n in drivers and drivers[n][3]!='Q':
        for q in drivers[n][2].values():visit(q)
for n in roots:visit(n)
for group in groups.values():seen.update(group)
names=sorted(seen)
probes='\n'.join(f'wire [{len(g)-1}:0] probe_{n} = {{{", ".join(map(ref,g))}}};' for n,g in groups.items())
probes+=f'\nwire [{len(names)-1}:0] probe_cone = {{{", ".join(map(ref,names))}}};'
p.write_text(s.replace('endmodule',probes+'\nendmodule'))
Path('test/wait_cone.json').write_text(json.dumps({'names':names,'roots':roots,'drivers':{n:drivers[n] for n in names if n in drivers}}))
