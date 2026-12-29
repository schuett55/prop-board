"""NBA review with what football taught us (his ask, Dec 29, 2026). Reads saved games only, changes nothing, totals only. python nbacheck.py"""
import io,contextlib,os,collections,random,math,statistics as st
src=open('nbastudy.py').read();src=src[:src.index("UQ=lambda s,c=lambda r:1:")]
with contextlib.redirect_stdout(io.StringIO()):exec(compile(src,'nbastudy','exec'))
import nba_opt as S, json,zipfile,subprocess
rnd=random.Random(5);S.HI=1.951
print('LKN season player bets',len(R),'stand in prices',len(E),'| Underdog bets',len(X),'games',len({r['g'] for r in X}))
SM={'bet99','tonybet','betonlineag','onexbet','stoiximan','superbet_ro'}
def rows(src):
  for r in (X if src=='UD' else [r for r in E if r['b'] in SM]):
    if not r['f'] or r['n']<3:continue
    for s in 'ou':
      if r[s]:yield dict(p=r['p'],pid=r['p'],t=r['tm'],g=r['g'],m=r['mk'],mk=r['mk'],l=float(r['l']),s=s,x=r[s]/1.861,f=r['f'] if s=='o' else 1-r['f'],n=r['n'],y=r['y'] if s=='o' else 1-r['y'],d=r['d'],b=r.get('b','UD'),late=r['late'],h=r['h'],ez=0 if not r['rk'] else (31-2*r['rk'])/29,gdp=False,gds=False,gdm=False)
Z={k:list(rows(k)) for k in('UD','season')}
def one_(Q):  # each bet once
  G=collections.defaultdict(list);[G[r['g'],r['p'],r['mk'],r['l'],r['s']].append(r) for r in Q];return [dict(v[0],y=v[0]['y'],f=st.mean(a['f'] for a in v),x=st.mean(a['x'] for a in v)) for v in G.values()]
def line(n,Q,least=40):
  Q=one_(Q)
  if len(Q)<least:return print(f'LKN {n}: only {len(Q)}')
  G=collections.defaultdict(list);[G[r['g']].append((r['y']*1.861*r['x'],1)) for r in Q];v=list(G.values());bs=sorted((lambda z:sum(a for q in z for a,_ in q)/sum(map(len,z)))(rnd.choices(v,k=len(v))) for _ in range(400));a,b=[[r for r in Q if r['late']==w] for w in(False,True)];bk=lambda q:f"{st.mean(r['y']*1.861*r['x'] for r in q):.2f}" if len(q)>=20 else '-'
  print(f"LKN {n}: {len(Q)} said {100*st.mean(r['f'] for r in Q):.1f} hit {100*st.mean(r['y'] for r in Q):.1f} needed {100*st.mean(1/(1.861*r['x']) for r in Q):.1f} back {bk(Q)} [{bs[10]:.2f} {bs[-11]:.2f}] halves {bk(a)} {bk(b)}")
W=S.worth
for k,q in Z.items():
  print('LKN ==',k)
  for s,n in(('o','overs'),('u','unders')):
    Q=[r for r in q if r['s']==s];line(f'{k} {n}, all',Q);[line(f'{k} {n}, worth {a} to {b}',[r for r in Q if a<=W(r)<b and r['x']*1.87<=1.951]) for a,b in((.9,.94),(.94,.97),(.97,1),(1,1.05),(1.05,1.15),(1.15,9))];line(f'{k} {n}, worth .97+, any price',[r for r in Q if W(r)>=.97]);line(f'{k} {n}, worth .97+, paying over 1.95x',[r for r in Q if W(r)>=.97 and r['x']*1.87>1.951])
    for m in('player_points','player_rebounds','player_assists','player_threes','player_points_rebounds_assists','player_points_rebounds','player_points_assists','player_rebounds_assists'):line(f'{k} {n}, .97+, {m[7:]}',[r for r in Q if W(r)>=.97 and r['mk']==m and r['x']*1.87<=1.951])
