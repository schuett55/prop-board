"""The whole program over two pretend days: starts, waits, asks, saves, starts itself again, reports. A pretend clock, PropLine and GitHub, a real git folder. No requests. python tests/test_earlylook_whole.py"""
import sys,os,io,json,gzip,re,subprocess,tempfile,time,contextlib,collections
from email.utils import formatdate
os.environ.update(PROPLINE_KEY='none',BOARD_PASS='made-up-board-only',GH_TOKEN='tok');HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,HERE);sys.path.insert(0,HERE+'/tests')
import earlylook as E,common as K
K.ITER=2;n=bad=0
def ck(w,ok,x=''):
  global n,bad;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',w,'' if ok else str(x)[-900:],flush=True)
iso=lambda t:E.datetime.fromtimestamp(t,E.timezone.utc).isoformat().replace('+00:00','Z');C=lambda d,h,m:E.ts(f'2027-01-{d:02}T{h:02}:{m:02}:00-06:00')
GAMES={f's{i}':C(3,*x) for i,x in enumerate([(16,0),(16,30),(17,0),(18,0),(19,0),(19,0)])};GAMES.update({f'm{i}':C(4,*x) for i,x in enumerate([(18,0),(19,0),(20,0),(21,0)])});GAMES['later']=C(5,18,0)
class R:
  def __init__(s,b,h=None,status=200):s.b=b;s.headers=h or {};s.status=status
  def read(s):return s.b
  def __enter__(s):return s
  def __exit__(s,*a):pass
