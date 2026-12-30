import entry,random
def r(e,p,k,x,m='',c='',a='',g=None,sx='',sm='',s='NBA',d='1'):return dict(sport=s,date=d,entry=e,player=p,game=g or p,stat='points',side='over',line='1',kind=k,page_x=str(x),feed_mult=str(m),std_page_x=str(sx),std_mult=str(sm),chance=str(c),actual_x=str(a))
D=entry.work([r('Dec 27','G','standard',1.74,1,a=5.39),r('Dec 27','J','standard',1.80,1,a=5.39),r('Dec 27','C','standard',1.55,.83,a=5.39)])[0];assert set(D['right'])=={'FEED','SPLIT','LIFT','SUBSET'};entry.show(D)
assert entry.work([r('A',p,'standard',1.8,1,.5,6.5,'same') for p in'abc'])[0]['chance'] is None
assert abs(entry.work([r('A',p,'standard',1.8,1,.5,6.5) for p in'abc'])[0]['back']-.8125)<1e-9
PLAN=[(5,2),(5,5),(4,2),(3,1),(3,3),(3,2),(4,4),(5,3)]  # picks, alternates; the first four on day 1
S5=[r(f'std{n}{d}',f's{d}{n}{j}','standard',1.8,1,a=entry.BASE[n],d=d) for d in'12' for n in(3,4,5) for j in range(n)]
def one(e,L,truth,day,pred=None):
  n=len(L);b=entry.BASE[n];v=1 if truth=='PAGE' else entry.BASE[sum(q['k']=='standard' for q in L)] if truth=='SUBSET' else b
  for q in L:
    s=q['k']=='standard';v*=q['x'] if truth=='PAGE' else q['sm'] if s else q['x'] if truth=='SUBSET' else q['x']/1.87 if truth=='FEED' else q['x']/b**(1/n) if truth=='SPLIT' else q['x']*q['sm']/q['sx'] if truth=='LIFT' else q['x']/1.87*1.05
  R=[r(e,f'{e}{j}',q['k'],round(q['x'],2),q['sm'] if q['k']=='standard' else '',a=round(v,2),sx=round(q['sx'],2) if q['sx'] else '',sm=q['sm'] if q['k']=='alternate' else '',d=day) for j,q in enumerate(L)]
  if pred:
    p=round(entry.span(R,pred)[0],2)
    for x in R:x['pred_x']=str(p)
  return R
def legs(n,al,rnd):
  L=[]
  for j in range(n):
    sm=rnd.choice([1,1,1,.92,1.07]);sx=sm*1.87*rnd.uniform(.93,.985);L.append(dict(k='alternate',x=rnd.uniform(1.18,1.62) if rnd.random()<.8 else rnd.uniform(1.9,2.6),sx=sx,sm=sm) if j<al else dict(k='standard',x=sx,sx='',sm=sm))
  return L
def sim(truth,rnd,plan=PLAN,std=S5,nopred=False):
  R=list(std);win=None
  for i,(n,al) in enumerate(plan):
    if not win:
      u,l,v=entry.verdict(entry.work(R),'NBA')
      if v.startswith('CHOSEN'):win=l[0]
      if v.startswith('NO'):break
    R+=one(f'E{i}',legs(n,al,rnd),truth,'1' if i<4 else '2',None if nopred else win)
  return entry.verdict(entry.work(R),'NBA')
import collections
rnd=random.Random(7)
for t in entry.F+('NONE',):
  C=collections.Counter(' '.join(sim(t,rnd)[2].replace(',','').split()[:2]) for _ in range(400));print(t,dict(C));assert sum(v for k,v in C.items() if k.startswith('ACCEPTED') and k!='ACCEPTED '+t)<=8,C
  if t!='NONE':assert C['ACCEPTED '+t]>=340 and not C['NO FORMULA'],C
# bug 1: a tie at five may not be accepted later. five 3 and 4 pick entries that leave FEED, SPLIT, SUBSET close
fix=lambda n,al,x=1.40:[dict(k='alternate',x=x,sx=1.80,sm=1) for _ in range(al)]+[dict(k='standard',x=1.80,sx='',sm=1) for _ in range(n-al)]
T=[one('t1',fix(3,1),'FEED','1'),one('t2',fix(3,1),'FEED','1'),one('t3',fix(4,1),'FEED','1'),one('t4',fix(3,1),'FEED','2'),one('t5',fix(3,3),'FEED','2')]
u,l,v=entry.verdict(entry.work(S5+sum(T,[])),'NBA');assert v.startswith('CHOOSING') and 'tie' in v and len(l)>1,v
T5=T+[one('t6',fix(5,5),'FEED','2')];u,l,v=entry.verdict(entry.work(S5+sum(T5,[])),'NBA');assert v=='CHOSEN FEED, 3 blind to go',v  # chosen at the sixth, blind starts after it
# bug 2: 2, 3 and 4 picks are not 3, 4 and 5, and 2 pick entries do not count
B=[one('b1',fix(4,2),'LIFT','1'),one('b2',fix(3,1),'LIFT','1'),one('b3',fix(2,1),'LIFT','1'),one('b4',fix(4,4),'LIFT','2'),one('b5',fix(3,2),'LIFT','2'),one('b6',fix(4,1),'LIFT','2')]
u,l,v=entry.verdict(entry.work(S5+sum(B,[])),'NBA');assert len(u)==5 and 'sizes 3, 4 and 5' in v,v
# standards of 4 and 5 are needed, blind ones need a prediction, a wrong blind one rejects
assert 'standard checks' in sim('FEED',rnd,PLAN[:5],[x for x in S5 if x['entry'].startswith('std3')])[2]
assert sim('FEED',rnd,nopred=True)[2]=='REJECTED FEED'
G=sum([one(f'g{i}',fix(n,a),'FEED','1' if i<4 else '2') for i,(n,a) in enumerate(PLAN[:5])],[]);assert entry.verdict(entry.work(S5+G),'NBA')[2].startswith('CHOSEN FEED')
assert entry.verdict(entry.work(S5+G+one('w',fix(5,3),'LIFT','2','FEED')),'NBA')[2]=='REJECTED FEED'
# his example: 6.5 x 1.40 x 1.40
assert abs(entry.span(one('x',fix(5,2),'SUBSET','1'),'SUBSET')[0]-12.74)<1e-9
print('ALL ENTRY TESTS PASS')
