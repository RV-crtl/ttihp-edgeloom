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
assert s.count('endmodule')==1
p.write_text(s.replace('endmodule',probes+'\nendmodule'))