print('LKN == FORM AND MATCHUP: how many points of chance they are really worth, next to what the app adds')
import numpy as np
def slope(Q,c):  # points the over beats the books' chance by for a full step of c
  G=collections.defaultdict(list);[G[r['g']].append((c(r),r['y']-r['f'])) for r in Q if c(r) is not None];v=list(G.values())
  def fit(z):
    a=np.array([p for q in z for p in q]);x=a[:,0]-a[:,0].mean();return (x*(a[:,1]-a[:,1].mean())).sum()/(x*x).sum()
  b=sorted(fit(rnd.choices(v,k=len(v))) for _ in range(300));return 100*fit(v),100*b[7],100*b[-8],sum(map(len,v))
ov={'season':[dict(r,ez=None if not r['rk'] else (31-2*r['rk'])/29) for r in R],'UD':[dict(r,ez=None if not r['rk'] else (31-2*r['rk'])/29) for r in X if r['f'] and r['n']>=3]}
for k,q in ov.items():
  for n,c,app in(('form, from 0 of 10 to 10 of 10',lambda r:r['h'],.04*.5373*100),('matchup, from average to softest',lambda r:r['ez'],.037*.5373*100)):
    for w,f_ in(('all',lambda r:True),('early',lambda r:not r['late']),('late',lambda r:r['late'])):
      a,lo,hi,nn_=slope([r for r in q if f_(r)],c);print(f'LKN {k} {n}, {w}: worth {a:+.2f} points [{lo:+.2f} {hi:+.2f}] on {nn_}, the app adds {app:+.2f}')
  for n,c in(('tough side only',lambda r:None if r['ez'] is None else min(0,r['ez'])),('soft side only',lambda r:None if r['ez'] is None else max(0,r['ez'])),('matchup, rebounds',lambda r:r['ez'] if r['mk']=='player_rebounds' else None),('matchup, everything else',lambda r:r['ez'] if r['mk']!='player_rebounds' else None)):
    a,lo,hi,nn_=slope(q,c);print(f'LKN {k} {n}: worth {a:+.2f} points [{lo:+.2f} {hi:+.2f}] on {nn_}')
print('LKN == THE BEST PICKS OF THE DAY with and without them, same days')
SC={'price only':(0,0),'form added':(.04,0),'matchup added':(0,.037),'both, as now':(.04,.037)}
for k,q in Z.items():
  for sd,sn in(('o','overs'),('u','unders'),('ou','both sides')):
    B=collections.defaultdict(list);[B[r['d'],r['b']].append(r) for r in q if r['s'] in sd and r['x']*1.87<=1.951];res={}
    for n,(fo,ma) in SC.items():
      res[n]={}
      for d,v in B.items():
        sg=lambda r:1 if r['s']=='o' else -1;T=[];sn_=set()
        for r in sorted(v,key=lambda r:-(W(r)+sg(r)*(fo*((r['h'] if r['h'] is not None else .5)-.5)+ma*r['ez']))):
          if r['p'] not in sn_:sn_.add(r['p']);T.append(r)
          if len(T)==10:break
        res[n][d]=(sum(r['y'] for r in T),len(T),sum(r['y']*1.861*r['x'] for r in T))
    base=res['price only']
    for n,v in res.items():
      N_=sum(a[1] for a in v.values());df=[(v[d][0]-base[d][0]) for d in v];DY=collections.defaultdict(float);[DY.__setitem__(d[0],DY[d[0]]+x) for d,x in zip(v,df)];z=list(DY.values());b=sorted(100*sum(rnd.choices(z,k=len(z)))/N_ for _ in range(400));print(f"LKN {k} best 10 a day, {sn}, {n}: hit {100*sum(a[0] for a in v.values())/N_:.1f} back {sum(a[2] for a in v.values())/N_:.2f} on {N_}, against price only {100*sum(df)/N_:+.2f} points [{b[10]:+.2f} {b[-11]:+.2f}]")
