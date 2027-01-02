"""Live look collector against a pretend PropLine and a pretend clock. No requests. python tests/test_earlylook.py"""
import sys,os,json,gzip,copy,collections
from email.utils import formatdate
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))));import earlylook as E
n=bad=0
def ck(w,ok,x=''):
  global n,bad;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',w,'' if ok else str(x)[:600])
iso=lambda t:E.datetime.fromtimestamp(t,E.timezone.utc).isoformat().replace('+00:00','Z');DAY=1800000000-1800000000%86400  # midnight UTC
class World:
  def __init__(s,t,tips,left=4000,slow=1.,late=0,**k):s.t=t;s.tips=tips;s.left=left;s.slow=slow;s.n=0;s.k=k;s.saved=[];s.claims=[];s.order=[];s.book=k.get('book',[])
  def now(s):return s.t
  def sleep(s,x):s.t+=x
  def answer(s,at):
    D=[]
    for i,tip in s.k.get('server_tips',s.tips).items():
      if i in s.k.get('gone',()):continue
      B=[]
      for j,b in enumerate(s.k.get('books',['fanduel','draftkings','betmgm','bovada','underdog'])):
        o=lambda nm:dict(name=nm,description='Al Bee',price=-110,point=10.5+s.k.get('move',{}).get((b,at>tip-3600),0),last_seen_at=iso(at-30),last_change_at=iso(at-9000),payout_multiplier=1.0 if b=='underdog' else None);B.append(dict(key=b,markets=[dict(key='player_points',last_update=iso(at-30),suspended_at=None,line_type='main',outcomes=[o('Over'),o('Under')])]))
      D.append(dict(id=i,commence_time=iso(tip),home_team='H',away_team='A',bookmakers=B))
    f=s.k.get('edit');f and f(D,at);return D
  def fetch(s):
    s.n+=1;s.order.append('ask');t=s.t;s.t+=s.slow;s.left-=1;m=s.k.get('fail',{}).get(s.n)
    if m=='boom':raise OSError
    if m=='500':return dict(status=500,headers={},body=b'')
    b=gzip.compress(json.dumps(s.answer(t)).encode());h={'Date':formatdate(t+s.k.get('clock',0),usegmt=True),'Content-Encoding':'gzip','Content-Length':str(len(b)),'X-Daily-Remaining':str(s.left)}
    if m=='cut':b=b[:-20]
    if m=='nolen':h.pop('Content-Length');b=b[:-20]
    if m=='nodate':h.pop('Date')
    if m=='object':b=gzip.compress(b'{}');h['Content-Length']=str(len(b))
    return dict(status=200,headers=h,body=b)
  def claim(s,c):s.order.append('write');s.claims.append(c);return not s.k.get('noclaim')
  def go(s,h,reading='own'):
    r=(lambda t:(s.left,t)) if reading=='own' else reading;return E.follow(dict(s.tips),h,s.now,s.sleep,s.fetch,s.book,s.claim,s.saved.append,r,say=lambda *a:None)
tip=DAY+86400+3600*1.5;S0=tip-E.H12-3600  # 7:30 PM Central
# --- the clock
w=World(S0,{'g1':tip,'g2':tip,'g3':tip+1800});c=w.go(14);ck('two tip times: 4 looks for 3 games, all saved',c['requests']==4 and c['looks saved']==4 and c['games seen']==6,c)
ck('each look starts and ends inside its window, every game',all(t['tip']+E.WIN[r['kind']][0]<=r['start']<r['end']<=t['tip']+E.WIN[r['kind']][1] for r in w.saved for t in r['games'].values()));ck('written down before every request',w.order==['write','ask']*4,w.order)
w=World(tip-E.H12+400,{'g1':tip});c=w.go(13);ck('started too late for the cutoff: no late look, the closing one still comes',c['requests']==1 and w.saved[0]['kind']=='closing',c)
w=World(tip-E.H12-100,{'g1':tip},slow=500);c=w.go(1);ck('the answer took too long: not kept, even though it started in time',c['looks saved']==0 and c['failed: the answer came outside the window']==1,c)
w=World(S0,{'g1':tip},clock=30);c=w.go(2);ck('our clock is off against the server: nothing is kept',c['looks saved']==0,c)
# --- answers that are not whole
for m in('500','cut','nolen','boom','nodate','object'):
  w=World(S0,{'g1':tip},fail={1:m});c=w.go(2);ck(f'first answer bad ({m}): one more try, both counted',c['requests']==2 and c['looks saved']==1 and len(w.claims)==2,c)
