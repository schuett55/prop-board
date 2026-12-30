import json,threading,subprocess,sys,os
from http.server import BaseHTTPRequestHandler,HTTPServer
SEEN=[]
class H(BaseHTTPRequestHandler):
  def log_message(s,*a):pass
  def go(s):
    b=json.loads(s.rfile.read(int(s.headers.get('Content-Length') or 0)) or '{}');SEEN.append((s.path,b));est=b.get('estimate') or s.path!='/fantasy';al=[dict(participant='Secret Man',market='Points',line=l,multiplier=m,start='x') for l,m in((14.5,.8),(19.5,1.1),(24.5,1.6))]
    s.send_response(200);s.send_header('X-Credits-Last','0' if est else '50');s.send_header('X-Credits-Remaining','4900');s.end_headers();s.wfile.write(json.dumps(dict(picks=[dict(participant='Secret Man',market='Points',line=19.5,start='x')],altPicks=al)).encode())
  do_GET=do_POST=go
v=HTTPServer(('127.0.0.1',0),H);threading.Thread(target=v.serve_forever,daemon=True).start()
def go(m,k='KEYTEST'):
  SEEN.clear();r=subprocess.run([sys.executable,'ppull.py'],env=dict(os.environ,PPROF_KEY=k,MODE=m,PPBASE=f'http://127.0.0.1:{v.server_port}',ALTOUT='/tmp/ppt',GAP='0'),capture_output=True,text=True);o=r.stdout+r.stderr;assert 'Secret' not in o and (not k or k not in o) and 'Traceback' not in o,o;return r.returncode,o
assert go('ppcheck','')[0]==3 and not SEEN
c,o=go('ppcheck');assert 'credits used 0' in o and all(b.get('estimate') for p,b in SEEN if p=='/fantasy')
c,o=go('ppsample');assert len(SEEN)==4 and 'credits used 200' in o and 'differ from a known standard one 2' in o,o
print('ALL PP TESTS PASS')