def run(start,dates,left=4500,dead=(),quiet=(),burn=0,moved=None):
  root=tempfile.mkdtemp();subprocess.run(['git','init','-q','--bare',root+'/r.git'],check=True);cfg=root+'/cfg';open(cfg,'w').write(f'[url "{root}/r.git"]\n  insteadOf = https://x-access-token:tok@github.com/schuett55/prop-board.git\n');os.environ.update(GIT_CONFIG_GLOBAL=cfg)
  now=[start];asks=[];again=[0];rp,rt,rs,ru=subprocess.run,time.time,time.sleep,E.urllib.request.urlopen;boards=0
  use=lambda t:left-burn*((t%86400)/3600)-sum(t//86400==a//86400 for a in asks)
  def web(q,timeout=0):
    u=q if isinstance(q,str) else q.full_url
    if 'board.json' in u:return R(json.dumps(K.lock(json.dumps(dict(sch=dict(nba=dict(at=now[0]-600,g=[[i,iso(t),'x'] for i,t in GAMES.items()])))).encode())).encode())
    assert '/odds?' in u,u;asks.append(now[0]);t=now[0];now[0]+=2
    if len(asks) in dead:raise OSError('down')
    D=[]
    for i,tip in GAMES.items():
      if moved and moved[0]==i and t>moved[2]:tip=moved[1]
      D.append(dict(id=i,commence_time=iso(tip),home_team='H',away_team='A',bookmakers=[dict(key=b,markets=[dict(key='player_points',last_update=iso(t-9),suspended_at=None,line_type='main',outcomes=[dict(name=s,description='Al Bee',price=-110,point=10.5,last_seen_at=iso(t-9),last_change_at=iso(t-9000)) for s in('Over','Under')])]) for b in('fanduel','draftkings','betmgm')]))
    b=gzip.compress(json.dumps(D).encode());return R(b,{'Date':formatdate(t,usegmt=True),'Content-Encoding':'gzip','Content-Length':str(len(b)),'X-Daily-Remaining':str(int(use(t)))})
  class Op:
    def open(s,q,timeout=0):
      u=q.full_url;h=(now[0]-60)//3600*3600+60  # the app's board, once an hour, a minute after
      if any(a<=now[0]<z for a,z in quiet):raise OSError('GitHub down')
      if 'refresh.yml' in u:return R(b'{"workflow_runs":[{"id":1}]}')
      if '/runs/1/jobs' in u:return R(b'{"jobs":[{"id":2}]}')
      return R(f"{iso(h).replace('Z','.1234567Z')} Board built with 4 games. Requests left today: {int(use(h))} resets {int(h//86400*86400+86400)}\n".encode())
  def sub(a,**k):
    if a[0]=='gh':again[0]+=1;ck_[0]&=a[-1]=='run=earlylook.py trial '+dates;return
    return rp(a,**k)
  ck_=[True];out=io.StringIO();E.subprocess.run=sub;E.time.time=lambda:now[0]
  def slp(x):
    assert x>=0;now[0]+=x
  E.time.sleep=slp;E.urllib.request.urlopen=web;bo=E.urllib.request.build_opener;E.urllib.request.build_opener=lambda *a:Op()
  try:
    with contextlib.redirect_stdout(out):
      for i in range(40):
        g=again[0];sys.argv=['earlylook.py','trial',dates];t0=now[0];E.main();longest=now[0]-t0;assert longest<5.75*3600,longest
        now[0]+=90
        if again[0]==g:break
      now[0]+=3600;sys.argv=['earlylook.py','report'];E.main()
  finally:E.subprocess.run,E.time.time,E.time.sleep,E.urllib.request.urlopen=rp,rt,rs,ru;E.urllib.request.build_opener=bo;os.environ.pop('GIT_CONFIG_GLOBAL')
  f=rp(['git','--git-dir',root+'/r.git','ls-tree','-r','--name-only','earlylook'],capture_output=True,text=True).stdout.split();return asks,out.getvalue(),f,i+1,ck_[0]
c=lambda f,x:sum(a.startswith(x) for a in f);D='2027-01-03,2027-01-04';ST=C(2,21,3)
A,o,f,jobs,same=run(ST,D)
ck('two whole days: 18 requests, 18 looks saved, 18 written down, the list of games fixed once',len(A)==18 and c(f,'trial/')==18 and c(f,'claims/')==18 and c(f,'planned/')==1,(len(A),f[-3:],o));ck('it started itself again with the same dates, no job too long',same and 5<jobs<25,jobs)
L=E.plan({i:t for i,t in GAMES.items() if i!='later'},ST,ST+9e5);ck('every look within 20 seconds of its time',all(abs(a-l['at'])<20 for a,l in zip(sorted(A),L)),[a-l['at'] for a,l in zip(sorted(A),L)]);ck('all covered: 100%, 10 of 10 games twice',"EL cutoff looks: games due 10, seen 10" in o and "EL closing looks: games due 10, seen 10" in o and '100.0% still proven' in o,o)
ck('nothing private in the log',not re.search(r'Al Bee|player_|made-up|tok\b|fanduel',o),o)
A,o,f,*_=run(ST,D,dead=range(1,99));ck('PropLine down for two days: stops at 20 tries, 0 looks',len(A)==20 and c(f,'trial/')==0 and 'games due 10, seen 0' in o,(len(A),o))
A,o,f,*_=run(ST,D,left=1400);ck('under the reserve all along: no request at all, all 10 games counted as missed',not A and 'EL cutoff looks: games due 10, seen 0' in o,(len(A),o))
A,o,f,*_=run(ST,D,quiet=[(C(3,18,0),C(4,1,0))]);ck('after the 6 PM reset nobody can say what is left: no request till it can, and those closings count as missed',not any(C(3,18,0)<=a<C(4,1,0) for a in A) and 'EL closing looks: games due 10, seen 8' in o and '80.0% still proven' in o,(len(A),o))
A,o,f,*_=run(ST,D,left=5000,burn=330);x=[a for a in A];ck('a heavy football Sunday: every request still leaves 1,500 after the app',all(5000-330*((a%86400)/3600)-20>=1500 for a in x) and len(x)<18,(len(x),o))
A,o,f,*_=run(ST,D,moved=('s0',C(3,18,30),C(3,10,0)));ck('a game moved after its first look: counted against the coverage',"'tip time changed': 1" in o and '90.0% still proven' in o,o)
print(f'WHOLE RUN TESTS {n} failed {bad}');sys.exit(bool(bad))
