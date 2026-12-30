import json,threading,subprocess,sys,os
from http.server import BaseHTTPRequestHandler,HTTPServer
SEEN=[];OK=[200]
class H(BaseHTTPRequestHandler):
  def log_message(s,*a):pass
  def do_GET(s):
    SEEN.append((s.path,dict(s.headers)));c=OK[0] if 'alternates' in s.path else 200
    d=dict(error=dict(code='PLAN_LIMIT')) if c!=200 else dict(data=[dict(line=x,selections=[dict(side='higher',payout_multiplier=1.2,available=True)]) for x in(9.5,14.5)]) if 'alternates' in s.path else dict(data=[dict(id=f'udm_{i}',player=dict(name=f'Secret Man{i//2}'),has_alternates=i%3>0) for i in range(40)])
    s.send_response(c);s.end_headers();s.wfile.write(json.dumps(d).encode())
v=HTTPServer(('127.0.0.1',0),H);threading.Thread(target=v.serve_forever,daemon=True).start()
def go(m,k='KEYTEST'):
  SEEN.clear();r=subprocess.run([sys.executable,'udpull.py'],env=dict(os.environ,UDAPI_KEY=k,MODE=m,UDBASE=f'http://127.0.0.1:{v.server_port}/api/v1',ALTOUT='/tmp/udt',GAP='0'),capture_output=True,text=True);o=r.stdout+r.stderr;assert 'Secret Man' not in o and (not k or k not in o) and 'Traceback' not in o,o;assert not any('user_request' in p or any(h.lower().startswith('x-') for h in q) for p,q in SEEN);return r.returncode,o
assert go('udcheck','')[0]==3 and not SEEN
c,o=go('udcheck');assert 'ALTERNATES OPEN' in o and len(SEEN)==2
c,o=go('udsample');assert len(SEEN)==18 and 'credits used, by their price list 18' in o,o
OK[0]=402;c,o=go('udcheck');assert 'REFUSED projections alternates 402 PLAN_LIMIT' in o,o
print('ALL UD TESTS PASS')
