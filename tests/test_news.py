"""Refresh requests and stale prices. Fake clock, fake board, fake GitHub: nothing is sent or asked for. python tests/test_news.py [folder with news.py]"""
import os,sys,json,datetime as dt
os.environ.update(PROPLINE_KEY='none',BOARD_PASS='test-only-words-here',GH_TOKEN='x');sys.path.insert(0,sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import news as N
bad=n=0
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else x)
iso=lambda t:dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ');KO=dt.datetime(2026,12,31,18,0,tzinfo=dt.timezone.utc).timestamp();asked=[];sent=[];CL=[0]
def disp(req,timeout=0):
  if 'dispatches' not in req.full_url:raise OSError
  asked.append(CL[0])
N.urllib.request.urlopen=disp;N.alerts.send=lambda k,t,b,*a,**q:sent.append((CL[0],t));N.alerts.ppphones=lambda:set();N.LEFT[0]=4000
def board(built,prices=None,old=False,late=()):
  G=[dict(k='A@B',n='A at B',t=iso(KO)),*late]
  if not old:
    for g in G:g.setdefault('pa',iso(prices or built))
  R=[dict(p=f'Back {g["k"]}',m='Rush yards',l=50.5,g=g['k'],f=.45,om=.9,um=1.0,gdp='u',gdm=1,t='A') for g in G]
  return dict(at=iso(built),asof=iso(prices or built),iv=str(built),sports=dict(nfl=dict(games=G,rows=R,rec=dict(slips=[])),nba=dict(games=[],rows=[],rec=dict(slips=[]))))
def good(B,now):sent.clear();CL[0]=now;N.good(N.fresh(),B,now);return len(sent)
t=KO-30*60
ck('5 minute old board, 5 minute old prices: sent',good(board(t-300),t)==1)
ck('5 minute old board, 75 minute old prices: not sent',good(board(t-300,t-75*60),t)==0)
ck('same on a board without prices by game',good(board(t-300,t-75*60,old=True),t)==0)
ck('30 minute old board: not sent',good(board(t-1800),t)==0)
late=dict(k='C@D',n='C at D',t=iso(KO+600),pa=iso(t-75*60));B=board(t-300,late=[late]);sent.clear();S=N.fresh();CL[0]=t;N.good(S,B,t);ck('one game stale, one fresh: only the fresh one goes',len(sent)==1 and sent[0][1]=='Kickoff picks to review' and S['good']['g']==['A@B'],(sent,S.get('good')))
r=dict(p='Rec',m='1Q receptions',l=.5,g='A@B',f=.5,om=1.0,sm=2,uc=1,t='A')
for name,pr,want in(('fresh prices',t-300,1),('75 minute old prices',t-75*60,0)):
  B=board(t-300,pr);B['sports']['nfl']['rows']=[r];sent.clear();CL[0]=t;N.early(N.fresh(),B,t);ck(f'early lines, {name}: {"sent" if want else "not sent"}',len(sent)==want)
def odds(now,ages):  # Underdog at 40.5 catches style low number against three books at 60.5; ages in minutes for Underdog, then the books
  bk=lambda b,pt,age:dict(key=b,last_update=iso(now-age*60),markets=[dict(key='player_reception_yds',outcomes=[dict(name=s,description='Rec',point=pt,price=-110,payout_multiplier=1.0) for s in('Over','Under')])])
  return [dict(id='x',commence_time=iso(KO),home_team='A',away_team='B',bookmakers=[bk('underdog',40.5,ages[0])]+[bk(b,60.5,a) for b,a in zip(('fanduel','draftkings','betmgm'),ages[1:])])]
g=lambda ages:len(N.gaps(N.fresh(),{},odds(KO-3600,ages),KO-3600))
ck('Underdog looks low, everyone fresh: found',g((1,1,1,1))==1,g((1,1,1,1)))
ck('Underdog price not seen for 45 minutes: not sent',g((45,1,1,1))==0)
ck('one of the three books not seen for 45 minutes: it does not count',g((1,1,1,45))==0)
# the waiting request
def wait(board_at=None,mins=40,fail=0):
  asked.clear();S=N.fresh();t0=KO-5*3600;CL[0]=t0;N.redo(S,t0);news=t0+600;CL[0]=news;N.redo(S,news);w=S['want'];moved=False
  for m in range(20,20+mins*2):
    now=t0+m*30;CL[0]=now;B=board(board_at(t0) if board_at and now>=board_at(t0) else t0-60);N.later(S,B,now);moved|=S['want'] not in(0,w)
  return [round((a-t0)/60,1) for a in asked],moved
a,m=wait();ck('news too soon after a board: asked once when allowed, time of the news never moves',a[:2]==[0,25.0] and not m,(a,m))
a,m=wait(lambda t0:t0+15*60);ck('a board made after the news came by itself: nothing more is asked for',a==[0],(a,m))
S=N.fresh();t0=KO-49*60;CL[0]=t0;asked.clear();N.redo(S,t0);CL[0]=KO-40*60;N.checks(S,board(t0+60),CL[0]);ck('a scratch 49 minutes out does not cost the 40 minute board',len(asked)==2,asked)
S=N.fresh();asked.clear()
for m in range(42*2,24*2,-1):CL[0]=KO-m*30;N.checks(S,board(KO-80*60),CL[0])
ck('no board comes: 3 requests at most',1<=len(asked)<=3,len(asked))
print('NEWS TESTS',n,'failed',bad);sys.exit(bool(bad))
