"""Synthetic packaging controls; these do not represent ASIC signoff."""
import unittest,json,zipfile
import test_signoff as fixtures
from release_package import build,sha256
class Package(unittest.TestCase):
    def setUp(self):
        self.f=fixtures.Signoff();self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        f=self.f
        f.run['conclusion']='success'
        f.jobs['jobs'].append(dict(name='viewer',run_id=f.rid,head_sha=f.sha,status='completed',conclusion='success'))
        self.out=f.root/'output.zip'
        self.save()
    def save(self):
        f=self.f
        for n,o in [('run.json',f.run),('jobs.json',f.jobs),('audit.json',f.result())]:
            f.put(n,json.dumps(o).encode())
    def package(self):
        f=self.f;return build(f.root,self.out,f.run,f.jobs,f.src)
    def test_valid_fixture(self):
        m=self.package()
        self.assertTrue(m['strict_pass'])
        with zipfile.ZipFile(self.out) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(json.loads(z.read('MANIFEST.json')),m)
            for n,h in m['sha256'].items():self.assertEqual(sha256(z.read(n)),h)
    def test_electrical_failure(self):
        self.f.metrics['design__max_fanout_violation__count']=1
        self.f.write_metrics();self.save()
        with self.assertRaisesRegex(ValueError,'Strict audit did not pass'):self.package()
        self.assertFalse(self.out.exists())
    def test_changed_file(self):
        self.f.put('tt_submission/tt_submission/'+fixtures.TOP+'.gds',b'changed')
        with self.assertRaisesRegex(ValueError,'saved audit differs'):self.package()
    def test_bad_viewer(self):
        self.f.jobs['jobs'][-1]['conclusion']='failure';self.save()
        with self.assertRaisesRegex(ValueError,'viewer'):self.package()
    def test_official_failure(self):
        self.f.run['conclusion']='failure';self.save()
        with self.assertRaisesRegex(ValueError,'official GDS'):self.package()
    def test_forged_report(self):
        a=self.f.result();a['commit']='2'*40
        self.f.put('audit.json',json.dumps(a).encode())
        with self.assertRaisesRegex(ValueError,'saved audit differs'):self.package()
if __name__=='__main__':unittest.main(verbosity=2)
