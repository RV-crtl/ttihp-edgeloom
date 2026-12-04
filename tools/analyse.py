"""Conservative program-level contract inference, separate from RTL proof.

State graph at instruction boundaries, with exact TX/count/data/OE and
bitwise abstract RX. Every synchronized GPIO sample may be arbitrary.
WAIT has a success edge weighted by its maximum latency and a timeout edge.
A reachable graph cycle or resource limit causes abstention, not a bound.
"""
from collections import deque
from dataclasses import dataclass,replace
from hashlib import sha256
import argparse,json
from pathlib import Path
from asm import assemble

MAX_BUDGET=0xffffff
@dataclass(frozen=True)
class State:
    pc:int=0
    tx:int=0
    rx:int=0
    known:int=65535
    count:int=0
    data:int=0
    oe:int=0

def digest(words):
    return sha256(b''.join(w.to_bytes(4,'big') for w in words)).hexdigest()

def transitions(s,words):
    """(next state or terminal reason string, upper-bound cycles)."""
    if not 0<=s.pc<len(words):return [('invalid_fetch',1)]
    w=words[s.pc]; op=w>>28;m=(w>>20)&255;v=(w>>12)&255
    p=1<<((w>>25)&7); msb=bool(w&(1<<24))
    nxt=replace(s,pc=s.pc+1)
    def merge(a,b,c):return (a&~b)|(c&b)
    if op==0:return [('halt',1)]
    if op==1:return [(replace(nxt,data=merge(s.data,m,v),oe=merge(s.oe,m,w>>4)),1)]
    if op==2:
        n=w&MAX_BUDGET
        return [(nxt,n)] if n else [('invalid_instruction',1)]
    if op==3:
        n=w&4095
        if not n:return [('invalid_instruction',1)]
        return [(nxt,n),('wait_timeout',n)] if m else [(nxt,1)]
    if op==4:return [(replace(nxt,rx=w&65535,known=65535) if w&(1<<27) else replace(nxt,tx=w&65535),1)]
    if op in (5,11):
        side=(w>>16)&255;n=w&255
        if p&side or not n:return [('invalid_instruction',1)]
        bit=(s.tx>>(15 if msb else 0))&1
        data=merge(merge(s.data,side,w>>8),p,p if op==5 and bit else 0)
        oe=merge(s.oe,p,0 if bit else p) if op==11 else s.oe
        tx=(s.tx<<1)&65535 if msb else s.tx>>1
        return [(replace(nxt,data=data,oe=oe,tx=tx),n)]
    if op==6:
        # Unknown incoming bit. Canonicalise unknown bits to zero.
        k=(s.known<<1)&65535 if msb else s.known>>1
        val=((s.rx<<1)&65535 if msb else s.rx>>1)&k
        return [(replace(nxt,rx=val,known=k),1)]
    if op==7:return [(replace(nxt,count=w&65535),1)]
    if op==8:return [(replace(nxt,count=s.count-1,pc=w&63) if s.count>1 else replace(nxt,count=0),1)]
    if op==9:return [(replace(nxt,pc=w&63),1)]
    if op in (10,12):
        known=s.known if op==12 else 0
        val=s.rx if op==12 else 0
        can_match=not ((val^v)&known&m)
        can_miss=bool(((val^v)&known&m) or (m&~known))
        edges=[]
        if can_match:edges.append((replace(nxt,pc=w&63),1))
        if can_miss:edges.append((nxt,1))
        return edges
    return [('explicit_fail' if op==13 else 'invalid_instruction',1)]

def analyse(words,max_states=20000):
    words=list(words)
    if not 1<=len(words)<=64 or any(type(w) is not int or not 0<=w<2**32 for w in words):
        raise ValueError('expected 1..64 unsigned 32-bit words')
    if not 1<=max_states<=200000:raise ValueError('invalid state limit')
    root=State();graph={};seen={root};q=deque([root]);allowed=high=0
    report={'schema':'edgeloom-analysis-v1','program_sha256':digest(words),'words':len(words),
            'status':'abstain','recommendation':None,'max_cycles':None,'terminals':[],
            'states':0,'explanation':''}
    terminals=set()
    while q:
        s=q.popleft()
        allowed|=s.oe;high|=s.oe&s.data
        edges=transitions(s,words);graph[s]=edges
        for t,n in edges:
            if isinstance(t,str):terminals.add(t)
            elif t not in seen:
                if len(seen)>=max_states:
                    report.update(states=len(seen),explanation='State limit exceeded; no contract recommendation.')
                    return report
                seen.add(t);q.append(t)
    report.update(states=len(graph),terminals=sorted(terminals))
    # Topological longest path with explicit cycle refusal. Parallel edges
    # are retained because different abstract observations can join.
    indegree=dict.fromkeys(graph,0)
    for edges in graph.values():
        for t,n in edges:
            if not isinstance(t,str):indegree[t]+=1
    q=deque(s for s,n in indegree.items() if not n)
    longest={root:0};processed=0;bound=0
    while q:
        s=q.popleft();processed+=1
        for t,n in graph[s]:
            cost=longest[s]+n
            if isinstance(t,str):bound=max(bound,cost)
            else:
                longest[t]=max(longest.get(t,0),cost)
                indegree[t]-=1
                if not indegree[t]:q.append(t)
    if processed!=len(graph):
        report['explanation']='Reachable abstract cycle; termination not established.'
        return report
    report['max_cycles']=bound
    # Only HALT may issue on the last budget edge. Add one cycle for
    # any possible non-HALT termination to preserve its fault reason.
    budget=bound+int(terminals!={'halt'})
    if budget>MAX_BUDGET:
        report['explanation']='Conservative budget exceeds hardware capacity.'
        return report
    report.update(status='bounded',recommendation={'budget':budget,'allowed':allowed,'open_drain':allowed&~high},
        explanation='Conservative bound for all abstract input paths; fault paths may remain. Not protocol correctness.')
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('--max-states',type=int,default=20000)
    a=p.parse_args();r=analyse(assemble(a.source.read_text()),a.max_states)
    print(json.dumps(r,indent=2));return 0 if r['status']=='bounded' else 2
if __name__=='__main__':raise SystemExit(main())
