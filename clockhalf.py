"""The same question at NFL halftime, on the saved halftime prices (exact numbers only, 2+ books). Totals only."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
  s=open('halfbets.py').read();exec(compile(s[:s.index('R=[];C=collections.Counter()')],'hb','exec'))
O=[]
for i,g in S.items():
  gid=g['id'];aw,hm,_,_=SC[gid];U_=collections.defaultdict(list);N=collections.defaultdict(lambda:collections.defaultdict(list))
  for b,mk,pl,pt,seg,alt in g['r']:
    if pt is None or '@' in mk or mk not in KS:continue
    q=[z for z in seg if z[1] is not None and z[2] is not None]
    if b=='underdog':U_[mk,key(pl)]+=[(z[0],pt,z[1],z[2]) for z in q]
    else:N[mk,key(pl)][pt,b]+=[(z[0],ip(z[1])/(ip(z[1])+ip(z[2]))) for z in q if 1<=ip(z[1])+ip(z[2])<1.2]
  for (mk,k),us in U_.items():
    w=[j for t in(aw,hm) for j in BYN.get((k,t),())];w=[j for j in w if (gid,j) in TM] or w
    if len(w)!=1:continue
    h1,a=f(gid,w[0],KS[mk]);us.sort();dn=set()
    for t in range(60,max(61,g['gap']-30),60):
      u=[z for z in us if z[0]<=t]
      if not u or u[-1][1]==a or h1>u[-1][1]:continue
      u=u[-1];v=[]
      for (pt,b),q in N[mk,k].items():
        z=[y for y in q if y[0]<=t]
        if pt==u[1] and z and z[-1][0]>=-240:v.append((t-z[-1][0],z[-1][1]))
      if len(v)<2:continue
      m=slipx(u[2],u[3]);F=st.median(q for _,q in v)
      for sd in 'ou':
        x=1.87*m[sd=='u'];p_=F if sd=='o' else 1-F
        if x and p_*x/1.0>=1.04*1.0 and sd not in dn:dn.add(sd);O.append(dict(g=gid,p=w[0],sd=sd,p_=p_,x=x,y=int((a>u[1])==(sd=='o')),ua=t-u[0],ba=min(z for z,_ in v),bm=st.median(z for z,_ in v)))
def row(n,q):
  if len(q)<25:return print('CLK half',n,'few',len(q))
  G=collections.defaultdict(list);[G[r['g']].append(r['y']-r['p_']) for r in q];v=list(G.values());b=sorted((lambda c:sum(map(sum,c))/sum(map(len,c)))(rnd.choices(v,k=len(v))) for _ in range(400))
  print(f"CLK half {n}: {len(q)} in {len(G)} games, said {100*st.mean(r['p_'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f} needed {100*st.mean(1/r['x'] for r in q):.1f} gap {100*st.mean(r['y']-r['p_'] for r in q):+.1f} [{100*b[10]:+.1f} {100*b[389]:+.1f}] back {st.mean(r['y']*r['x'] for r in q):.2f}")
row('looks 4%+ good',O)
for n,c in(('Underdog changed last',lambda r:r['ua']<r['ba']),('a book changed last',lambda r:r['ua']>=r['ba']),('middle book 3+ min old',lambda r:r['bm']>=180),('middle book under 3 min',lambda r:r['bm']<180),('overs',lambda r:r['sd']=='o'),('unders',lambda r:r['sd']=='u'),('overs, Underdog last',lambda r:r['sd']=='o' and r['ua']<r['ba']),('unders, Underdog last',lambda r:r['sd']=='u' and r['ua']<r['ba'])):row(n,[r for r in O if c(r)])
