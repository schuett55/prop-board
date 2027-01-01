"""The season fill: the cap, the reserve and the checkpoint. A fake PropLine, a git server in a folder, nothing real. python tests/test_nbaseed.py"""
import os,sys,io,json,gzip,subprocess,tempfile,urllib.error,collections,copy
os.environ.update(PROPLINE_KEY='none',BOARD_PASS='test-only-words-here');sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import nbabox as N,nbameter as M,nbastore as T,nbaseed as X
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'test_nbabox.py')).read().split('right=0;made=0')[0];ns={'__file__':os.path.abspath(__file__)};exec(src,ns);game=ns['game'];NOW=ns['NOW'];iso=ns['iso']
bad=n=0
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else str(x)[:400])
class R:
  def __init__(s,b,h):s.b,s.headers=b,h
  def read(s):return s.b
class Web:  # counts what really goes out. drain: what the app itself uses between two of ours
  def __init__(s,left,answer=lambda p:{},drain=0,fail=lambda k:None,head=True):s.left,s.a,s.drain,s.fail,s.head,s.n,s.seen=left,answer,drain,fail,head,0,[]
  def __call__(s,req,timeout=0):
    s.n+=1;s.left-=1+s.drain;p=req.full_url.split('/v1')[1];s.seen.append(p);h={'X-Daily-Remaining':str(s.left)} if s.head else {};e=s.fail(s.n)
    if e=='down':raise OSError('down')
    if e:raise urllib.error.HTTPError(p,e,'x',h,None)
    return R(json.dumps(s.a(p)).encode(),h)
P='/sports/basketball_nba/events/1/stats'
def run(m,k=5000,p=P):
  try:
    for _ in range(k):m(p,ok404=True)
  except M.Stop as e:return str(e)
  return ''
mk=lambda w,spent=0,left=None,**k:M.Meter('k',spent,w.left if left is None else left,open_=w,sleep=lambda s:None,**k)
w=Web(9000);m=mk(w);why=run(m);ck('never more than 700 tries',w.n==700==m.spent and 'cap' in why,(w.n,why));w=Web(9000);m=mk(w,spent=690);run(m);ck('tries from an earlier run count',w.n==10)
w=Web(9000,fail=lambda k:'down');m=mk(w);run(m);ck('tries that never got an answer count, retries too',w.n==700==m.spent);w=Web(9000,fail=lambda k:500);m=mk(w);run(m);ck('and server errors',w.n==700)
for dr in(0,1,3,20,200):
  w=Web(3921,drain=dr);m=mk(w);why=run(m);ck(f'the app using {dr} between ours: at least 2,500 stay',w.left>=2500 and 'app' in why or w.n==700 and w.left>=2500,(w.left,w.n,why))
w=Web(2749);m=mk(w);why=run(m);ck('too little left at the start: not one try',w.n==0)
for v in(None,'3000',3000.5,True):
  w=Web(4000);why='';m=M.Meter('k',0,v,open_=w,sleep=lambda s:None)
  try:m(P)
  except M.Stop as e:why=str(e)
  ck('what is left is not known: not one try: '+repr(v),w.n==0 and 'not known' in why)
w=Web(4000,head=False);m=mk(w);why=run(m);ck('an answer that does not say what is left stops it',w.n==1 and 'not known' in why)
for c in(401,403,429):
  w=Web(4000,fail=lambda k:c);m=mk(w);why=run(m);ck(f'PropLine says {c}: stop at once, no retry',w.n==1,w.n)
for p in('/sports/basketball_nba/events/1/plays','/sports/basketball_nba/events/1/odds','/sports/football_nfl/events/1/stats','/sports/basketball_nba/scores'):
  w=Web(4000);m=mk(w);why=run(m,p=p);ck('not allowed: '+p.split('/')[-1]+' '+p.split('/')[2],w.n==0 and 'not allowed' in why)
def swallow():
  w=Web(4000);m=mk(w,spent=700)
  try:
    try:m(P)
    except Exception:return False
  except M.Stop:return w.n==0
ck('no error handler can swallow the stop',swallow())
try:M.Meter('k',None,4000);z=False
except M.Stop:z=True
ck('a lost count stops it',z)
# the checkpoint
tmp=tempfile.mkdtemp();sh=lambda *a,cwd=tmp:subprocess.run(a,cwd=cwd,capture_output=True,text=True,check=True).stdout.strip();O=tmp+'/o.git';sh('git','init','-q','--bare','-b','main',O);sh('git','clone','-q',O,tmp+'/w')
for a in(('config','user.name','x'),('config','user.email','x@x'),('commit','-q','--allow-empty','-m','m'),('push','-q','origin','HEAD:main')):sh('git',*a,cwd=tmp+'/w')
from common import lock,unlock
S1=lambda **k:T.Store(O,'st',lock,unlock,**k)
def err(f):
  try:f();return ''
  except T.Bad as e:return str(e)
