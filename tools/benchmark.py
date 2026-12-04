"""Deterministic architectural resource and contract benchmark, not silicon PPA."""
import csv,json,argparse
from pathlib import Path
from asm import assemble
from analyse import analyse
ROOT=Path(__file__).resolve().parents[1]
def collect():
    rows=[]
    for p in sorted((ROOT/'examples').glob('*.asm')):
        words=assemble(p.read_text());r=analyse(words)
        if r['status']!='bounded':raise RuntimeError('unbounded example '+p.stem)
        c=r['recommendation']
        rows.append(dict(program=p.stem,words=len(words),bytes=4*len(words),states=r['states'],
                         max_cycles=r['max_cycles'],budget=c['budget'],allowed=f"0x{c['allowed']:02x}",
                         open_drain=f"0x{c['open_drain']:02x}",budget_us_at_20MHz=c['budget']/20,
                         load_commands=15+8*len(words),terminal_types=';'.join(r['terminals']),
                         program_sha256=r['program_sha256']))
    return rows
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=ROOT/'test/output');a=p.parse_args()
    rows=collect();a.out.mkdir(parents=True,exist_ok=True)
    with (a.out/'protocol-benchmark.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (a.out/'protocol-benchmark.json').write_text(json.dumps(rows,indent=2)+'\n')
    for row in rows:print('BENCHMARK '+json.dumps(row,sort_keys=True))
if __name__=='__main__':main()
