"""What the halftime line still needed and whether it cashed (his ask, Dec 29, 2026). A description, the cuts were set before looking. Totals only. python halfneed.py"""
import collections,statistics as st,random
from half5 import L_,mid
rnd=random.Random(5);P=collections.defaultdict(dict)
for r in L_:P[r['g'],r['i'],r['k'],r['l']][r['s']]=r
Q=[x for x in P.values() if 'o' in x and 'u' in x];NAME={'rec':'catches','recy':'receiving yards','ruy':'rush yards','ru':'carries','pay':'pass yards','pa':'throws','cm':'completions','ptd':'pass TDs'}
def ci(q,s):
  G=collections.defaultdict(list);[G[x[s]['g']].append(x[s]['y']*x[s]['x']) for x in q];v=list(G.values());b=sorted((lambda c:sum(map(sum,c))/sum(map(len,c)))(rnd.choices(v,k=len(v))) for _ in range(3000));return f"{b[75]:.2f}-{b[-76]:.2f}"
def out(n,q):
  if len(q)<25:return print(f'LKN {n}: {len(q)}, too few')
  t=''
  for s,w in(('o','over'),('u','under')):
    z=[x[s] for x in q];e=[r for r in z if r['d']<mid];l=[r for r in z if r['d']>=mid];b=lambda a:st.mean(r['y']*r['x'] for r in a) if a else 0
    t+=f" | {w} hit {100*st.mean(r['y'] for r in z):.1f} needed {100*st.mean(1/r['x'] for r in z):.1f} back {b(z):.2f} ({ci(q,s)}) halves {b(e):.2f} {b(l):.2f}"
  o=[x['o'] for x in q];got=[V_(r) for r in o]
  print(f"LKN {n}: lines {len(q)} | line {st.mean(r['l'] for r in o):.1f} had {st.mean(r['h1'] for r in o):.1f} still needed {st.mean(r['need'] for r in o):.1f} got {st.mean(got):.1f} middle {st.median(r['need'] for r in o):.1f}/{st.median(got):.1f}{t}")
from half5 import V
V_=lambda r:V[r['g'],r['i'],r['k'],1]
print('LKN == ALL');out('all',Q)
print('LKN == BY KIND');[out(NAME[k],[x for x in Q if x['o']['k']==k]) for k in NAME]
print('LKN == STILL NEEDS, as a share of what he had at the half')
B=[('had nothing',lambda r:r['h1']<=0),('up to half as much again',lambda r:r['h1']>0 and r['need']/r['h1']<=.5),('half to 80%',lambda r:r['h1']>0 and .5<r['need']/r['h1']<=.8),('about the same, 80 to 120%',lambda r:r['h1']>0 and .8<r['need']/r['h1']<=1.2),('more, 120 to 200%',lambda r:r['h1']>0 and 1.2<r['need']/r['h1']<=2),('over double',lambda r:r['h1']>0 and r['need']/r['h1']>2)]
for n,c in B:out(n,[x for x in Q if c(x['o'])])
print('LKN == BY KIND AND NEED')
for k in('rec','recy','ruy','pay'):
  for n,c in B:out(NAME[k]+', '+n,[x for x in Q if x['o']['k']==k and c(x['o'])])
print('LKN == HALFTIME LINE AGAINST HIS PREGAME LINE')
W=[x for x in Q if x['o']['pre']]
for n,c in(('dropped 25%+',lambda z:z<=.75),('dropped 5 to 25%',lambda z:.75<z<=.95),('about the same',lambda z:.95<z<1.05),('up 5 to 25%',lambda z:1.05<=z<1.25),('up 25%+',lambda z:z>=1.25)):out(n,[x for x in W if c(x['o']['l']/x['o']['pre'])])
print('LKN == FIRST HALF AGAINST HIS PREGAME LINE')
for n,c in(('under 25% of it',lambda z:z<.25),('25 to 45%',lambda z:.25<=z<.45),('45 to 65%',lambda z:.45<=z<.65),('65%+',lambda z:z>=.65)):out(n,[x for x in W if c(x['o']['h1']/x['o']['pre'])])
print('LKN == HOW CLOSE IT ENDED (second half made / still needed)')
o=[(V_(x['o']),x['o']['need']) for x in Q];n=len(o)
for a,b,w in((-99,.5,'under half of it'),(.5,.8,'50 to 80%'),(.8,1,'80 to 100%, just missed'),(1,1.25,'just cleared, up to 125%'),(1.25,2,'125 to 200%'),(2,999,'double or more')):print(f"LKN {w}: {100*sum(a<=g/d<b for g,d in o)/n:.1f}%")
