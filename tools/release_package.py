"""Package a strict-pass official fabrication run. Never waive the audit."""
import argparse, hashlib, json, subprocess, zipfile
from pathlib import Path
from signoff_audit import audit, SOURCE, TOP


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def build(root, out, run, jobs, expected_source):
    # Rerun the audit on the same bytes used for packaging. A report alone
    # is not trusted. The workflow acquires the archives from GitHub.
    result = audit(root, run, jobs, expected_source)
    if not result['passed']:
        raise ValueError('Strict audit did not pass: ' + '; '.join(result['errors']))
    if result != json.loads((root/'audit.json').read_text()):
        raise ValueError('saved audit differs from repeated audit')
    if run.get('conclusion') != 'success':
        raise ValueError('official GDS workflow did not finish successfully')
    viewers=[j for j in jobs['jobs'] if j['name']=='viewer']
    if len(viewers)!=1 or viewers[0].get('run_id')!=run['id'] or viewers[0].get('head_sha')!=run['head_sha'] or viewers[0].get('conclusion')!='success':
        raise ValueError('viewer job missing or unsuccessful')
    entries={}
    for folder in ('tt_submission','gatelevel_test_results','precheck_reports'):
        for p in sorted((root/folder).rglob('*')):
            if p.is_symlink(): raise ValueError('symlink in artifact: '+str(p))
            if p.is_file(): entries[p.relative_to(root).as_posix()]=p.read_bytes()
    for name in ('run.json','jobs.json','audit.json'):
        entries[name]=(root/name).read_bytes()
    m=result['metrics']; commit=result['commit']; rid=result['run']
    repo='https://github.com/RV-crtl/ttihp-edgeloom'
    fields=f'''# EdgeLoom — verified release

Strict internal electrical audit: PASS. Official fabrication workflow: PASS.
This is a verified design-flow result, not measured silicon or a submitted entry.

**Exact fabrication commit:** {commit}
**Official fabrication:** {repo}/actions/runs/{rid}
**Repository snapshot:** {repo}/tree/{commit}
**Technical write-up:** {repo}/blob/{commit}/docs/WRITEUP.md
**Project:** EdgeLoom — Contract-Guarded Programmable Protocol Processor
**Description:** A reloadable 64-word timed GPIO engine for eight bidirectional pins, with conservative execution-contract inference and independently enforced deadlines, output permissions and open-drain restrictions. Eleven examples cover seven signalling families. The analyser abstains if a bounded envelope cannot be established. The programming tools, formal properties and independent pin-level tests are available in the repository.
**Process:** IHP SG13CMOS5L; 8x4 tiles; 50 MHz physical constraint (20 MHz example clock).
**Verification:** {len(result['routed_tests'])}/{len(result['routed_tests'])} routed regression groups; official fabrication precheck and strict audit pass. Zero reported route/Magic DRC, LVS, antenna, slew, fanout and capacitance violations. Worst setup {m['timing__setup__ws']:.6f} ns; worst hold {m['timing__hold__ws']:.6f} ns; both TNS zero. Standard-cell area {m['design__instance__area__stdcell']/1e6:.6f} mm2; utilisation {100*m['design__instance__utilization__stdcell']:.4f}%.
**AI assistance:** OpenAI ChatGPT assisted architecture, RTL, tools, verification, physical-design analysis and documentation. The entrant independently exercised local software. No manufactured silicon is claimed.

Use the form's actual field labels and limits. Confirm entrant identity, eligibility and declarations personally. The official GDS, LEF, netlist and reports are in tt_submission/. The separately recorded audit and exact run metadata accompany this archive.
'''
    entries['RELEASE_ENTRY.md']=fields.encode()
    manifest={'schema':'edgeloom-release-v1','strict_pass':True,'run':rid,'commit':commit,'sha256':{n:sha256(b) for n,b in sorted(entries.items())}}
    entries['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    out.parent.mkdir(parents=True,exist_ok=True)
    temp=out.with_suffix('.tmp')
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for n,b in sorted(entries.items()):z.writestr(n,b)
    with zipfile.ZipFile(temp) as z:
        if z.testzip() is not None or set(z.namelist())!=set(entries):raise ValueError('corrupt package')
        for n,h in manifest['sha256'].items():
            if sha256(z.read(n))!=h:raise ValueError('checksum mismatch: '+n)
    temp.replace(out)
    print(f'RELEASE PASS {commit} run={rid} sha256={sha256(out.read_bytes())}')
    return manifest


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    run=json.loads((a.root/'run.json').read_text());jobs=json.loads((a.root/'jobs.json').read_text());sha=run['head_sha']
    if len(sha)!=40 or any(c not in '0123456789abcdef' for c in sha):raise ValueError('invalid commit')
    src={name:subprocess.check_output(['git','show',sha+':'+name]) for name in SOURCE}
    build(a.root,a.out,run,jobs,src)
if __name__=='__main__':main()
