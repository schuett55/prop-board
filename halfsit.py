"""His two ideas, named before looking (Dec 29, 2026, 12:25 AM): do halftime overs cash in garbage time (team well behind) or against a soft defense? Totals only. python halfsit.py"""
import collections,statistics as st,random
from half5 import L_,mid,p,TM,SC
rnd=random.Random(6)
# yards allowed a game before that week, pass and rush, rank 1 = allows the most
A=collections.defaultdict(lambda:collections.defaultdict(lambda:collections.defaultdict(float)));T_=collections.defaultdict(set)
for r in p[p.play_type.isin(['pass','run'])].itertuples():
  k='pass' if r.play_type=='pass' else 'run'
  if r.yards_gained==r.yards_gained:A[k][r.defteam][r.week]+=r.yards_gained
  T_[r.defteam].add(r.week)
RK={}
def rank(k,t,w):
  if (k,w) not in RK:
    v={d:sum(A[k][d][x] for x in T_[d] if x<w)/max(1,len([x for x in T_[d] if x<w])) for d in T_};RK[k,w]={d:i+1 for i,d in enumerate(sorted(v,key=lambda d:(-v[d],d)))}
  return RK[k,w][t]
X=[]
for r in L_:
  tm=r['tm']
  if tm is None or r['lead'] is None:continue
  a,h=SC[r['g']][:2];o=a if tm==h else h;r['rk']=rank('run' if r['k'] in('ruy','ru') else 'pass',o,int(r['g'][5:7]));X.append(r)
def out(n,q):
  if len(q)<20:return print(f'LKS {n}: {len(q)}, too few')
  G=collections.defaultdict(list);[G[r['g']].append(r['y']*r['x']) for r in q];v=list(G.values());b=sorted((lambda c:sum(map(sum,c))/sum(map(len,c)))(rnd.choices(v,k=len(v))) for _ in range(3000));m=lambda z:st.mean(r['y']*r['x'] for r in z) if z else 0
  print(f"LKS {n}: {len(q)} lines, {len(G)} games, never touched it {sum(not r['touched'] for r in q)}, hit {100*st.mean(r['y'] for r in q):.1f} needed {100*st.mean(1/r['x'] for r in q):.1f} back {m(q):.2f} ({b[75]:.2f}-{b[-76]:.2f}) halves {m([r for r in q if r['d']<mid]):.2f} {m([r for r in q if r['d']>=mid]):.2f}")
LD=[('down 14+',lambda r:r['lead']<=-14),('down 7 to 13',lambda r:-13<=r['lead']<=-7),('within 6',lambda r:abs(r['lead'])<=6),('ahead 7 to 13',lambda r:7<=r['lead']<=13),('ahead 14+',lambda r:r['lead']>=14)]
MU=[('soft, 8 worst',lambda r:r['rk']<=8),('middle',lambda r:8<r['rk']<25),('tough, 8 best',lambda r:r['rk']>=25)]
KD=[('CATCHES AND REC YARDS',lambda r:r['k'] in('rec','recy')),('NOTHING AT THE HALF, catches and rec yards',lambda r:r['k'] in('rec','recy') and r['h1']<=0),('PASSING',lambda r:r['k'] in('pay','pa','ptd')),('RUSHING',lambda r:r['k'] in('ruy','ru'))]
for s,w in(('o','OVER'),('u','UNDER')):
  for kn,kc in KD:
    q=[r for r in X if r['s']==s and kc(r)];print('LKS ==',w,kn)
    for n,c in LD+MU:out('  '+n,[r for r in q if c(r)])
    out('  all',q)
    if s=='o':out('  down 7+ and soft',[r for r in q if r['lead']<=-7 and r['rk']<=8])
