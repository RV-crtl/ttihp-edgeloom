"""Architectural tests only; the separate Cocotb test exercises RTL pins."""
import sys, unittest, random, itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from model import Machine
from asm import assemble

def run(source, budget=100, allowed=255, od=0, stimulus=lambda m:0):
    m=Machine(assemble(source),budget=budget,allowed=allowed,od_only=od)
    trace=[]
    while m.state=='running' and m.cycles<=budget:
        m.step(stimulus(m)); trace.append((m.data,m.oe,m.state))
    return m,trace

class Contract(unittest.TestCase):
    def test_boundary(self):
        for n in range(1,65):
            m,_=run('halt' if n==1 else f'delay {n-1}\nhalt',budget=n)
            self.assertEqual((m.state,m.cycles,m.reason),('done',n,0))
            m,t=run('drive 1 1 1\nloop: jmp loop',budget=n)
            self.assertEqual((m.state,m.cycles,m.reason,m.oe),('fault',n,4,0))
    def test_faults(self):
        for src,a,od in [('drive 1 1 1\nhalt',0,0),('drive 1 1 1\nhalt',1,1),('drive 1 0 1\nldi tx 1\nout 0 lsb 0 0 2\nhalt',1,1),('ldi tx 0\nodout 0 lsb 0 0 2\nhalt',0,0),('drive 2 0 2\nldi tx 0\nout 0 lsb 2 2 2\nhalt',3,2)]:
            m,t=run(src,allowed=a,od=od)
            self.assertEqual((m.state,m.reason,m.oe),('fault',3,0))
            self.assertTrue(all(not (o & (~a | (d & od))) for d,o,s in t))
        m,_=run('wait 1 1 3\nhalt');self.assertEqual((m.reason,m.cycles),(2,3))
        m,_=run('fail');self.assertEqual(m.reason,1)
    def test_open_drain(self):
        m,t=run('ldi tx 2\nodout 0 lsb 0 0 3\nodout 0 lsb 0 0 3\nhalt',allowed=1,od=1)
        self.assertEqual((m.state,m.reason),('done',0))
        self.assertEqual([o for d,o,s in t],[0,1,1,1,0,0,0,0])
    def test_per_pin_truth_table(self):
        for pin,a,od,data,oe in itertools.product(range(8),range(2),range(2),range(2),range(2)):
            bit=1<<pin
            m,_=run(f'drive {bit} {data*bit} {oe*bit}\nhalt',allowed=a*bit,od=od*bit)
            denied=bool(oe and (not a or (od and data)))
            self.assertEqual(m.reason,3 if denied else 0)
    def test_random_programs(self):
        rng=random.Random(20261205)
        for _ in range(2000):
            budget=rng.randrange(1,81);a=rng.randrange(256);od=rng.randrange(256)
            words=[]
            for __ in range(rng.randrange(1,20)):
                op=rng.choice(['drive','out','odout','delay','wait','ldi','in','jmp'])
                p=rng.randrange(8);mask=rng.randrange(256)
                if op=='drive': words.append(f'drive {mask} {rng.randrange(256)} {rng.randrange(256)}')
                elif op in ('out','odout'): words.append(f'{op} {p} lsb {mask&~(1<<p)} {rng.randrange(256)} {rng.randrange(1,8)}')
                elif op=='delay':words.append(f'delay {rng.randrange(1,8)}')
                elif op=='wait':words.append(f'wait {mask} {rng.randrange(256)} {rng.randrange(1,8)}')
                elif op=='ldi':words.append(f'ldi tx {rng.randrange(65536)}')
                elif op=='in':words.append(f'in {p} msb')
                else:words.append('jmp 0')
            m,t=run('\n'.join(words+['halt']),budget,a,od,lambda m:rng.randrange(256))
            self.assertLessEqual(m.cycles,budget)
            self.assertIn(m.state,('done','fault'))
            self.assertEqual(m.oe,0)
            self.assertTrue(all(not (o & (~a | (d & od))) for d,o,s in t))
if __name__=='__main__':unittest.main(verbosity=2)
