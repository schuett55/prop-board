"""Made-up server, made-up players. python test.py"""
import json,threading,subprocess,sys,os,glob,csv,random,shutil
from http.server import BaseHTTPRequestHandler,HTTPServer
from datetime import datetime,timezone,timedelta
import compare
Z=lambda t:t.strftime('%Y-%m-%dT%H:%M:%SZ');N=datetime.now(timezone.utc);SEEN=[]
def odds(s):
  ps=[f'Test Man{chr(65+i)}' for i in range(5)];out=[]
  for b in('underdog','fanduel','draftkings','betmgm'):
    a=[dict(name=n,description=p,point=9.5+5*i,price=1.8,**({'multiplier':round(.7+.1*i,2)} if b=='underdog' else {})) for p in ps for i in range(5) for n in('Over','Under')]
    out.append(dict(key=b,markets=[dict(key='player_points_alternate' if s=='nba' else 'player_rush_yds_alternate',last_update=Z(N-timedelta(seconds=60)),outcomes=a)]))
  return dict(bookmakers=out)
class H(BaseHTTPRequestHandler):
  def log_message(s,*a):pass
  def do_GET(s):
    SEEN.append(s.path);bad='WRONGKEY' in s.path;d=dict(error_code='INVALID_KEY') if bad else odds('nba' if 'nba' in s.path else 'nfl') if '/odds' in s.path else [dict(id='old',commence_time=Z(N-timedelta(hours=1))),dict(id='g2',commence_time=Z(N+timedelta(days=2))),dict(id='g1',commence_time=Z(N+timedelta(hours=2)))]
    s.send_response(401 if bad else 200);s.send_header('x-requests-remaining',LEFT);s.send_header('x-requests-last','0');s.end_headers();s.wfile.write(json.dumps(d).encode())
LEFT='450';v=HTTPServer(('127.0.0.1',0),H);threading.Thread(target=v.serve_forever,daemon=True).start()
def go(mode,k='SECRETTEST'):
  shutil.rmtree('/tmp/alttest',True);SEEN.clear();r=subprocess.run([sys.executable,'pull.py'],env=dict(os.environ,ODDSAPI_KEY=k,MODE=mode,ALTBASE=f'http://127.0.0.1:{v.server_port}',ALTOUT='/tmp/alttest'),capture_output=True,text=True);o=r.stdout+r.stderr;assert 'Test Man' not in o and (not k or k not in o),'leak';return r.returncode,o
assert go('check','')[0]==3 and not SEEN
assert go('check')[0]==0 and not any('/odds' in x for x in SEEN)
c,o=go('nfl','WRONGKEY');assert c==1 and 'INVALID_KEY' in o
c,o=go('both');assert c==0 and sum('/events/g1/odds' in x for x in SEEN)==2 and 'alternate 50' in o,o;print(o)
LEFT='50';go('both');assert not any('/odds' in x for x in SEEN);LEFT='450';go('both')
f=glob.glob('/tmp/alttest/nba*')[0]
def scr(ch=lambda i,r:r,n=5):
  R=[dict(player=f'Test Man{chr(65+p)} Jr.',stat='points',side=s,line=9.5+5*i,mult=round(.7+.1*i,2),open='yes',shot=Z(datetime.now(timezone.utc))) for p in range(n) for i in range(5) for s in('higher','lower')];R=[ch(i,dict(r)) for i,r in enumerate(R)];g=open('/tmp/scr.csv','w',newline='');w=csv.DictWriter(g,R[0]);w.writeheader();w.writerows(R);g.close();return compare.run(f,'/tmp/scr.csv','/tmp/cmp.csv')
assert scr()=='PASS'
assert scr(lambda i,r:dict(r,mult=r['mult']+.05) if i<4 else r)=='FAIL'
assert scr(lambda i,r:dict(r,line=77.5) if i<4 else r)=='FAIL'
assert scr(lambda i,r:dict(r,open='no') if i==0 else r)=='FAIL'
assert scr(n=2)=='TOO FEW'
assert scr(lambda i,r:dict(r,shot=Z(N-timedelta(minutes=9))))[:3]=='NOT'
print('ALL TRIAL TESTS PASS')
