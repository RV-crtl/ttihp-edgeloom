"""Audit an official Tiny Tapeout run. This checks evidence, not silicon.

The caller must obtain jobs/run metadata and the three named artifacts from
the SAME authenticated GitHub run. The workflow does that; arbitrary offline
inputs are not authenticated. No extracted archive contents are executed.
"""
import argparse,csv,hashlib,io,json,math,subprocess
from pathlib import Path
import xml.etree.ElementTree as ET

TOP='tt_um_rv_crtl_edgeloom'
EXPECTED={
 'test.protocol_programs','test.bounded_wait_and_invalid_programs',
 'test.loader_and_abort','test.contract_enforcement','test_bus.uart_wire',
 'test_bus.spi16_wire','test_bus.i2c_wire','test_advanced.led_wire',
 'test_advanced.onewire_slots','test_pulsetag.pulsetag_wire','test_reset.delay_reset_restart'}
ZERO=('route__drc_errors','magic__drc_error__count','route__antenna_violation__count',
      'design__lvs_error__count','design__lint_error__count','design__lint_warning__count',
      'design__max_slew_violation__count','design__max_fanout_violation__count',
      'design__max_cap_violation__count')
PRECHECK={'KLayout pin label overlapping drawing','KLayout SG13CMOS5L DRC','KLayout zero area','KLayout Checks','Pin check','Boundary check','Layer check','Cell name check','Analog pin check','Verilog syntax check'}
SOURCE=('src/project.v','src/config.json','info.yaml')
WAIT_TEST='test_reset.wait_counter_boundaries'
CORNERS=('nom_fast_1p32V_m40C','nom_typ_1p20V_25C','nom_slow_1p08V_125C')
def digest(data):return hashlib.sha256(data).hexdigest()
def unique(root,name):
    p=[x for x in root.rglob(name) if x.is_file()]
    if len(p)!=1:raise ValueError(f'expected exactly one {name}, found {len(p)}')
    return p[0]
