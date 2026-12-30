import entry,ledger,random,os,json,collections
from datetime import datetime,timezone,timedelta
TM=entry.NICK['NBA'].split();PAIR=[f'{a} at {b} 2026-12-30' for a in TM for b in TM if a!=b];GM={}
def gof(p):
  if p not in GM:GM[p]=PAIR[len(GM)%len(PAIR)]
  return GM[p]
def r(e,p,k,x,m='',c='',a='',g=None,sx='',sm='',s='NBA',d='1'):p=''.join('qwrtypsdfg'[int(a)] if a.isdigit() else a for a in p);return dict(sport=s,date=d,entry=e,player=p,game=g or gof(p),stat='points',side='over',line='1',kind=k,page_x=str(x),feed_mult=str(m),std_page_x=str(sx),std_mult=str(sm),chance=str(c),actual_x=str(a))
D=entry.work([r('Dec 27','G','standard',1.74,1,a=5.39),r('Dec 27','J','standard',1.80,1,a=5.39),r('Dec 27','C','standard',1.55,.83,a=5.39)])[0];assert set(D['right'])=={'FEED','SPLIT','LIFT','SUBSET'}
assert entry.work([r('A',p,'standard',1.8,1,.5,6.5,'same') for p in'abc'])[0]['chance'] is None and abs(entry.work([r('A',p,'standard',1.8,1,.5,6.5) for p in'abc'])[0]['back']-.8125)<1e-9
PLAN=[(5,2),(5,5),(4,2),(3,1),(3,3),(3,2),(4,4),(5,3)]
std=lambda d,sz=(3,4,5),t='':[r(f'std{n}{d}{t}',f's{d}{n}{j}','standard',1.8,1,a=entry.BASE[n],d=d) for n in sz for j in range(n)]
def pay(L,truth):
  n=len(L);b=entry.BASE[n];v=1 if truth=='PAGE' else entry.BASE[sum(q['k']=='standard' for q in L)] if truth=='SUBSET' else b
  for q in L:s=q['k']=='standard';v*=q['x'] if truth=='PAGE' else q['sm'] if s else q['x'] if truth=='SUBSET' else q['x']/1.87 if truth=='FEED' else q['x']/b**(1/n) if truth=='SPLIT' else q['x']*q['sm']/q['sx'] if truth=='LIFT' else q['x']/1.87*1.05
  return round(v,2)
def one(e,L,truth,d,show=True):return [r(e,f'{e}{j}',q['k'],round(q['x'],2),q['sm'] if q['k']=='standard' else '',a=pay(L,truth) if show else '',sx=round(q['sx'],2) if q['sx'] else '',sm=q['sm'] if q['k']=='alternate' else '',d=d) for j,q in enumerate(L)]
def legs(n,al,rnd):
  L=[]
  for j in range(n):
    sm=rnd.choice([1,1,1,.92,1.07]);sx=sm*1.87*rnd.uniform(.93,.985);L.append(dict(k='alternate',x=rnd.uniform(1.18,1.62) if rnd.random()<.8 else rnd.uniform(1.9,2.6),sx=sx,sm=sm) if j<al else dict(k='standard',x=sx,sx='',sm=sm))
  return L
fix=lambda n,al,x=1.40:[dict(k='alternate',x=x,sx=1.80,sm=1) for _ in range(al)]+[dict(k='standard',x=1.80,sx='',sm=1) for _ in range(n-al)]
class Clock:
  def __init__(s):s.t=datetime(2026,12,30,20,tzinfo=timezone.utc)
  def __call__(s):s.t+=timedelta(minutes=2);return s.t
class Pub:  # stands in for GitHub
  def __init__(s):s.L=[]
  def read(s):return list(s.L)
  def add(s,x):s.L.append(x)
def new():
  f='/tmp/ledgertest.jsonl'
  if os.path.exists(f):os.remove(f)
  c=Clock();return ledger.Log(f,c,Pub()),c
def no(f,why):
  try:f()
  except ledger.Stop as e:assert why in str(e),(why,str(e));return
  raise AssertionError('should have been refused: '+why)
def sim(t,rnd):
  L,c=new();E=[legs(n,a,rnd) for n,a in PLAN];v=L.sitting('NBA',std('1')+sum((one(f'E{i}',E[i],t,'1') for i in range(4)),[]))
  if v.startswith('NO'):return v
  v=L.sitting('NBA',std('2',(3,))+one('E4',E[4],t,'2'))
  if not v.startswith('CHOSEN'):return v
  for i in(5,6,7):
    L.predict('NBA',one(f'E{i}',E[i],t,'2',False));v=L.checkout('NBA',f'E{i}',pay([dict(q,x=q['x']) for q in E[i]],t),c.t.isoformat())
    if v.startswith('REJ'):return v
  return v