w=World(S0,{'g1':tip},fail={1:'500',2:'500'});c=w.go(2);ck('two bad answers: given up, not three',c['requests']==2 and c['looks saved']==0,c)
w=World(S0,{'g1':tip,'g2':tip},gone=('g2',));w.go(2);ck('a game missing from the answer is lost with its reason, not empty',w.saved[0]['lost']=={'g2':'game not in the answer'} and list(w.saved[0]['games'])==['g1'])
w=World(S0,{'g1':tip},server_tips={'g1':tip+3600});c=w.go(2);ck('tip moved: the game is left out, the new time is kept',w.saved[0]['lost']=={'g1':'tip time changed'} and not w.saved[0]['games'] and w.saved[0]['newtip'])
# --- caps
w=World(S0,{f'g{i}':tip+i*60 for i in range(40)});c=w.go(2);ck('trial: stops at 20',E.TRIALCAP==20 and w.n==20 and sum(v for k,v in c.items() if 'trial cap' in k)==20,(w.n,c));w=World(S0,{f'g{i}':tip+i*60 for i in range(40)},fail={i:'500' for i in range(1,99)});w.go(2);ck('trial: tries again count toward the 20',w.n==20,w.n);w=World(S0,{'g1':tip},book=[dict(t=S0-90000)]*20);w.go(2);ck('trial: day one counts on day two',w.n==0,w.n)
KEEP=E.TRIALCAP;E.TRIALCAP=10**9  # the other caps on their own
w=World(S0,{'g1':tip},book=[dict(t=S0)]*E.DAYCAP);c=w.go(1.2);ck('24 already that day: no request',w.n==0,c);w=World(S0,{'g1':tip},book=[dict(t=S0-90000)]*E.DAYCAP);w.go(1.2);ck('24 the day before do not count today',w.n==1)
w=World(S0,{f'g{i}':tip+i*60 for i in range(40)});c=w.go(2);ck('40 tip times in a day: stops at 24',w.n==24 and sum(v for k,v in c.items() if 'day cap' in k)==16,(w.n,c))
w=World(S0,{f'g{i}':tip+i*60 for i in range(40)},fail={i:'500' for i in range(1,99)});w.go(2);ck('tries again count toward the 24',w.n<=24,w.n)
w=World(S0,{'g1':tip},book=[dict(t=S0-9e5)]*(E.STUDYCAP-E.ALREADY));w.go(2);ck('1,000 for the study, the feasibility one included: no request',w.n==0);w=World(S0,{'g1':tip},book=[dict(t=S0-9e5)]*(E.STUDYCAP-E.ALREADY-1));w.go(13);ck('one left: exactly one',w.n==1,w.n)
E.TRIALCAP=KEEP
w=World(S0,{'g1':tip},left=E.RESERVE+E.SLACK);w.go(2);ck('1,500 would be touched: no request',w.n==0);w=World(S0,{'g1':tip},left=E.RESERVE+E.SLACK+1);w.go(2);ck('one above: allowed',w.n==1)
w=World(S0,{'g1':tip,'g2':tip+1800},left=E.RESERVE+E.SLACK+5);o=w.fetch
def eat():r=o();w.left-=5000;r['headers']['X-Daily-Remaining']=str(1400);return r
w.fetch=eat;w.go(2);ck("the last answer says the reserve is reached: the app's older reading does not overrule it",w.n==1,w.n)
w=World(S0,{'g1':tip});w.go(2,lambda t:None);ck('requests left not known: no request',w.n==0);w=World(S0,{'g1':tip});w.go(2,lambda t:(4000,t-90000));ck("yesterday's reading is not a reading",w.n==0)
t2=DAY+86400+1800+320;w=World(t2-3600,{'g1':t2});w.go(2,lambda t:None);ck('first hour after the reset, not known: no request',w.n==0,w.n)
w=World(t2-3600,{'g1':t2});w.go(2,lambda t:(5000,DAY+86400-60));ck('first hour, only a reading from before the reset: no request',w.n==0,w.n)
w=World(t2-3600,{'g1':t2});w.go(2,lambda t:(1600,t-30));ck('first hour, under the reserve: no request',w.n==0,w.n);w=World(t2-3600,{'g1':t2});w.go(2,lambda t:(4900,t-30));ck('first hour with a fresh reading: allowed',w.n==1,w.n)
B_=lambda book,age,left=4000:E.balance(book,S0,(left,S0-age));at_=lambda x:dict(t=S0-x)
ck('every try since the reading comes off, failed or not',B_([at_(500),at_(300),at_(200),at_(5000)],600)==B_([],600)-3);ck('what the app may use comes off too, more with an older reading',B_([],0)==4000-E.SLACK and abs(B_([],7200)-(4000-E.SLACK-E.drift(S0-7200,S0)))<1e-6)
for nm,x in(('nothing',None),('a word',('4000',S0)),('not a number',(float('nan'),S0)),('from the future',(4000,S0+600)),('no time',(4000,None))):ck('a reading that is '+nm+' is not one',E.balance([],S0,x) is None and E.allowed([],S0,x)==(False,'requests left not known'))
from zoneinfo import ZoneInfo as Z_;from datetime import datetime
import random
c_=lambda h,m=0,d=3,s=0.:datetime(2027,1,d,h,m,tzinfo=Z_('America/Chicago')).timestamp()+s
near=lambda x,y:abs(x-y)<1e-6
ck('1 to 8 AM Central counts 60 an hour, every other hour 400',near(E.drift(c_(8),c_(23)),15*400) and near(E.drift(c_(1),c_(8)),7*60) and near(E.drift(c_(0),c_(2)),460) and E.NIGHT==60 and E.PERHOUR==400)
ck('across 8 AM with part minutes: to the second (ChatGPT, Jan 1, 2027)',near(E.drift(c_(7,59,3,37.25),c_(8,0,3,41.5)),(22.75*60+41.5*400)/3600),E.drift(c_(7,59,3,37.25),c_(8,0,3,41.5)))
ck('across 1 AM with part minutes: to the second',near(E.drift(c_(0,59,3,12.4),c_(1,0,3,50.9)),(47.6*400+50.9*60)/3600))
ck('exactly on 1 AM and 8 AM, and no time at all',near(E.drift(c_(8),c_(8,0,3,1)),400/3600) and near(E.drift(c_(0,59,3,59),c_(1)),400/3600) and E.drift(c_(1),c_(1))==0 and E.drift(c_(8),c_(7))==0)
def slow(a,b):  # the same sum, a tenth of a second at a time, each step by the clock on the wall
  n=round((b-a)*10);return sum((60 if 1<=datetime.fromtimestamp(a+(k+.5)/10,Z_('America/Chicago')).hour<8 else 400) for k in range(n))/36000
