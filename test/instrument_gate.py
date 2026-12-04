"""Temporary probe wires for the exact archived baseline only."""
from pathlib import Path
p=Path('test/tb.v');s=p.read_text()
def vector(name,n,prefix):
    refs=', '.join('user_project.\\'+prefix.format(i)+' ' for i in range(n-1,-1,-1))
    return f'wire [{n-1}:0] {name} = {{{refs}}};'
probes='\n'.join([vector('probe_mem0',32,'mem[0][{}]'),vector('probe_mem1',32,'mem[1][{}]'),
                 vector('probe_pc',7,'pc[{}]'),vector('probe_allowed',8,'allowed[{}]'),
                 vector('probe_od',8,'od_only[{}]'),
                 'wire probe_ddata = user_project._00556_;',
                 'wire probe_doe = user_project._00548_;'])
# Read-only cone observation, no model substitution or forcing.
import json,re
net=Path('test/gate_level_netlist.v').read_text()
drivers={}
for m in re.finditer(r'^\s+(sg13cmos5l_\w+)\s+(\S+)\s*\((.*?)\);',net,re.M|re.S):
    typ,inst,body=m.groups()
    ports={k:v.strip() for k,v in re.findall(r'\.(\w+)\(([^()]*)\)',body)}
    for key in ('Q','X','Y','L_HI','L_LO'):
        if key in ports:
            drivers[ports[key]]=[typ,inst,{k:v for k,v in ports.items() if k!=key},key]
roots=['_00556_','_00548_','_00647_']
seen=set()
def visit(n):
    if n in seen:return
    seen.add(n)
    if n in drivers and drivers[n][3]!='Q':
        for q in drivers[n][2].values():visit(q)
for n in roots:visit(n)
names=sorted(seen)
refs=', '.join('user_project.'+n+(' ' if n.startswith('\\') else '') for n in names)
probes+=f'\nwire [{len(names)-1}:0] probe_cone = {{{refs}}};'
Path('test/cone.json').write_text(json.dumps({'names':names,'roots':roots,'drivers':{n:drivers[n] for n in names if n in drivers}}))
assert s.count('endmodule')==1
p.write_text(s.replace('endmodule',probes+'\nendmodule'))
