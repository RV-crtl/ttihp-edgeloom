"""Validate workbench bundles before any board-side programming.
The hash detects changed instruction bytes; it is not authentication.
Recompute the contract instead of trusting a supplied coverage flag.
"""
import argparse,json,re
from pathlib import Path
from analyse import analyse,digest

def validate(bundle):
    if not isinstance(bundle,dict) or bundle.get('schema')!='edgeloom-program-v1':
        raise ValueError('unsupported bundle')
    if type(bundle.get('entry')) is not int or bundle['entry']!=0:
        raise ValueError('only entry zero supported')
    raw=bundle.get('words')
    if not isinstance(raw,list) or not 1<=len(raw)<=64 or any(not isinstance(w,str) or not re.fullmatch('[0-9a-fA-F]{8}',w) for w in raw):
        raise ValueError('invalid instruction image')
    words=[int(w,16) for w in raw]
    if digest(words)!=bundle.get('program_sha256'):raise ValueError('instruction digest mismatch')
    c=bundle.get('contract')
    if not isinstance(c,dict) or set(c)!={'budget','allowed','open_drain'}:raise ValueError('invalid contract fields')
    for k,lo,hi in [('budget',1,0xffffff),('allowed',0,255),('open_drain',0,255)]:
        if type(c[k]) is not int or not lo<=c[k]<=hi:raise ValueError('invalid '+k)
    r=analyse(words);a=r['recommendation']
    if a is None:raise ValueError('bounded execution not established')
    if c['budget']<a['budget'] or a['allowed']&~c['allowed'] or c['open_drain']&a['allowed']&~a['open_drain']:
        raise ValueError('contract does not cover the inferred envelope')
    # An exact inferred mask is the preferred least-permission configuration.
    return words,c,r

def program(host,bundle,*,start=False):
    """Caller supplies a compatible host; default is load only."""
    words,c,r=validate(bundle)
    host.load(words)
    host.contract(c['budget'],c['allowed'],c['open_drain'])
    if start:host.start(0)
    return r

def commands(bundle):
    words,c,_=validate(bundle)
    out=[[6,0],[0,0],[1,0]]
    for word in words:out.extend([2,(word>>s)&15] for s in range(28,-1,-4))
    guard=c['budget']<<16|c['allowed']<<8|c['open_drain']
    out.extend([7,(guard>>s)&15] for s in range(36,-1,-4))
    # Set entry; START is explicitly separate.
    out.extend([[0,0],[1,0]])
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('bundle',type=Path);p.add_argument('--emit',type=Path,help='write verified load-only command plan')
    a=p.parse_args();b=json.loads(a.bundle.read_text())
    words,c,r=validate(b)
    result={'schema':'edgeloom-load-v1','program_sha256':digest(words),'contract':c,'commands':commands(b),'start_command':[3,0]}
    if a.emit:a.emit.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'validated_words':len(words),'commands':len(result['commands']),'contract':c,'terminals':r['terminals']},indent=2))
if __name__=='__main__':main()