print('LKN == WHOLE BOARD, football shadow rules on NBA: 1 leg a game, 2 slips a player, chance x payout over 1, nothing over 1.95x')
S.core_=S.core
for k,q in Z.items():
  B=collections.defaultdict(list);[B[r['d'],r['b']].append(r) for r in q]
  B={a:v for a,v in B.items() if len({r['g'] for r in v})>=3}
  for sd,sn in(('u','unders'),('o','overs'),('ou','both')):
    for z in((3,4),(2,3,4)):
      S.SIDES=sd;S.SIZES=z;S.SCORE='risk';dy=collections.defaultdict(list);A_=[];exp=[]
      for (d,b),v in B.items():
        C,P=S.optimize(S.mark([dict(r) for r in v]));dy[d].append([(all(l['y'] for l in c),S.quoted(c),len(c)) for c in C]);A_+=C
      if not A_:print(f'LKN {k} board {sn} {z}: none');continue
      net=[st.mean(sum(w*m-1 for w,m,_ in c) for c in v) for v in dy.values()];sk=[st.mean(len(c) for c in v) for v in dy.values()];bk=lambda i:1+sum(net[j] for j in i)/max(1e-9,sum(sk[j] for j in i));bs=sorted(bk([rnd.randrange(len(net)) for _ in net]) for _ in range(1000));al=[c for v in dy.values() for c in v]
      print(f"LKN {k} board {sn} {z}: days {len(dy)}, with a slip {100*st.mean(a>0 for a in sk):.0f}%, slips a day {st.mean(sk):.1f}, won {100*st.mean(all(l['y'] for l in c) for c in A_):.1f}% expected {100*st.mean(S.prod(l['f'] for l in c) for c in A_):.1f}%, back {bk(range(len(net))):.2f} [{bs[25]:.2f} {bs[-26]:.2f}], no win {100*st.mean(not any(w for w,_,_ in c) for c in al):.0f}% of days, legs hit {100*sum(l['y'] for c in A_ for l in c)/sum(len(c) for c in A_):.1f}")
print("LKN == THE APP'S OWN NBA SLIPS so far")
SL,_=S.gethist();SL=[s for s in SL if s['sport']=='nba']
K=lambda n:'Best' if n<6 else 'Buzzer Beater' if n in(9,94,95) else 'Price + Hot' if 100<n<110 else 'Game + Players' if 200<n<210 else 'Shuffle' if 300<n<310 else 'other'
for g in('Best','Buzzer Beater','Price + Hot','Game + Players','Shuffle'):
  q=[s for s in SL if K(s['size'])==g];d=[s for s in q if s['res'] in('won','lost')];L=[l for s in d for l in s['legs'] if l.get('r') in('won','lost')]
  if q:print(f"LKN {g}: saved {len(q)}, graded {len(d)}, won {sum(s['res']=='won' for s in d)}, expected {sum(s['prob'] for s in d):.1f}, legs {len(L)} hit {100*st.mean(l['r']=='won' for l in L) if L else 0:.1f} said {100*st.mean(l['f'] for l in L) if L else 0:.1f}, legs that are unders {sum(l['s']=='u' for s in q for l in s['legs'])} of {sum(len(s['legs']) for s in q)}, slips with two from one game {sum(len({frozenset((l['t'],)) for l in s['legs']})<len(s['legs']) for s in q)}, legs with no price {sum(not l.get('x') for s in q for l in s['legs'])}")
M_=[s for s in SL if K(s['size'])!='Shuffle'];
for d in sorted({s['date'] for s in SL}):
  c=collections.Counter(l.get('pid') or l['p'] for s in M_ if s['date']==d for l in s['legs']);c2=collections.Counter(l.get('pid') or l['p'] for s in SL if s['date']==d for l in s['legs']);U={(l.get('pid'),l['mk'],l['l'],l['s']):l for s in M_ if s['date']==d for l in s['legs'] if l.get('x')};w=[l['f']*l['x']/.5373 for l in U.values()]
  print(f"LKN {d}: main slips {sum(s['date']==d for s in M_)}, one player on up to {max(c.values(),default=0)}, with shuffles {max(c2.values(),default=0)} of {sum(s['date']==d for s in SL)}; different legs {len(w)}, worth .97+ {sum(x>=.97 for x in w)}, 1.00+ {sum(x>=1 for x in w)}, 1.15+ {sum(x>=1.15 for x in w)}, middle {st.median(w) if w else 0:.3f}")
