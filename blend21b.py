"""Slips from blend21.pkl: game story legs + easier rushing unders that fit the story, 2 to 5 legs, from different games the same day. Prices: regular leg 1.87x, easier number .93 / its fair chance, story legs together x .986 (seen once)."""
import pandas as pd,numpy as np,itertools,collections,random
D=pd.read_pickle('/tmp/sm/blend21.pkl')
D['week']=D.game_id.str[:7]
f=lambda q,n:f"{len(q):4} said {100*q[f'u{n}'].mean():.0f} hit {100*q[f'y{n}'].mean():.0f} back {(q[f'y{n}']*.93/q[f'u{n}'].clip(.05)).mean():.2f}"
B=D[D.kind.isin(['RB ryd','RB car','RB lng'])]
for n_,m in(('top 4 D, underdog 3+',(B.rk<=4)&(B.sp<=-3)),('top 4 D, any',(B.rk<=4)),('top 4 D, underdog 3 to 7',(B.rk<=4)&B.sp.between(-7,-3)),('any D, underdog 7+',B.sp<=-7)):
  print('\n',n_)
  for a,b in((2010,2014),(2015,2018),(2019,2021),(2022,2023),(2024,2024),(2025,2025),(2026,2026)):
    q=B[m&B.season.between(a,b)];print(f"  {a}-{b}  regular {f(q,0)} | 2 steps {f(q,2)} || yards only 2 steps {f(q[q.kind=='RB ryd'],2)}")
# slips
W=collections.defaultdict(lambda:collections.defaultdict(list));P={k:{(r.game_id,r.posteam):r for r in q.itertuples()} for k,q in D.groupby('kind')}
for (g,t),r in P['RB car'].items():
  day=r.season,r.game_date;k=P['K kp'].get((g,t));o=P['QB thr'].get((g,r.opp))
  if 3<=r.sp<=7:
    c=int(r.y0==0);
    if o is not None:
      x=int(o.y0==0);W[day]['pair'].append((g,c*x,3.5*.986))
      if k is not None:W[day]['story'].append((g,c*x*int(k.y0==0),6.5*.986))
    if k is not None:W[day]['bk'].append((g,c*int(k.y0==0),3.5*.986))
for (g,t),r in P['RB ryd'].items():
  day=r.season,r.game_date
  if r.sp<=-3 and r.rk<=4:W[day]['U'].append((g,r.y2,.93/r.u2));W[day]['U0'].append((g,r.y0,1.87))
  if r.sp<=-3 and r.rk<=8:W[day]['V'].append((g,r.y2,.93/r.u2))
for (g,t),r in P['QB pyd'].items():
  if r.sp<=-3:W[(r.season,r.game_date)]['P'].append((g,int(r.y0==0),1.87))   # trailing quarterback's yards over
R=random.Random(4)
T=[('2 legs: two easier unders','U U'),('2 legs: back + other QB, one game','pair'),('2 legs: back + his kicker','bk'),('2 legs: easier under + trailing QB yards','U P'),('3 legs: GAME STORY','story'),('3 legs: story pair + easier under','pair U'),('3 legs: story pair + regular under','pair U0'),('3 legs: back + kicker + easier under','bk U'),('4 legs: GAME STORY + easier under','story U'),('4 legs: GAME STORY + easier under (top 8 D)','story V'),('4 legs: two story pairs','pair pair'),('4 legs: story pair + two easier unders','pair U U'),('5 legs: GAME STORY + two easier unders','story U U'),('5 legs: GAME STORY + story pair','story pair'),('6 legs: two GAME STORIES','story story')]
print('\nSLIPS, every mix from different games the same day, each day counts once')
for n,t in T:
  ks=t.split();o=[]
  for d,w in W.items():
    L=[w.get(k,[]) for k in ks]
    if not all(L):continue
    c=[]
    al=list(itertools.product(*L))
    if len(al)>4000:al=R.sample(al,4000)
    for s in al:
      if len({x[0] for x in s})==len(s):c.append((np.prod([x[1] for x in s]),np.prod([x[2] for x in s])))
    if c:o.append((d[0],np.mean([x[0] for x in c]),np.mean([x[1] for x in c]),np.mean([x[0]*x[1] for x in c]),len(c)))
  o=pd.DataFrame(o,columns=['y','h','p','b','n'])
  g=lambda q:f"{len(q):3} days {100*q.h.mean():4.1f}% back {q.b.mean():.2f}" if len(q)>5 else f"few ({len(q)})"
  print(f"{n:46} pays {o.p.mean():5.1f}x needs {100/o.p.mean():4.1f}% | 2010-18 {g(o[o.y<2019])} | 2019-21 {g(o[o.y.between(2019,2021)])} | 2022-26 {g(o[o.y>=2022])} | 2024-26 {g(o[o.y>=2024])}")
