"""Local-only assembler, analyser, and architectural simulation API."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import json,argparse
from asm import assemble
from analyse import analyse,digest
from model import Machine

ROOT=Path(__file__).resolve().parents[1]
EXAMPLES={p.stem:p for p in (ROOT/'examples').glob('*.asm')}
def request(payload):
    source=payload['source']
    if not isinstance(source,str) or len(source)>20000:raise ValueError('invalid source')
    words=assemble(source);r=analyse(words)
    c=payload.get('contract') or r['recommendation']
    if c is None:return {'analysis':r,'hex':[f'{w:08x}' for w in words],'simulation':None,'bundle':None}
    for k,lo,hi in [('budget',1,0xffffff),('allowed',0,255),('open_drain',0,255)]:
        if type(c[k]) is not int or not lo<=c[k]<=hi:raise ValueError('invalid '+k)
    c={k:c[k] for k in ('budget','allowed','open_drain')}
    stim=payload.get('stimulus',[[0,0]])
    if not isinstance(stim,list) or not 1<=len(stim)<=2000:raise ValueError('invalid stimulus')
    prev=-1
    for row in stim:
        if not isinstance(row,list) or len(row)!=2 or any(type(x) is not int for x in row):raise ValueError('stimulus must be [cycle,pins]')
        if not prev<row[0]<=100000 or not 0<=row[1]<=255:raise ValueError('stimulus order/range')
        prev=row[0]
    if stim[0][0]!=0:raise ValueError('stimulus must start at cycle zero')
    m=Machine(words,budget=c['budget'],allowed=c['allowed'],od_only=c['open_drain'])
    trace=[];j=0;prior=None
    for k in range(min(c['budget'],100000)):
        while j+1<len(stim) and stim[j+1][0]<=k:j+=1
        pin=stim[j][1];m.step(pin)
        state=(m.data,m.oe,pin,m.state)
        if state!=prior:
            if len(trace)<4096:trace.append([k+1,*state])
            prior=state
        if m.state!='running':break
    inferred=r['recommendation']
    covers=bool(inferred and c['budget']>=inferred['budget'] and not inferred['allowed']&~c['allowed'] and not c['open_drain']&inferred['allowed']&~inferred['open_drain'])
    bundle={'schema':'edgeloom-program-v1','entry':0,'words':[f'{w:08x}' for w in words],'program_sha256':digest(words),'contract':c,'covers_inferred_envelope':covers}
    return {'analysis':r,'hex':bundle['words'],'bundle':bundle,
            'simulation':{'cycles':m.cycles,'state':m.state,'reason':m.reason,'rx':m.rx,'trace':trace,
                          'trace_limit':4096,'trace_may_be_truncated':len(trace)==4096,'cycle_limit':100000}}

class Handler(BaseHTTPRequestHandler):
    def send_data(self,value,kind='application/json',status=200):
        body=json.dumps(value).encode() if kind=='application/json' else value
        self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(body)
    def do_GET(self):
        if self.path=='/':self.send_data((ROOT/'tools/workbench.html').read_bytes(),'text/html; charset=utf-8')
        elif self.path=='/examples':self.send_data({n:p.read_text() for n,p in EXAMPLES.items()})
        else:self.send_data({'error':'not found'},status=404)
    def do_POST(self):
        if self.path!='/analyse':return self.send_data({'error':'not found'},status=404)
        origin=self.headers.get('Origin')
        if origin and origin!=f'http://127.0.0.1:{self.server.server_port}':return self.send_data({'error':'origin refused'},status=403)
        if self.headers.get_content_type()!='application/json':return self.send_data({'error':'JSON required'},status=415)
        try:
            n=int(self.headers.get('Content-Length',0))
            if not 1<=n<=65536:raise ValueError('request size')
            self.send_data(request(json.loads(self.rfile.read(n))))
        except (ValueError,KeyError,TypeError,OverflowError) as e:self.send_data({'error':str(e)},status=400)

def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8095);a=p.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',a.port),Handler)
    print(f'EdgeLoom workbench: http://127.0.0.1:{server.server_port}',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=='__main__':main()