R_=random.Random(7);P_=[(c_(h,0,d)-R_.uniform(0,90),c_(h,0,d)+R_.uniform(0,90)) for d in(3,4) for h in(1,8) for _ in range(6)]
ck('24 random spans over both edges against a slow sum by the clock: never lower',all(abs(E.drift(a,b)-slow(a,b))<.03 for a,b in P_),max(abs(E.drift(a,b)-slow(a,b)) for a,b in P_))
ck('split anywhere, the parts make the whole',all(near(E.drift(a,b),E.drift(a,m)+E.drift(m,b)) for a,b in((c_(21,57,2),c_(9,3,4)),) for m in [R_.uniform(a,b) for _ in range(200)]))
ck('only January 3 and 4: any other night counts in full',near(E.drift(c_(1,0,2),c_(8,0,2)),2800) and near(E.drift(c_(1,0,5),c_(8,0,5)),2800) and near(E.drift(c_(1,0,11),c_(8,0,11)),2800))
ck('a reading from 10 PM with 4,200 left is good for a 4 AM look, one with 3,000 left is not',E.allowed([],c_(3,59),(4200,c_(21,57,2)))[0] and not E.allowed([],c_(3,59),(3000,c_(21,57,2)))[0])
ck('nothing else moved: slack 700, reserve 1,500, 20 in all. What is left not known means no',(E.SLACK,E.RESERVE,E.TRIALCAP,E.DAYCAP)==(700,1500,20,24) and E.allowed([],c_(4),None)==(False,'requests left not known') and not E.allowed([dict(t=c_(3)) for _ in range(20)],c_(4),(4900,c_(3,58)))[0])
w=World(S0,{'g1':tip},fail={1:'500'},left=9999);x=S0-60;w.go(2,lambda t:(E.RESERVE+E.SLACK+1+E.drift(x,tip+E.AIM['cutoff'])+.001,x));ck('one request left above the reserve and it fails: no second try',w.n==1,w.n)
for nm,sec,kind in(('cutoff',500,0),('closing',200,1)):
  w=World(S0 if not kind else tip-900,{'g1':tip});o_=w.claim
  def slowclaim(c,w=w,o_=o_,sec=sec):w.t+=sec;return o_(c)
  w.claim=slowclaim;c=w.go(1.3);ck(f'writing it down took too long ({nm}): checked again right before sending, nothing sent, still counted as a try',w.n==0 and len(w.claims)==1 and len(w.book)==1 and not w.saved and c['requests']==0,(w.n,c))
  w=World(S0 if not kind else tip-900,{'g1':tip});o_=w.claim
  def slowclaim(c,w=w,o_=o_):w.t+=20;return o_(c)
  w.claim=slowclaim;w.go(1.3);ck(f'writing it down took 20 seconds ({nm}): still in the window, sent',w.n==1 and len(w.saved)==1,w.n)
