"""Synthetic fixture tests, not physical signoff evidence."""
import copy,csv,json,sys,tempfile,unittest
from pathlib import Path
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parent))
from signoff_audit import audit,EXPECTED,PRECHECK,ZERO,CORNERS,TOP,WAIT_TEST

class Signoff(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.sha='1'*40;self.rid=42
        self.run=dict(id=self.rid,head_sha=self.sha,name='gds',status='completed',head_branch='main',path='.github/workflows/gds.yaml',repository={'full_name':'RV-crtl/ttihp-edgeloom'})
        self.jobs={'jobs':[dict(name=n,run_id=self.rid,head_sha=self.sha,status='completed',conclusion='success') for n in ('gds','gl_test','precheck')]}
        self.src={'src/project.v':b'// synthetic RTL','src/config.json':b'{}','info.yaml':b'  tiles: "8x4"\n'}
        for n,b in self.src.items():self.put('tt_submission/'+n,b)
        self.put('tt_submission/tt_submission/commit_id.json',json.dumps(dict(commit=self.sha,repo='https://github.com/RV-crtl/ttihp-edgeloom',workflow_url='https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/42')).encode())
        self.put('tt_submission/tt_submission/pdk.json',b'{"PDK":"ihp-sg13cmos5l"}')
        self.put('tt_submission/tt_submission/resolved.json',b'{"CLOCK_PERIOD":20}')
        for ext in ('gds','lef','v','nom.spef'):self.put('tt_submission/tt_submission/'+TOP+'.'+ext,b'synthetic only')
        self.metrics=dict.fromkeys(ZERO,0)
        for key in ZERO[-3:]:
            for c in CORNERS:self.metrics[key+'__corner:'+c]=0
        for k in ('setup','hold'):
            for suffix in ('',)+tuple('__corner:'+c for c in CORNERS):
                self.metrics[f'timing__{k}__ws{suffix}']=0.1
                self.metrics[f'timing__{k}__tns{suffix}']=0
        for k in ('design__instance__count__stdcell','design__instance__area__stdcell','design__core__area','design__die__area'):self.metrics[k]=10
        self.metrics['design__instance__utilization__stdcell']=0.25
        self.write_metrics();self.xml('gatelevel_test_results',EXPECTED,True);self.xml('precheck_reports',PRECHECK,False)
    def put(self,n,b):
        p=self.root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    def write_metrics(self):
        self.put('tt_submission/tt_submission/stats/metrics.csv',''.join(f'{k},{v}\n' for k,v in self.metrics.items()).encode())
    def xml(self,name,cases,gate,failed=None):
        r=ET.Element('testsuite')
        for n in sorted(cases):
            a=dict(zip(('classname','name'),n.rsplit('.',1))) if gate else {'name':n}
            c=ET.SubElement(r,'testcase',a)
            if n==failed:ET.SubElement(c,'failure')
        self.put(name+'/results.xml',ET.tostring(r))
    def result(self):return audit(self.root,self.run,self.jobs,self.src)
    def test_positive_fixture(self):self.assertTrue(self.result()['passed'])
    def test_wait_inventory(self):
        self.src['src/project.v']=b'// wait_uncleared'
        self.put('tt_submission/src/project.v',self.src['src/project.v'])
        self.assertFalse(self.result()['passed'])
        self.xml('gatelevel_test_results',EXPECTED|{WAIT_TEST},True)
        self.assertTrue(self.result()['passed'])
    def test_wrong_job(self):
        self.jobs['jobs'][1]['head_sha']='2'*40;self.assertFalse(self.result()['passed'])
    def test_changed_source(self):
        self.put('tt_submission/src/project.v',b'changed');self.assertFalse(self.result()['passed'])
    def test_missing_metric(self):
        del self.metrics['timing__setup__ws'];self.write_metrics();self.assertFalse(self.result()['passed'])
    def test_negative_slack(self):
        self.metrics['timing__hold__ws__corner:'+CORNERS[0]]=-0.01;self.write_metrics();self.assertFalse(self.result()['passed'])
    def test_corner_electrical(self):
        self.metrics[ZERO[-1]+'__corner:'+CORNERS[0]]=1;self.write_metrics();self.assertFalse(self.result()['passed'])
    def test_missing_routed_case(self):
        self.xml('gatelevel_test_results',EXPECTED-{'test_reset.delay_reset_restart'},True);self.assertFalse(self.result()['passed'])
    def test_failed_routed_case(self):
        self.xml('gatelevel_test_results',EXPECTED,True,'test_reset.delay_reset_restart');self.assertFalse(self.result()['passed'])
    def test_failed_precheck(self):
        self.xml('precheck_reports',PRECHECK,False,'KLayout SG13CMOS5L DRC');self.assertFalse(self.result()['passed'])
    def test_missing_precheck(self):
        self.xml('precheck_reports',PRECHECK-{'Pin check'},False);self.assertFalse(self.result()['passed'])
if __name__=='__main__':unittest.main(verbosity=2)
