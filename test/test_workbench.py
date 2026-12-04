import sys,unittest,json,threading,urllib.request,urllib.error
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from workbench import request,Handler,ThreadingHTTPServer
class Workbench(unittest.TestCase):
    def test_normal(self):
        r=request({'source':'drive 1 1 1\ndelay 3\nhalt'})
        self.assertEqual(r['simulation']['state'],'done')
        self.assertTrue(r['bundle']['covers_inferred_envelope'])
        self.assertEqual(r['simulation']['cycles'],5)
    def test_abstain_and_override(self):
        self.assertIsNone(request({'source':'a: jmp a'})['bundle'])
        r=request({'source':'a: jmp a','contract':{'budget':7,'allowed':0,'open_drain':0}})
        self.assertEqual((r['simulation']['cycles'],r['simulation']['reason']),(7,4))
        self.assertFalse(r['bundle']['covers_inferred_envelope'])
    def test_http(self):
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler);t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
        url=f'http://127.0.0.1:{server.server_port}'
        try:
            self.assertIn(b'Protocol Workbench',urllib.request.urlopen(url).read())
            self.assertIn('pulsetag',json.load(urllib.request.urlopen(url+'/examples')))
            q=urllib.request.Request(url+'/analyse',data=b'{"source":"halt"}',headers={'Content-Type':'application/json'})
            self.assertEqual(json.load(urllib.request.urlopen(q))['simulation']['state'],'done')
            q.add_header('Origin','https://example.com')
            with self.assertRaises(urllib.error.HTTPError) as cm:urllib.request.urlopen(q)
            self.assertEqual(cm.exception.code,403)
        finally:server.shutdown();server.server_close();t.join()
if __name__=='__main__':unittest.main(verbosity=2)
