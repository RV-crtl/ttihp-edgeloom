"""EdgeLoom v0.1 assembler. Fixed-width words, MS nibble first on host bus."""
from pathlib import Path
import argparse

def assemble(text):
    lines=[]; labels={}
    for no,raw in enumerate(text.splitlines(),1):
        s=raw.split('#')[0].strip()
        if not s: continue
        if ':' in s:
            label,s=s.split(':',1); label=label.strip();s=s.strip()
            if not label.isidentifier() or label in labels: raise ValueError(f'line {no}: invalid label')
            labels[label]=len(lines)
        if s: lines.append((no,s.replace(',',' ').split()))
    if not 1<=len(lines)<=64: raise ValueError('program must contain 1..64 words')
    def n(s,bits,minimum=0):
        v=int(s,0)
        if not minimum<=v<(1<<bits): raise ValueError(f'{s}: expected {minimum}..{(1<<bits)-1}')
        return v
    def target(s):
        v=labels[s] if s in labels else n(s,6)
        if v>=len(lines): raise ValueError('branch to unprogrammed word')
        return v
    def order(s):
        if s not in ('lsb','msb'): raise ValueError('bit order must be lsb or msb')
        return int(s=='msb')
    result=[]
    for no,parts in lines:
        op,*a=parts; op=op.lower()
        try:
            if op in ('halt','fail') and len(a)==0: w=0 if op=='halt' else 0xd0000000
            elif op=='drive' and len(a)==3: w=0x10000000|n(a[0],8)<<20|n(a[1],8)<<12|n(a[2],8)<<4
            elif op=='delay' and len(a)==1: w=0x20000000|n(a[0],24,1)
            elif op=='wait' and len(a)==3: w=0x30000000|n(a[0],8)<<20|n(a[1],8)<<12|n(a[2],12,1)
            elif op=='ldi' and len(a)==2 and a[0] in ('tx','rx'): w=0x40000000|(a[0]=='rx')<<27|n(a[1],16)
            elif op in ('out','odout') and len(a)==5:
                pin=n(a[0],3); m=n(a[2],8)
                if m&(1<<pin): raise ValueError('side mask overlaps shift pin')
                w=(0x50000000 if op=='out' else 0xb0000000)|pin<<25|order(a[1])<<24|m<<16|n(a[3],8)<<8|n(a[4],8,1)
            elif op=='in' and len(a)==2: w=0x60000000|n(a[0],3)<<25|order(a[1])<<24
            elif op=='count' and len(a)==1: w=0x70000000|n(a[0],16)
            elif op in ('loop','jmp') and len(a)==1: w=(0x80000000 if op=='loop' else 0x90000000)|target(a[0])
            elif op in ('ifpin','ifrx') and len(a)==3: w=(0xa0000000 if op=='ifpin' else 0xc0000000)|n(a[0],8)<<20|n(a[1],8)<<12|target(a[2])
            else: raise ValueError('unknown operation or operand count')
            result.append(w)
        except ValueError as e: raise ValueError(f'line {no}: {e}') from e
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('-o',type=Path);a=p.parse_args()
    words=assemble(a.source.read_text());s=''.join(f'{x:08x}\n' for x in words)
    if a.o: a.o.write_text(s)
    else: print(s,end='')
if __name__=='__main__': main()