def audit(root,run,jobs,expected_source):
    errors=[];metrics={};hashes={};results={};counts={}
    def require(ok,msg):
        if not ok:errors.append(msg)
    def check(fn):
        try:fn()
        except (ValueError,KeyError,OSError,TypeError,ET.ParseError,AttributeError,OverflowError) as e:errors.append(str(e))
    sha=run['head_sha'];rid=run['id'];repo=run['repository']['full_name']
    require(repo=='RV-crtl/ttihp-edgeloom','unexpected repository')
    require(run.get('name')=='gds' and run.get('status')=='completed' and run.get('head_branch')=='main','not a completed official main GDS run')
    require(run.get('path','').split('@')[0]=='.github/workflows/gds.yaml','unexpected workflow path')
    for name in ('gds','precheck','gl_test'):
        matches=[j for j in jobs['jobs'] if j['name']==name]
        require(len(matches)==1 and all(j['run_id']==rid and j['head_sha']==sha and j['status']=='completed' and j['conclusion']=='success' for j in matches),f'{name}: missing or unsuccessful exact-run job')
    def physical():
        sub=root/'tt_submission';meta=json.loads(unique(sub,'commit_id.json').read_text())
        require(meta['commit']==sha and meta['repo']==f'https://github.com/{repo}' and meta['workflow_url']==f'https://github.com/{repo}/actions/runs/{rid}','fabrication artifact provenance mismatch')
        pdk=json.loads(unique(sub,'pdk.json').read_text())
        require(pdk['PDK']=='ihp-sg13cmos5l','wrong PDK')
        resolved=json.loads(unique(sub,'resolved.json').read_text())
        require(resolved['CLOCK_PERIOD']==20,'20 ns clock constraint not met')
        for name in SOURCE:
            actual=(sub/name).read_bytes()
            hashes[name]=digest(actual)
            require(actual==expected_source[name],f'archive source mismatch: {name}')
        info=expected_source['info.yaml'].decode()
        require(any(l.strip() in ('tiles: "8x4"',"tiles: '8x4'",'tiles: 8x4') for l in info.splitlines()),'wrong tile allocation')
        for ext in ('gds','lef','v','nom.spef'):
            p=unique(sub,f'{TOP}.{ext}');data=p.read_bytes()
            require(bool(data),f'empty {ext}')
            hashes[p.name]=digest(data)
        rows=list(csv.reader(io.StringIO(unique(sub,'metrics.csv').read_text())))
        require(all(len(row)==2 for row in rows),'malformed metric row')
        raw=dict(rows)
        require(len(raw)==len(rows),'duplicate metric names')
        def val(key):
            x=float(raw[key])
            if not math.isfinite(x):raise ValueError('non-finite metric '+key)
            metrics[key]=x;return x
        for key in ZERO:require(val(key)==0,key+' nonzero')
        for key in ZERO[-3:]:
            for c in CORNERS:
                k=key+'__corner:'+c
                require(val(k)==0,k+' nonzero')
        for kind in ('setup','hold'):
            for suffix in ('',)+tuple('__corner:'+c for c in CORNERS):
                require(val(f'timing__{kind}__ws{suffix}')>=0,'negative '+kind+' slack '+suffix)
                require(val(f'timing__{kind}__tns{suffix}')==0,'nonzero '+kind+' TNS '+suffix)
        for key in ('design__instance__count__stdcell','design__instance__area__stdcell','design__core__area','design__die__area'):
            require(val(key)>0,key+' not positive')
        require(0<val('design__instance__utilization__stdcell')<=1,'invalid utilisation')
    def gate():
        p=unique(root/'gatelevel_test_results','results.xml');hashes['routed-results.xml']=digest(p.read_bytes())
        cases=list(ET.parse(p).getroot().iter('testcase'))
        for c in cases:
            name=c.attrib['classname']+'.'+c.attrib['name']
            require(name not in results,'duplicate test '+name)
            results[name]='fail' if any(c.find(k) is not None for k in ('failure','error','skipped')) else 'pass'
        expected=EXPECTED|({WAIT_TEST} if b'wait_uncleared' in expected_source['src/project.v'] else set())
        require(set(results)==expected and len(cases)==len(expected),'incomplete or unexpected routed test inventory')
        require(all(v=='pass' for v in results.values()),'routed regression contains failure/error/skip')
    def precheck():
        files=[p for p in (root/'precheck_reports').rglob('*') if p.is_file()]
        require(bool(files) and any(p.stat().st_size for p in files),'missing precheck report files')
        for p in files:hashes['precheck/'+str(p.relative_to(root/'precheck_reports'))]=digest(p.read_bytes())
        cases=list(ET.parse(unique(root/'precheck_reports','results.xml')).getroot().iter('testcase'))
        names=[c.attrib['name'] for c in cases]
        require(set(names)==PRECHECK and len(names)==len(PRECHECK),'incomplete or unexpected precheck inventory')
        require(all(not any(c.find(k) is not None for k in ('failure','error','skipped')) for c in cases),'precheck contains failure/error/skip')
    for fn in (physical,gate,precheck):check(fn)
    return {'schema':'edgeloom-signoff-audit-v1','run':rid,'commit':sha,
            'passed':not errors,'errors':errors,'metrics':metrics,'routed_tests':results,'sha256':hashes,
            'scope':'Artifact evidence and strict internal electrical limits; no measured silicon claim. Viewer deployment not required.'}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True)
    p.add_argument('--run',type=Path,required=True);p.add_argument('--jobs',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    run=json.loads(a.run.read_text());jobs=json.loads(a.jobs.read_text())
    sha=run['head_sha']
    if len(sha)!=40 or any(c not in '0123456789abcdef' for c in sha):raise ValueError('invalid commit')
    src={name:subprocess.check_output(['git','show',sha+':'+name]) for name in SOURCE}
    report=audit(a.root,run,jobs,src);a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
    return 0 if report['passed'] else 1
if __name__=='__main__':raise SystemExit(main())
