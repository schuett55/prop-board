"""A whole football afternoon minute by minute, old news.py against new. Fake clock, fake board, fake GitHub. Nothing is sent and nothing is asked for."""
import os,sys,json,types,datetime as dt,importlib.util,urllib.request
os.environ.update(PROPLINE_KEY='none',BOARD_PASS='test-only-words-here',GH_TOKEN='x')
def load(d):
  for m in('news','common','live','alerts'):sys.modules.pop(m,None)
  sys.path.insert(0,d);import news;sys.path.pop(0);return news
iso=lambda t:dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
KO=dt.datetime(2026,12,31,18,0,tzinfo=dt.timezone.utc).timestamp()+0  # noon Central
def sim(d,scratch=(),build=75,fail=(),ko=KO,boards_dead=False,line=None):
  N=load(d);sent=[];log=[];N.LEFT[0]=4000;S=N.fresh();clock=[ko-100*60];done=[]  # done: builds on their way
  def disp(req,timeout=0):
    if 'dispatches' not in req.full_url:raise OSError
    m=round((ko-clock[0])/60,1)
    if any(abs(m-f)<1.5 for f in fail):raise OSError('refused')
    log.append(m)
    if not boards_dead:done.append(clock[0]+build)
  N.urllib.request.urlopen=disp;N.alerts.send=lambda k,t,b,*a,**q:sent.append((round((ko-clock[0])/60,1),t));N.alerts.ppphones=lambda:set()
  def bd(at):
    r=dict(p='A Back',m='Rush yards',l=50.5,g='A@B',f=.45,om=.9,um=1.0,gdp='u',gdm=1,t='A',lo=None)
    return dict(at=iso(at),asof=iso(at),iv=str(at),sports=dict(nfl=dict(games=[dict(k='A@B',n='A at B',t=iso(ko))],rows=[r],rec=dict(slips=[dict(z=3,res='',d='2026-12-31',legs=[['A Back','u',50.5,'Rush yards','','']])])),nba=dict(games=[],rows=[],rec=dict(slips=[]))))
  at=ko-101*60;B=bd(at);bt=0;ages=[]
  while clock[0]<ko:
    now=clock[0]
    while done and done[0]<=now:at=done.pop(0);NB=bd(at)
    cur=locals().get('NB') or B
    if now-bt>(60 if N.checks(S,B,now) else 300):
      B=cur;bt=now;N.learn(S,B,now);a0=len(sent);N.early(S,B,now);N.good(S,B,now)
      if len(sent)>a0:ages.append(round((now-dt.datetime.fromisoformat(B['at'].replace('Z','+00:00')).timestamp())/60))
      N.hourly(S,B,now)
    if hasattr(N,'later'):N.later(S,B,now)
    for m in scratch:
      if abs((ko-now)/60-m)<.26 and not S.get('x%s'%m):
        S['x%s'%m]=1;N.tell(S,[dict(n='C Out',t='A',g='A at B',t0=ko,k=['the Best 3'],c='out',y='Knee',key='cout',sp='nfl')],now,dict(B,sports=dict(B['sports'],nfl=dict(B['sports']['nfl'],rec=dict(slips=[dict(z=3,res='',legs=[['C Out','o',1,'x','','']])])))))
    clock[0]+=30
  return log,sent,ages
if __name__=='__main__':
  T=[('Quiet afternoon',{}),('Scratch 50 min before kickoff',dict(scratch=[50])),('Scratch 47 min before',dict(scratch=[47])),('Scratches at 82 and 60 min',dict(scratch=[82,60])),('GitHub refuses the 40 min request once',dict(fail=[41.5])),('Board never builds',dict(boards_dead=True)),('Two scratches, 95 and 85 min',dict(scratch=[95,85]))]
  for n,k in T:
    print(n)
    for t,d in(('  before','/home/claude/prop-board'),('  after ',open('/tmp/fixdir').read().strip())):
      l,s,a=sim(d,**k);g=[x for x in s if 'good price' in x[1]];print(t,'boards asked for at',l,'min out | good price alert',f'{g[0][0]} min out, prices {a[-1]} min old' if g else 'not sent')
