import sys, unittest, random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from asm import assemble
from model import Machine

def run(words, stimulus=lambda m:0, bound=10000):
    m=Machine(words);trace=[]
    for _ in range(bound):
        m.step(stimulus(m));trace.append((m.data,m.oe,m.state))
        if m.state!='running':break
    return m,trace

def example(name):return assemble((ROOT/'examples'/f'{name}.asm').read_text())
class TestModel(unittest.TestCase):
    def test_uart(self):
        m,t=run(example('uart'));self.assertEqual(m.state,'done');self.assertEqual(m.cycles,203)
        self.assertEqual([t[2+i*20][0]&1 for i in range(10)],[0,1,0,1,0,0,1,0,1,1])
        for i in range(10):self.assertEqual(len({x[0]&1 for x in t[2+20*i:2+20*(i+1)]}),1)
    def test_spi(self):
        bits=[1,0,1,1,0,0,1,0]
        # Read the independent target response at the scheduled sampling instructions.
        sample_count=[0]
        def stimulus(m):
            if m.delay==0 and m.pc<len(m.program) and m.program[m.pc]>>28==6:
                v=bits[sample_count[0]];sample_count[0]+=1;return v<<3
            return 0
        m,t=run(example('spi'),stimulus);self.assertEqual((m.state,m.rx),('done',0xb2))
        rising=[b[0]&1 for a,b in zip(t,t[1:]) if not a[0]&2 and b[0]&2]
        self.assertEqual(rising,[1,0,0,1,0,1,1,0])
    def test_i2c(self):
        # Open drain bus model; external slave pulls SDA low in ACK sampling interval.
        words=example('i2c');idx=next(i for i,w in enumerate(words) if w>>28==6)
        m,t=run(words,lambda m: ((~m.oe)&3)&(2 if m.pc==idx else 3));self.assertEqual(m.state,'done')
        self.assertTrue(all((d&o&3)==0 for d,o,s in t))
        nack,_=run(words,lambda m:(~m.oe)&3);self.assertEqual(nack.state,'fault')
        blocked,_=run(words,lambda m:0);self.assertEqual(blocked.state,'fault');self.assertEqual(blocked.cycles,129)
    def test_manchester(self):
        m,t=run(example('manchester'));self.assertEqual(m.state,'done')
        b=[t[2+i*10][0]&1 for i in range(16)];self.assertTrue(all(b[i]!=b[i+1] for i in range(0,16,2)))
    def test_wait_random(self):
        rng=random.Random(2401)
        for _ in range(1000):
            limit=rng.randint(1,100);arrival=rng.randint(0,120)
            m,_=run(assemble(f'wait 1 1 {limit}\nhalt'),lambda m:int(m.cycles>=arrival))
            self.assertEqual(m.state,'done' if arrival<limit else 'fault');self.assertEqual(m.cycles,arrival+2 if arrival<limit else limit)
    def test_loop_and_invalid(self):
        m,_=run(assemble('count 3\na: delay 2\nloop a\nhalt'));self.assertEqual(m.cycles,11)
        for words in ([0xe0000000],[0x20000000],[0x30000000],[0x50010001],[0x50000000],[0x40000000]):
            m,_=run(words);self.assertEqual((m.state,m.oe),('fault',0))
    def test_bad_assembly(self):
        for x in ['delay 0','out 0 lsb 1 0 1','wait 1 1 4096','jmp 1','in 8 msb','count -1','halt extra']:
            with self.assertRaises(ValueError):assemble(x)
if __name__=='__main__':unittest.main(verbosity=2)