rnd=random.Random(7)
for t in entry.F+('NONE',):
  C=collections.Counter(' '.join(sim(t,rnd).replace(',','').split()[:2]) for _ in range(200));print(t,dict(C));assert C['ACCEPTED '+t]==200 if t!='NONE' else sum(v for k,v in C.items() if k.startswith('ACC'))<=5,C
S1=lambda t='FEED',st=(3,4,5):std('1',st)+sum((one(f'E{i}',fix(*PLAN[i]),t,'1') for i in range(4)),[])
# THE THIRD BUG: standard checks of 4 and 5 that come late cannot reach back
L,c=new();v=L.sitting('NBA',S1(st=(3,)));v=L.sitting('NBA',std('2',(3,))+one('E4',fix(3,3),'FEED','2'));assert v=='CHOOSING, needs right standard checks of 3, 4 and 5',v
no(lambda:L.predict('NBA',one('E5',fix(3,2),'FEED','2',False)),'no formula chosen');v=L.sitting('NBA',std('2',(4,5)));assert v=='CHOSEN FEED, 3 blind to go',v
ev=[json.loads(x)['event'] for x in L.lines()];assert ev[-1]['kind']=='chosen' and ev[-1]['formula']=='FEED' and ev[-1]['entries']==['1 E0','1 E1','1 E2','1 E3','2 E4'] and ev[-1]['time']>=ev[-2]['time'];print('saved choice:',{k:ev[-1][k] for k in('formula','entries','time')})
# alternates with a checkout are refused after the choice, so are checkouts without a prediction, old screens, sizes twice, other formulas' numbers
no(lambda:L.sitting('NBA',std('2',(3,),'b')+one('E5',fix(3,2),'FEED','2')),'only come in as predictions');no(lambda:L.predict('NBA',one('E5',fix(3,2),'FEED','2')),'before its checkout');no(lambda:L.checkout('NBA','E5',4.6,c.t.isoformat()),'no prediction above')
no(lambda:L.predict('NBA',one('E5',fix(3,2),'FEED','3',False)),'standard check of that day');p=L.predict('NBA',one('E5',fix(3,2),'FEED','2',False));no(lambda:L.predict('NBA',one('E6',fix(3,1),'FEED','2',False)),'size is taken')
assert len(L.pub.L)==4 and all('E5' not in x for x in L.pub.L)
no(lambda:L.checkout('NBA','E5',p,(c.t-timedelta(minutes=10)).isoformat()),'older than the prediction');no(lambda:L.add(kind='prediction',sport='NBA',rows=one('E6',fix(4,4),'FEED','2',False),pred_x=9.99),'not the chosen')
good=L.lines()
# tampering
def t_(X,why):no(lambda:L.walk(X),why)
t_(good[:1]+good[2:],'moved, changed or removed');t_([good[1],good[0]]+good[2:],'moved, changed or removed');t_(good[:1]+[good[1].replace('1.4','1.5',1)]+good[2:],'moved, changed or removed')
v=L.checkout('NBA','E5',p,c.t.isoformat());assert v=='CHOSEN FEED, 2 blind to go';no(lambda:L.checkout('NBA','E5',p,c.t.isoformat()),'no prediction above')
q=L.predict('NBA',one('E6',fix(4,4),'FEED','2',False));v=L.checkout('NBA','E6',round(q*1.06,2),c.t.isoformat());assert v=='REJECTED FEED';no(lambda:L.predict('NBA',one('E7',fix(5,3),'FEED','2',False)),'is finished')
# a wrong standard check: the sitting does not count. First two bugs stay fixed
L,c=new();b=S1();[x.update(actual_x='11.0') for x in b if x['entry']=='std41'];v=L.sitting('NBA',b);assert '5 more entries' in v,v
L,c=new();L.sitting('NBA',std('1')+one('a',fix(3,1),'FEED','1')+one('b',fix(3,1),'FEED','1')+one('c',fix(4,1),'FEED','1'));v=L.sitting('NBA',std('2')+one('d',fix(3,1),'FEED','2')+one('e',fix(3,3),'FEED','2'));assert 'tie' in v and v.startswith('CHOOSING');v=L.sitting('NBA',std('2',(3,),'b')+one('f',fix(5,5),'FEED','2'));assert v.startswith('CHOSEN FEED')
L,c=new();L.sitting('NBA',std('1')+one('a',fix(4,2),'LIFT','1')+one('b',fix(3,1),'LIFT','1')+one('z',fix(2,1),'LIFT','1'));v=L.sitting('NBA',std('2')+one('c',fix(4,4),'LIFT','2')+one('d',fix(3,2),'LIFT','2')+one('e',fix(4,1),'LIFT','2'));assert 'sizes 3, 4 and 5' in v,v
# sports apart
L,c=new();L.sitting('NBA',S1());no(lambda:L.predict('NFL',one('x',fix(3,1),'FEED','1',False)),'no formula chosen');no(lambda:L.sitting('NFL',S1()),'one sport')
# THE SAME SLIP TWICE, new ID, other order, other spelling, other day, in a sitting, across stages, after a void
L,c=new();L.sitting('NBA',S1());ren=lambda R,e,d='2',show=True:[dict(x,entry=e,date=d,player=' '+x['player'].upper()+' Jr.',side='Higher',line='1.0',actual_x=x['actual_x'] if show else '') for x in R][::-1]
no(lambda:L.sitting('NBA',std('2')+ren(one('E3',fix(3,1),'FEED','1'),'new')),'same slip');no(lambda:L.sitting('NBA',std('2')+one('n1',fix(3,2),'FEED','2')+ren(one('n1',fix(3,2),'FEED','2'),'n2')),'same slip')
v=L.sitting('NBA',std('2',(3,))+one('E4',fix(3,3),'FEED','2'));assert v.startswith('CHOSEN FEED');no(lambda:L.predict('NBA',ren(one('E1',fix(5,5),'FEED','1'),'b1',show=False)),'same slip')
L.predict('NBA',one('b2',fix(3,2),'FEED','2',False));L.void('NBA','b2','line moved');no(lambda:L.predict('NBA',ren(one('b2',fix(3,2),'FEED','2',False),'b3',show=False)),'same slip')
# LEGITIMATE slips that only look alike go in: other line, other direction, other stat, the same two teams on another date
def swap(e,f):
  R=[dict(x,entry=e,date='2') for x in one('E3',fix(3,1),'FEED','1')];f(R[0]);return R
