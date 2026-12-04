import sys,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from workbench import request
from bundle import validate,commands,program
from host import Host
from test_host import Mock

class Bundle(unittest.TestCase):
    def setUp(self):
        self.b=request({'source':'drive 1 0 1\ndelay 3\nhalt'})['bundle']
    def test_program(self):
        m=Mock();h=Host(m.write,m.read)
        program(h,self.b)
        expected=[tuple(x) for x in commands(self.b)]
        # Host.load/contract omits final address selection until START.
        self.assertEqual(m.commands,expected[:-2])
        h.start()
        self.assertEqual(m.commands,expected+[(3,0)])
    def test_tampering(self):
        for field,value in [('words',['00000000']),('program_sha256','0'*64),('entry',1),('schema','bad')]:
            b=copy.deepcopy(self.b);b[field]=value
            with self.assertRaises(ValueError):validate(b)
        for k,v in [('budget',1),('allowed',0)]:
            b=copy.deepcopy(self.b);b['contract'][k]=v;b['covers_inferred_envelope']=True
            with self.assertRaises(ValueError):validate(b)
        b=request({'source':'drive 1 1 1\nhalt'})['bundle'];b['contract']['open_drain']=1
        with self.assertRaises(ValueError):validate(b)
    def test_loop_and_explicit_fault(self):
        b=request({'source':'a: jmp a','contract':{'budget':10,'allowed':0,'open_drain':0}})['bundle']
        with self.assertRaises(ValueError):validate(b)
        b=request({'source':'fail'})['bundle']
        self.assertEqual(validate(b)[2]['terminals'],['explicit_fail'])
if __name__=='__main__':unittest.main(verbosity=2)
