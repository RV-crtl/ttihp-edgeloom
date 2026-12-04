import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from host import Host
class Mock:
    def __init__(self):self.ack=0;self.commands=[];self.status=0;self.prior=None
    def write(self,v):
        if v>>7!=self.ack:
            assert self.prior is not None and self.prior&127==v&127
            self.ack=v>>7;self.commands.append((v>>4&7,v&15))
        self.prior=v
    def read(self):return self.status|self.ack
class Tests(unittest.TestCase):
    def test_loader(self):
        m=Mock();h=Host(m.write,m.read);h.load([0x12345678,0xabcdef09]);h.start()
        self.assertEqual(m.commands,[(6,0),(0,0),(1,0)]+[(2,int(c,16)) for c in '12345678abcdef09']+[(0,0),(1,0),(3,0)])
    def test_running_refusal(self):
        m=Mock();h=Host(m.write,m.read);m.status=2
        with self.assertRaises(RuntimeError):h.load([0])
        with self.assertRaises(RuntimeError):h.read_rx()
    def test_contract_encoding(self):
        m=Mock();h=Host(m.write,m.read);h.contract(0x123456,0xa5,0x03)
        self.assertEqual(m.commands,[(7,int(c,16)) for c in '123456a503'])
        with self.assertRaises(ValueError):h.contract(0)
        m.status=2
        with self.assertRaises(RuntimeError):h.contract(10)
    def test_timeout(self):
        h=Host(lambda v:None,lambda:0,timeout=0.001)
        with self.assertRaises(TimeoutError):h.command(6)
if __name__=='__main__':unittest.main(verbosity=2)