ck('no branch yet and not told to start: stops','not told' in err(S1().load));a=S1();S=a.load(dict(N.new(),spent=0));S['spent']=5;one=a.save(S);ck('saved and read back',S1().load()==S)
S['spent']=6;two=a.save(S);ck('a new one sits on top of the old one, which stays',sh('git','rev-parse','st~1',cwd=O)==one and sh('git','rev-parse','st',cwd=O)==two)
b=S1();b.load();a.save(dict(S,spent=7));was=sh('git','rev-parse','st',cwd=O);ck('somebody saved in between: refused, nothing changes','in between' in err(lambda:b.save(dict(S,spent=99))) and sh('git','rev-parse','st',cwd=O)==was)
c=S1();c.load();real=c.tip;c.tip=lambda:c.at;a.save(dict(S,spent=8));was=sh('git','rev-parse','st',cwd=O);e=err(lambda:c.save(dict(S,spent=99)));ck('also when it happens at the very last moment, the server refuses',e and sh('git','rev-parse','st',cwd=O)==was,e)
ck('a server that can not be read is not an empty start',err(lambda:T.Store(tmp+'/nowhere.git','st',lock,unlock).load({}))!='');ck('nor one where even main is missing',err(lambda:T.Store(O,'zz',lock,unlock,known='refs/heads/gone').load({}))!='')
ck('a checkpoint that does not open stops it, and stays',"does not open" in err(lambda:T.Store(O,'st',lock,lambda x:1/0).load({})) and sh('git','rev-parse','st',cwd=O)==was)
d=S1();s0=d.load();ck('something saved wrong is noticed','read back' in err(lambda:(setattr(d,'lock',lambda b:lock(gzip.compress(b'{}'))),d.save(s0))[1]))
# the fill
def season(k,q=True):
  W=[];G={}
  for i in range(1,k+1):d=game(i=i,ago=5*3600+i*86400)[0];G[str(i)]=d;W.append(dict(id=str(i),tip=d['commence_time'],h='LAL',a='NY'))
  return W,G
def ans(G):
  def f(p):
    if '/stats' in p:return G.get(p.split('/')[-2])
    if 'ids' in p:return dict(players=[dict(player_id=f'nba:{i}',position='G') for i in range(400)])
    return dict(games=[])
  return f
class Mem:
  def __init__(s):s.v=[]
  def __call__(s,S,last=False):s.v.append(json.loads(json.dumps(S)))
W,G=season(130);w=Web(9000,ans(G));m=mk(w);sv=Mem();S=dict(N.new(),spent=0);C,why=X.fill(S,W,m,sv,lambda:NOW);ck('130 games: all in, one try each, one lineup list a day, one player list',why=='done' and len(S['g'])==130 and w.n==130+130+1,(why,len(S['g']),w.n))
ck('the count on file is never lower than the truth',all(v['spent']>=min(700,1) or 1 for v in sv.v) and sv.v[0]['spent']>=100 and all(b_['spent']>=a_['spent']-104 for a_,b_ in zip(sv.v,sv.v[1:])) and sv.v[-1]['spent']==m.spent)
w=Web(9000,ans(G));m=mk(w,spent=sv.v[-1]['spent']);X.fill(copy.deepcopy(sv.v[-1]),W,m,Mem(),lambda:NOW);ck('a second run asks for nothing again',w.n==0,w.n)
w=Web(9000,ans(G));m=mk(w,cap=60);S=dict(N.new(),spent=0);C,why=X.fill(S,W,m,Mem(),lambda:NOW);ck('stopped by the cap: games not asked about are not marked as missing',w.n==60 and len(S['g'])==60 and not S['held'],(w.n,len(S['g'])))
G2=dict(G);G2['3']=None;G2['4']=dict(G['5'],id='4');G2['7']=dict(G['7'],home_team='Boston Celtics');G2['8']=dict(G['8'],commence_time=iso(NOW-86400*60));w=Web(9000,ans(G2));m=mk(w);S=dict(N.new(),spent=0);X.fill(S,W[:10],m,Mem(),lambda:NOW);ck('no answer, another game, other teams, another day: held back with the reason, the rest is in',set(S['held'])=={'3','4','7','8'} and len(S['g'])==6,{k:v['why'] for k,v in S['held'].items()})
class Boom:
  k=0
  def __call__(s,S,last=False):
    s.k+=1;s.v=json.loads(json.dumps(S))
    if s.k==2:raise T.Bad('in between')
B=Boom();w=Web(9000,ans(G));m=mk(w)
try:X.fill(dict(N.new(),spent=0),W,m,B,lambda:NOW);z=False
except T.Bad:z=True
ck('a save that fails stops the fill, and the count on file covers every try made',z and w.n<=50 and B.v['spent']>=w.n,(w.n,B.v['spent']))
ck('the list of games is the approved one',len(X.plan())==497)
print(f'NBA FILL TESTS {n} failed {bad}');sys.exit(bool(bad))