for i,f in enumerate((lambda x:x.update(line='2'),lambda x:x.update(side='under'),lambda x:x.update(stat='rebounds'),lambda x:x.update(game=x['game'].replace('12-30','12-31')))):
  L,c=new();L.sitting('NBA',S1());L.sitting('NBA',std('2')+swap('ok',f));assert len(L.walk()[0]['NBA']['use'])==5,i
# and the same game typed another way is still the same slip
L,c=new();L.sitting('NBA',S1());no(lambda:L.sitting('NBA',std('2')+swap('no',lambda x:x.update(game='The City '+x['game'].upper().replace(' AT ','  at ')))),'same slip');no(lambda:L.sitting('NBA',std('2')+swap('no',lambda x:x.update(game='NOP@DET'))),'write the game')
assert entry.work([r('g',p,'standard',1.8,1,a=6.5,g=q) for p,q in(('a','Heat at Magic 2026-12-30'),('b','Miami HEAT  at orlando magic 2026-12-30'),('c','Suns at Jazz 2026-12-30'))])[0]['apart'] is False
# THE PUBLISHED FINGERPRINT
L,c=new();L.sitting('NBA',S1());keep=L.lines();P=L.pub.L[:]
M=ledger.Log('/tmp/ledgertest2.jsonl',Clock(),Pub())
if os.path.exists(M.f):os.remove(M.f)
b=S1();b[0]['page_x']='1.79';M.sitting('NBA',b)  # a second, tidy log that was never published here
M.pub=L.pub;no(lambda:M.say('NBA'),'not the published one');no(lambda:M.sitting('NBA',std('2')),'not the published one')
os.remove(M.f);no(lambda:M.sitting('NBA',S1()),'not the published one');no(lambda:M.say('NBA'),'not the published one')  # starting over
open(L.f,'w').write('\n'.join(keep[:-1])+('\n' if keep[:-1] else ''));no(lambda:L.say('NBA'),'not the published one');open(L.f,'w').write('\n'.join(keep)+'\n')
class Down(Pub):
  def read(s):raise ledger.Stop('GitHub could not be read')
  def add(s,x):pass
q=L.pub;L.pub=Down();no(lambda:L.sitting('NBA',std('2')),'could not be read');L.pub=q;assert L.lines()==keep
class Lost(Pub):
  def add(s,x):pass
L.pub=Lost();L.pub.L=P[:];no(lambda:L.sitting('NBA',std('2')),'not published yet');no(lambda:L.sitting('NBA',std('2',(3,),'b')),'not published yet');no(lambda:L.say('NBA'),'not published yet')
L.pub=q;L.publish();assert L.say('NBA').startswith('CHOOSING') and len(q.L)==2
print('ALL ENTRY TESTS PASS')