w=World(S0,{'g1':tip},noclaim=True);w.go(2);ck('it could not be written down: no request',w.n==0)
# --- one quote
end=1e9;M=lambda **k:dict(dict(last_update=iso(end-20),suspended_at=None),**k);O=lambda **k:dict(dict(last_seen_at=iso(end-20)),**k)
for nm,m,o,wt in(('seen now',M(),O(),''),('unchanged for a day but seen now',M(),O(last_change_at=iso(end-86400)),''),('no last seen',M(),O(last_seen_at=None),'no last seen time'),('no market update',M(last_update=None),O(),'no market update time'),('market update not there at all',{'suspended_at':None},O(),'no market update time'),('market update not a time',M(last_update='soon'),O(),'no market update time'),('no zone',M(last_update='2027-01-01T00:00:00'),O(),'no market update time'),('seen in the future',M(),O(last_seen_at=iso(end+60)),'a time in the future'),('market update in the future',M(last_update=iso(end+60)),O(),'a time in the future'),('suspended',M(suspended_at=iso(end-5)),O(),'suspended'),('missed the latest delivery',M(),O(last_seen_at=iso(end-90)),"missed its market's latest delivery"),('both old',M(last_update=iso(end-400)),O(last_seen_at=iso(end-400)),'last seen over 5 minutes ago'),('a number for a time',M(),O(last_seen_at=5),'no last seen time')):ck('quote, '+nm,E.why_not(m,o,end)==wt,E.why_not(m,o,end))
def edit1(k,v,at_=None):
  def f(D,at):
    for b in D[0]['bookmakers'][:1]:
      for x in b['markets'][0]['outcomes'][:1]:x[k]=v
  return f
for k,v,wt in(('price',None,'price'),('price',50,'price'),('price','-110','price'),('point',10.25,'one side'),('point',None,'one side')):
  w=World(S0,{'g1':tip},edit=edit1(k,v));w.go(2);q=[x for x in w.saved[0]['games']['g1']['q'] if x[0]=='fanduel'];ck(f'{k} {v!r}: not proven, kept with a reason',q and all(x[6] for x in q),q)
w=World(S0,{'g1':tip},edit=lambda D,at:[o.update(point=10) for b in D[0]['bookmakers'] for o in b['markets'][0]['outcomes']]);w.go(2);ck('whole numbers are not half numbers',all(x[6]=='not a half number' for x in w.saved[0]['games']['g1']['q']))
w=World(S0,{'g1':tip});w.go(2);Q=w.saved[0]['games']['g1']['q'];ck('Underdog keeps its multiplier, books have none',len(Q)==5 and all((x[8]==[1.0,1.0]) if x[0]=='underdog' else x[8] is None for x in Q),Q)
# --- coverage and the panel
def e2(D,at):
  if at>tip-3600:B=D[0]['bookmakers'];B[0]['markets'][0]['suspended_at']=iso(at);B[1]['markets'][0]['last_update']=None;B.append(dict(copy.deepcopy(B[2]),key='pinnacle'));del B[3]
