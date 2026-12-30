import entry,random
def r(e,p,k,x,m='',c='',a='',g=None,sx='',sm='',s='NBA',d='1'):return dict(sport=s,date=d,entry=e,player=p,game=g or p,stat='points',side='over',line='1',kind=k,page_x=str(x),feed_mult=str(m),std_page_x=str(sx),std_mult=str(sm),chance=str(c),actual_x=str(a))
D=entry.work([r('Dec 27','G','standard',1.74,1,a=5.39),r('Dec 27','J','standard',1.80,1,a=5.39),r('Dec 27','C','standard',1.55,.83,a=5.39)])[0];assert set(D['right'])=={'FEED','SPLIT','LIFT'};entry.show(D)
assert entry.work([r('A',p,'standard',1.8,1,.5,6.5,'same') for p in'abc'])[0]['chance'] is None
assert abs(entry.work([r('A',p,'standard',1.8,1,.5,6.5) for p in'abc'])[0]['back']-.8125)<1e-9
PLAN=[(3,3),(3,1),(4,2),(5,2),(5,5),(3,2),(4,4),(5,3)]  # picks, alternates
def sim(truth,rnd,plan=PLAN,bad=False):
  R=[];
  for i,(n,al) in enumerate(plan):
    day=str(1+i%2);L=[]
    for j in range(n):
      sm=rnd.choice([1,1,1,.92,1.07]);sx=sm*1.87*rnd.uniform(.93,.985)
      if j<al:x=rnd.uniform(1.18,1.62) if rnd.random()<.8 else rnd.uniform(1.9,2.6);L.append(dict(k='alternate',x=x,sx=sx,sm=sm))
      else:L.append(dict(k='standard',x=sx,sx='',sm=sm))
    b=entry.BASE[n];v=1 if truth=='PAGE' else b
    for q in L:
      v*=q['x'] if truth=='PAGE' else q['sm'] if q['k']=='standard' else q['x']/1.87 if truth=='FEED' else q['x']/b**(1/n) if truth=='SPLIT' else q['x']*q['sm']/q['sx'] if truth=='LIFT' else q['x']/1.87*1.05
    for j,q in enumerate(L):R.append(r(f'E{i}',f'p{i}{j}',q['k'],round(q['x'],2),q['sm'] if q['k']=='standard' else '',a=round(v,2),sx=round(q['sx'],2) if q['sx'] else '',sm=q['sm'] if q['k']=='alternate' else '',d=day))
  for day in'12':R+=[r('ctrl','c'+day+str(j),'standard',1.8,1,a=6.5 if not bad else 5.8,d=day) for j in range(3)]
  return entry.verdict(entry.work(R),'NBA')
rnd=random.Random(7)
for t in entry.F+('NONE',):
  import collections;C=collections.Counter(' '.join(sim(t,rnd)[2].split()[:2]) for _ in range(400));print(t,dict(C));assert C['ACCEPTED '+t]>=(396 if t!='NONE' else 0) and sum(v for k,v in C.items() if k.startswith('ACCEPTED') and k!='ACCEPTED '+t)<=8,C
assert sim('FEED',rnd,PLAN[:3])[2].startswith('STILL') and sim('LIFT',rnd,PLAN[:5])[2].startswith('CHOSEN') and sim('FEED',rnd,bad=True)[2].startswith('STILL')
print('ALL ENTRY TESTS PASS')
