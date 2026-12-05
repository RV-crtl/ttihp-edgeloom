"""Validate checked-in HEX images and inferred bundles; no dependencies."""
import json,argparse
from pathlib import Path
from asm import assemble
from analyse import analyse
from bundle import validate,commands
ROOT=Path(__file__).resolve().parents[1]
def check():
    sources=sorted((ROOT/'examples').glob('*.asm'))
    images=sorted((ROOT/'examples').glob('*.hex'))
    if len(sources)!=11 or {p.stem for p in sources}!={p.stem for p in images}:
        raise ValueError('ASM/HEX inventory mismatch')
    rows=[]
    for p in sources:
        w=assemble(p.read_text());hx=[f'{x:08x}' for x in w]
        if p.with_suffix('.hex').read_text().splitlines()!=hx:
            raise ValueError('ASM/HEX mismatch: '+p.name)
        r=analyse(w);c=r['recommendation']
        if r['status']!='bounded' or c is None:raise ValueError('no inferred contract: '+p.name)
        bundle={'schema':'edgeloom-program-v1','entry':0,'words':hx,
                'program_sha256':r['program_sha256'],'contract':c,'covers_inferred_envelope':True}
        validated,guard,_=validate(bundle)
        if validated!=w or guard!=c:raise ValueError('bundle mismatch: '+p.name)
        plan=commands(bundle)
        if len(plan)!=15+8*len(w) or any(op==3 for op,n in plan):
            raise ValueError('invalid load-only plan: '+p.name)
        rows.append({'program':p.stem,'words':len(w),'budget':c['budget'],
                     'allowed':c['allowed'],'open_drain':c['open_drain'],
                     'load_commands':len(plan),'program_sha256':r['program_sha256']})
        print(f"PASS {p.stem}: {len(w)} words, budget {c['budget']}, {len(plan)} load commands")
    return rows
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path)
    a=p.parse_args();rows=check()
    if a.out:
        a.out.parent.mkdir(parents=True,exist_ok=True)
        a.out.write_text(json.dumps({'passed':True,'examples':rows},indent=2)+'\n')
    print('PASS: all 11 ASM/HEX pairs and load-only bundles')
if __name__=='__main__':main()
