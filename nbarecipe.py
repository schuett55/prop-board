"""The football recipe (good unders in, lean to safer legs) and 2 leg slips on the NBA, games it was never built on. Totals only. python nbarecipe.py"""
import os
HERE_=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE_+'/nbastudy.py').read()
PT1,PT2=SRC.index("LB=lambda m:LAB"),SRC[SRC.index("print('\\n9 UNDERDOG, last price before the game')"):SRC.index("UQ=lambda s,c=lambda r:1:")]
exec(compile(SRC[:PT1],'nbastudy.py','exec'));LB=lambda m:LAB['nba'].get(m,m);nn=lambda x:x is not None;ez=lambda r:0 if not r['rk'] else (31-2*r['rk'])/29
exec(compile(PT2,'nbastudy.py','exec'))
SMB={'bet99','tonybet','betonlineag','onexbet','stoiximan','superbet_ro'};PAYZ={2:3.5,3:6.5,4:12,5:20}
def rows(Q,ud):
  o=[]
  for r in Q:
    if r['n']<(3 if ud else 2) or r['f'] is None:continue
    for s in 'ou':
      if r[s] is None:continue
      k=1 if s=='o' else -1;x=r[s]*.5373 if ud else r[s]/1.87;f=r['f'] if s=='o' else 1-r['f'];o.append(dict(d=r['d'],b=r.get('b','underdog'),g=r['g'],p=r['p'],t=r['tm'],mk=r['mk'],s=s,f=f,x=x,raw=f*x/.5373,sc=f*x/.5373+.037*k*ez(r)+.04*k*((r['h'] if nn(r['h']) else .5)-.5),y=r['y'] if s=='o' else 1-r['y'],late=r['late']))
  G=collections.defaultdict(list);[G[r['d'],r['b']].append(r) for r in o];return G
def fill(P,z,use=()):
  ng=len({r['g'] for r in P}) or 1
  for cap in range(-(-z//ng),z+1):
    L=[]
    for r in P:
      if len(L)<z and r['p'] not in use and all(q['p']!=r['p'] for q in L) and not(len(L)==z-1 and len({q['t'] for q in L+[r]})<2) and sum(q['g']==r['g'] for q in L)<cap and sum(q['mk']==r['mk'] for q in L)<2:L.append(r)
    if len(L)==z:return L
def two_(q,z,un,w,oo):
  P=[(r['sc']+w*(r['f']-.5),i,r) for i,r in enumerate(q) if (r['s']=='o' and r['x']*1.87<=1.951) or r['s']=='u' and not oo and un and r['raw']>=un];P=[r for *_,r in sorted(P,key=lambda a:(-a[0],a[1]))]
  A=fill(P,z)
  if not A:return []
  B=fill(P,z,{A[0]['p'],A[1]['p']} if z>2 else {r['p'] for r in A});return [A]+([B] if B else [])
def out(tag,D,z,n,un,w,oo,top=2):
  X=[(d,all(r['y'] for r in L),PAYZ[z]*math.prod(r['x'] for r in L),sum(r['y'] for r in L),L[0]['late'],sum(r['s']=='u' for r in L)) for (d,b),q in D.items() for L in two_(q,z,un,w,oo)[:top]]
  if len(X)<20:return print('  NBA',tag,z,n,'too few')
  G=collections.defaultdict(lambda:[0,0]);
  for a in X:G[a[0]][0]+=a[1]*a[2];G[a[0]][1]+=1
  v=list(G.values());bs=sorted((lambda s:sum(x for x,_ in s)/sum(c for _,c in s))(random.choices(v,k=len(v))) for _ in range(300));h=lambda q:f"{100*st.mean(a[1] for a in q):.1f}% {st.mean(a[1]*a[2] for a in q):.2f}" if len(q)>9 else 'few'
  print(f"  NBA {tag} {z} legs, {n:30} slips {len(X):4} days {len(G):2}, legs hit {100*sum(a[3] for a in X)/z/len(X):.1f}, unders {100*sum(a[5] for a in X)/z/len(X):.0f}%, pays {st.mean(a[2] for a in X):4.1f}x, ALL HIT {100*st.mean(a[1] for a in X):4.1f}%, back {st.mean(a[1]*a[2] for a in X):.2f} [{bs[15]:.2f} to {bs[-16]:.2f}] | halves {h([a for a in X if not a[4]])} / {h([a for a in X if a[4]])}")
S1=rows([r for r in E if r['b'] in SMB],0);S2=rows(X,1)
DAYS_=sorted({d for d,_ in S2});print('  NBA Underdog days',len(DAYS_),'legs',sum(map(len,S2.values())),'plain price share',round(st.mean(abs(r['x']-1)<.02 for q in S2.values() for r in q),2))
for top in(1,2):
  for tag,D in((f'season first {top}',S1),(f'UNDERDOG first {top}',S2)):
    for z in(2,3,4,5):
      for n,un,w,oo in(('now, overs only',0,0,1),('overs, lean 1',0,1,1),('good unders .97+, no lean',.97,0,0),('NEW: unders .97+, lean 1',.97,1,0),('unders .97+, lean .5',.97,.5,0),('unders .95+, lean 1',.95,1,0),('unders 1+, lean 1',1,1,0),('unders .97+, lean 1.5',.97,1.5,0)):out(tag,D,z,n,un,w,oo,top)
