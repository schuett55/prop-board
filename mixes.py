"""Overs only, mixing prices in one slip. Do safer, lower paying picks do better, and 5-leg slips built from them? The owner's question, Dec 26, 2026. Underdog's own last number and price before each game, plus the sportsbooks' closing chance over the season. Slips are drawn at random from games on the same day, one pick per player and per game. Prints totals only."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'moves.py')).read().split("print('Games',len(U)")[0])
Z=[]
for x in X:
  for s in 'ou':
    r=fin(x,s)
    if not r:continue
    L=x['L'];r['s']=s;r['hh']=None if len(L)<5 else sum((z>r['l'])==(s=='o') for z in L)/len(L);b=[q for pt,q in x['bk'] if pt==r['l']];r['bf']=None if len(b)<2 else (lambda q:q if s=='o' else 1-q)(st.median(b));Z.append(r)
early=lambda r:'@' in r['mk'];TDS=lambda r:'td' in r['mk'] and 'pass' not in r['mk'];o=lambda r:r['s']=='o'

import math
catchy={'player_receptions@q1'}
O=[r for r in Z if o(r) and 'first' not in r['mk']];B4=(('1.4 to 1.7x',1.4,1.7),('1.7 to 1.85x',1.7,1.85),('1.85 to 1.95x',1.85,1.95),('1.95 to 2.2x',1.95,2.2),('2.2 to 2.6x',2.2,2.6),('2.6 to 3.2x',2.6,3.2))
print('Games',len({r['g'] for r in Z}),'overs',len(O))
bg=lambda r:r['bf'] is not None and r['bf']*r['dec']*BEV
print('\nOVERS BY TYPE AND PRICE')
for m in sorted({r['mk'] for r in O}):
  for n,a,b in B4:sv(f'  {LB(m)} {n}',[r for r in O if r['mk']==m and a<=r['dec']<b],40)
print('\nOVERS BY PRICE AND WHY')
WH=(('all',lambda r:1),('hit in 7+ of 10',lambda r:r['hh'] is not None and r['hh']>=.7),('hit in 5 or 6 of 10',lambda r:r['hh'] is not None and .45<=r['hh']<.7),('hit in under 5 of 10',lambda r:r['hh'] is not None and r['hh']<.45),('last 10 beat the price by 10+ points',lambda r:r['hh'] is not None and r['hh']>=1/(r['dec']*BEV)+.1),('last 10 short of it by 10+',lambda r:r['hh'] is not None and r['hh']<=1/(r['dec']*BEV)-.1),('books agree, 2+ on the number, worth .95+',lambda r:bg(r) and bg(r)>=.95),('books say worth under .9',lambda r:bg(r) and bg(r)<.9),('tough matchup',lambda r:r['mt']<0),('soft matchup',lambda r:r['mt']>0),('RB',lambda r:r['pos']=='RB'),('WR',lambda r:r['pos']=='WR'),('TE',lambda r:r['pos']=='TE'),('QB',lambda r:r['pos']=='QB'))
for n,a,b in B4:
  for w,c in WH:sv(f'  {n}, {w}',[r for r in O if a<=r['dec']<b and c(r)],40)
# what the app already says to skip or like
RU={'player_rush_yds','player_rush_attempts','player_rush_longest'}
def skip(r):
  m=r['mk'];return (m in RU and r['mt']<0) or (m=='player_reception_yds' and r['hh'] is not None and r['hh']<=.3) or 'sacks' in m or m in('player_rush_attempts','player_reception_yds@h1','player_pass_yds@q1') or (m=='player_rush_yds@q1' and r['l']==.5)
mid=lambda r:r['mk']=='player_receptions@q1' and r['l']==.5 and len(r['L'])>=5 and st.median(r['L'])>=1
print('\nWITH AND WITHOUT THE OVERS WE SKIP')
for n,a,b in B4:sv(f'  {n}, kept',[r for r in O if a<=r['dec']<b and not skip(r)]);sv(f'  {n}, skipped',[r for r in O if a<=r['dec']<b and skip(r)])
sv('  1Q catch, usually has one, under 1.7x',[r for r in O if mid(r) and r['dec']<1.7],20);sv('  1Q catch, usually has one, 1.7x+',[r for r in O if mid(r) and r['dec']>=1.7],20)
BYD=collections.defaultdict(list);[BYD[r['d']].append(r) for r in O]
F={2:(3.5,0,0),3:(6.5,3.25,1.09),4:(12,6,1.4),5:(20,10,2.5)}
def mix(n,parts,c,N=20000):  # parts: price ranges, one leg each; different games
  P={d:[[r for r in q if a<=r['dec']<b and c(r)] for a,b in parts] for d,q in BYD.items()};k=len(parts);D=[d for d,v in P.items() if all(v) and len({r['g'] for q in v for r in q})>=k+1];T=collections.defaultdict(lambda:[0,0,0,0,0])
  if not D:print(f'  {n:50} not enough');return
  W=[len({r['g'] for q in P[d] for r in q}) for d in D];sz=F[k]
  for d in random.choices(D,W,k=N):
    q=[];g=set()
    for v in P[d]:
      for _ in range(12):
        r=random.choice(v)
        if r['g'] not in g:q.append(r);g.add(r['g']);break
    if len(q)<k:continue
    w=sum(r['y'] for r in q);f=math.prod(r['dec']/1.87 for r in q);t=T[d>=CUT];t[0]+=1;t[1]+=w==k;t[2]+=sz[0]*f*(w==k);t[3]+=sz[0]*f;t[4]+=sz[1]*f if w==k else sz[2]*math.prod(min(1,r['dec']/1.87) for r in q if r['y']) if w==k-1 else 0
  t=[sum(z) for z in zip(*T.values())];e=[f"{v[2]/v[0]:.2f}" for _,v in sorted(T.items())]
  print(f'  {n:50} {len(D)} days, hits {100*t[1]/t[0]:4.1f}% pays about {t[3]/t[0]:5.1f}x back per $1 {t[2]/t[0]:.2f} (halves {" and ".join(e)}) Flex {t[4]/t[0]:.2f}')
S_,N_,M_,L_=(1.4,1.7),(1.8,1.95),(1.95,2.2),(2.2,2.6)
RE=(('5 normal',[N_]*5),('3 safe, 1 normal, 1 at 2.2 to 2.6x',[S_]*3+[N_,L_]),('2 safe, 2 normal, 1 at 2.2 to 2.6x',[S_]*2+[N_]*2+[L_]),('3 safe, 2 at 1.95 to 2.2x',[S_]*3+[M_]*2),('2 safe, 3 at 1.95 to 2.2x',[S_]*2+[M_]*3),('5 safe',[S_]*5),('5 at 1.95 to 2.2x',[M_]*5),('3 legs: 1 safe, 1 normal, 1 at 2.2 to 2.6x',[S_,N_,L_]),('3 legs: 2 safe, 1 at 1.95 to 2.2x',[S_,S_,M_]),('3 legs: 2 safe, 1 at 2.2 to 2.6x',[S_,S_,L_]),('3 legs: normal',[N_]*3),('4 legs: 2 safe, 2 at 1.95 to 2.2x',[S_,S_,M_,M_]),('4 legs: normal',[N_]*4))
for lab,c in(('any over',lambda r:1),('leaving out the overs we skip',lambda r:not skip(r)),('full game only, leaving out the overs we skip',lambda r:not skip(r) and not early(r))):
  print('\nMIXED SLIPS, overs only, '+lab)
  for n,p in RE:mix(n,p,c)
