"""Feasibility only: could tonight's board fill a slip at a chosen chance? Counts only, no names."""
import json,urllib.request,time,collections,random,gzip,statistics as st
from common import unlock
b=unlock(json.loads(urllib.request.urlopen('https://schuett55.github.io/prop-board/board.json?x=2').read()));b=json.loads(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b)
R=[r for r in b['sports']['nba']['rows'] if not r.get('gi') is None];d0=min(r['d'] for r in R);R=[r for r in R if r['d']==d0 and r.get('n',0)>=3 and r.get('f')]
ch=[r['f'] for r in R]+[1-r['f'] for r in R if r.get('um')];print('BLD today rows',len(R),'players',len({r['p'] for r in R}),'sides',len(ch),'chance bands',{f'{a}-{a+5}':sum(a<=100*c<a+5 for c in ch) for a in range(30,95,5)})
print('BLD example shapes',{k:type(R[0][k]).__name__ for k in('f','om','um','n','g','d')},'mult',sorted({r['om'] for r in R if r.get('om')})[:3],sorted({r['om'] for r in R if r.get('om')})[-3:])
O=[(r['f'],r['om'],r['p'],r['g'],r['m']) for r in R if r.get('om')]+[(1-r['f'],r['um'],r['p'],r['g'],r['m']) for r in R if r.get('um')]
B={3:6.5,4:12,5:20};rnd=random.Random(3)
def find(z,T,O,tries=60):
  best=None
  for _ in range(tries):
    L=[]
    while len(L)<z:
      x=rnd.choice(O)
      if all(x[2]!=y[2] and x[3]!=y[3] for y in L):L.append(x)
    for _ in range(12):
      i=rnd.randrange(z);q=1
      for j,x in enumerate(L):
        if j!=i:q*=x[0]
      c=min((x for x in rnd.sample(O,min(250,len(O))) if all(x[2]!=y[2] and x[3]!=y[3] for j,y in enumerate(L) if j!=i)),key=lambda x:abs(q*x[0]-T),default=None)
      if c:L[i]=c
    q=1
    for x in L:q*=x[0]
    if best is None or abs(q-T)<abs(best[0]-T)-.002 or abs(q-T)<=abs(best[0]-T)+.002 and sum(x[0]*x[1] for x in L)>sum(x[0]*x[1] for x in best[1]):best=(q,L)
  return best
for z in(3,4,5):
  for T in(.05,.1,.15,.2,.3,.4,.5):
    t=time.time();q=[find(z,T,O) for _ in range(5)];m=min(q,key=lambda x:abs(x[0]-T));pay=[];[pay.append(B[z]*__import__('math').prod(x[1] for x in L)) for _,L in q]
    print(f"BLD standard only, {z} legs, target {100*T:.0f}%: closest {100*m[0]:.1f}, pays about {st.mean(pay):.2f}x, needs {100/st.mean(pay):.0f}%, back {st.mean(p*x[0] for p,x in zip(pay,q)):.2f}, {200*(time.time()-t):.0f} ms each")