w=World(S0,{'g1':tip},edit=e2);w.go(14);W,C=E.report(w.saved,say=lambda *a:None);ck('panel: 4 books at the cutoff, 1 left, each loss with its reason, the late book never in it',C['panel quotes']==4 and C['panel still proven']==1 and C['panel lost: suspended']==1 and C['panel lost: no market update time']==1 and C['panel lost: not there any more']==1 and C['joined later, never used']==1,C)
a,b=[World(S0,{'g1':tip},move={(k,True):d for k in('fanduel','draftkings','betmgm','bovada')}) for d in(1,-1)];x,y=[],[];a.go(14);b.go(14);E.report(a.saved,say=lambda *z:x.append(str(z)));E.report(b.saved,say=lambda *z:y.append(str(z)));ck('lines all up or all down: the report reads exactly the same',x==y and x and a.saved!=b.saved)
w=World(S0,{'g1':tip,'g2':tip+1800,'g3':tip+3600});w.go(12.2);three=w.saved[:];ck('setup: 3 cutoffs and no closing yet',[r['kind'] for r in three]==['cutoff']*3,[r['kind'] for r in three])
one=World(tip-900,{'g1':tip});one.go(1);W,C=E.report(three+one.saved,{'g1':tip,'g2':tip+1800,'g3':tip+3600},tip+9000,say=lambda *a:None);ck('2 of 3 closing looks missed: a third covered, not all of it',C['panel quotes']==12 and C['panel still proven']==4 and C['panel lost: no look was saved']==8 and C['closing games due']==3 and C['closing games seen']==1,C)
W,C=E.report(three,{'g1':tip,'g2':tip+1800,'g3':tip+3600},tip+9000,say=lambda *a:None);ck('every closing look missed: 0%, said out loud',C['panel quotes']==12 and C['panel still proven']==0 and C['closing games seen']==0,C)
W,C=E.report(three+one.saved,{'g1':tip,'g2':tip+1800,'g3':tip+3600},tip+60,say=lambda *a:None);ck('a closing look that is not due yet is not a miss',C['closing games due']==1 and C['games not due yet']==2 and C['panel quotes']==4,C)
W,C=E.report(three[:1]+one.saved,{'g1':tip,'g2':tip+1800,'g3':tip+3600},tip+9000,say=lambda *a:None);ck('2 of 3 cutoff looks missed: a third there too',abs(C['cutoff proven, missed games as zero']-1/3)<1e-9 and C['cutoff games due']==3,C)
w=World(tip-900,{'g1':tip},server_tips={'g1':tip+3600});w.go(1);W,C=E.report([three[0]]+w.saved,say=lambda *a:None);ck('tip moved before the closing look: counted against it, with the reason',C['panel quotes']==4 and C['panel lost: tip time changed']==4 and C['panel still proven']==0,C)
x=E.plan({'a':tip},S0,S0+9e5);ck('a saved look is never planned again, a look tried twice neither, tried once still may',len(x)==2 and E.plan({'a':tip},S0,S0+9e5,E.finished({('cutoff',tip)},[]))==x[1:] and E.plan({'a':tip},S0,S0+9e5,E.finished(set(),[dict(kind='cutoff',tip=tip)]*2))==x[1:] and E.plan({'a':tip},S0,S0+9e5,E.finished(set(),[dict(kind='cutoff',tip=tip)]))==x)
v=World(S0,{'g1':tip},fail={1:'500',2:'500'},book=[dict(t=tip-E.H12-200,kind='cutoff',tip=tip,games=['g1'])]);v.go(2);ck('one try before a restart: one more, not two',v.n==1,v.n)
T={'a':tip,'b':tip+86400*2};x=E.nap(T,S0,S0,5.3*3600);ck('waits for the next look, 15 minutes early',abs(x[0]-(tip+E.AIM['cutoff']-900-S0))<1 and x[1]==4,x);x=E.nap({'b':tip+86400*2},S0,S0+100,5.3*3600);ck('nothing soon: waits out its own time, never a busy loop',abs(x[0]-(5.3*3600-100))<1,x);ck('nothing left: does not start again',E.nap({'a':tip},S0,tip,5.3*3600)==(0,0))
ck('only the games of the trial dates',list(E.dates({'a':1798938000,'b':1799024400},['2027-01-02']))==['a'],[E.datetime.fromtimestamp(x,E.timezone.utc) for x in(1798938000,1799024400)])
# --- trial and study
L=[dict(w.saved[0],trial=True)];
def raises(f):
  try:f();return False
  except E.Bad:return True
ck('a trial look can not get into the study, nor one with no mark',raises(lambda:E.study(L)) and raises(lambda:E.study([w.saved[0]])) and len(E.study([dict(w.saved[0],trial=False)]))==1)
yml=open(os.path.dirname(E.__file__)+'/.github/workflows/rulecheck.yml').read() if os.path.exists(os.path.dirname(E.__file__)+'/.github') else open(os.path.dirname(E.__file__)+'/job.yml').read();L_=[l for l in yml.split('\n') if 'test_earlylook' in l];ck('a failed test stops the job: no pipe, nothing that lets it go on',len(L_)==2 and not any(x in l.split('#')[0] for l in L_ for x in('|',';','&')) and 'continue-on-error' not in yml and yml.rindex('test_earlylook')<yml.index('python -u'),L_)
src=open(E.__file__).read();ck('no way to start the real study in this file',"if sys.argv[1]!='trial':sys.exit" in src and "'study/'" not in src);ck('the old 28 days and the frozen logs are never read',not any(x in src for x in('clockpast','movelog','nbapast','shadowlog','records/')))
print(f'EARLY LOOK TESTS {n} failed {bad}');sys.exit(bool(bad))
