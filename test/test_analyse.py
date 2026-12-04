import sys,unittest,random,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from asm import assemble
from analyse import analyse,digest
from model import Machine

class Analysis(unittest.TestCase):
    def test_exact_bounds(self):
        for source,cycles,allowed,od in [
            ('halt',1,0,0),('drive 3 1 3\ndelay 4\nhalt',6,3,2),
            ('count 3\na: delay 2\nloop a\nhalt',11,0,0),
            ('ldi tx 2\nodout 0 lsb 0 0 3\nodout 0 lsb 0 0 3\nhalt',8,1,1),
            ('wait 0 255 4095\nhalt',2,0,0),
            ('ldi rx 1\nifrx 1 1 end\nfail\nend: halt',3,0,0)]:
            r=analyse(assemble(source));self.assertEqual(r['max_cycles'],cycles)
            self.assertEqual(r['recommendation'],dict(budget=cycles,allowed=allowed,open_drain=od))
    def test_fault_and_abstention(self):
        r=analyse(assemble('wait 1 1 5\nhalt'))
        self.assertEqual((r['max_cycles'],r['recommendation']['budget'],r['terminals']),(6,7,['halt','wait_timeout']))
        self.assertIsNone(analyse(assemble('a: jmp a'))['recommendation'])
        self.assertIsNone(analyse(assemble('delay 0xffffff\nhalt'))['recommendation'])
        self.assertIsNone(analyse(assemble('count 65535\na: loop a\nhalt'),max_states=5)['recommendation'])
        self.assertEqual(analyse([0xe0000000])['terminals'],['invalid_instruction'])
        self.assertEqual(analyse([0x40000000])['terminals'],['invalid_fetch'])
    def test_unknown_branch_masks(self):
        r=analyse(assemble('in 0 msb\nifrx 1 1 high\ndrive 1 0 1\nhalt\nhigh: drive 2 2 2\nhalt'))
        self.assertEqual(r['recommendation'],dict(budget=4,allowed=3,open_drain=1))
    def test_all_examples(self):
        for p in sorted((ROOT/'examples').glob('*.asm')):
            w=assemble(p.read_text());r=analyse(w)
            print(p.stem,r['words'],r['states'],r['max_cycles'],r['recommendation'],r['terminals'])
            self.assertEqual(r['status'],'bounded',p.name)
            self.assertEqual(r['program_sha256'],digest(w))
            for seed in range(8):
                rng=random.Random(seed);c=r['recommendation']
                m=Machine(w,budget=c['budget'],allowed=c['allowed'],od_only=c['open_drain'])
                for _ in range(c['budget']):
                    m.step(rng.randrange(256))
                    if m.state!='running':break
                self.assertIn(m.state,('done','fault'))
                self.assertNotIn(m.reason,(3,4),(p.name,seed,r))
    def test_exhaustive_inputs(self):
        w=assemble('wait 1 1 3\nin 0 msb\nifrx 1 1 high\ndrive 2 0 2\nhalt\nhigh: drive 4 4 4\nhalt')
        c=analyse(w)['recommendation']
        for seq in itertools.product((0,1),repeat=c['budget']):
            m=Machine(w,budget=c['budget'],allowed=c['allowed'],od_only=c['open_drain'])
            for p in seq:m.step(p)
            self.assertIn(m.state,('done','fault'));self.assertNotIn(m.reason,(3,4))
    def test_random_acyclic_programs(self):
        rng=random.Random(20261205)
        for _ in range(400):
            src=[]
            for i in range(rng.randrange(1,12)):
                p=rng.randrange(8);mask=rng.randrange(256)
                src.append(rng.choice([f'drive {mask} {rng.randrange(256)} {rng.randrange(256)}',
                    f'out {p} lsb {mask&~(1<<p)} {rng.randrange(256)} {rng.randrange(1,6)}',
                    f'odout {p} msb 0 0 3',f'wait {mask} 0 3',f'in {p} msb',
                    f'ldi tx {rng.randrange(65536)}','delay 3']))
            w=assemble('\n'.join(src+['halt']));r=analyse(w);c=r['recommendation']
            self.assertIsNotNone(c)
            for _ in range(4):
                m=Machine(w,budget=c['budget'],allowed=c['allowed'],od_only=c['open_drain'])
                for k in range(c['budget']):
                    m.step(rng.randrange(256))
                    if m.state!='running':break
                self.assertIn(m.state,('done','fault'));self.assertNotIn(m.reason,(3,4))
if __name__=='__main__':unittest.main(verbosity=2)
