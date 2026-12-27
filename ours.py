"""Would the app's own slips do better leaning on prices away from 1.87x? Overs with 3+ books, scored like the app does. Do safer, lower paying picks do better, and 5-leg slips built from them? The owner's question, Dec 26, 2026. Underdog's own last number and price before each game, plus the sportsbooks' closing chance over the season. Slips are drawn at random from games on the same day, one pick per player and per game. Prints totals only."""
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

MVK={'player_rush_yds':1.5,'player_rush_attempts':2.25,'player_pass_attempts':3.75,'player_pass_completions':3,'player_pass_yds':4,'player_reception_yds':1,'player_receptions':2.75,'player_rush_reception_yds':.75,'player_reception_longest':.75,'player_points_rebounds':2.5,'player_points_rebounds_assists':3,'player_points_assists':2.5,'player_assists':2.25,'player_rebounds':2.25,'player_points':1.75,'player_threes':2.25,'player_rebounds_assists':3.25}
def moved(sp,m,pt,N,have):  # N: number -> {book: chance}. Each book not in have gives its chance moved from its closest number; numbers too far off are skipped
  C={};lt=lambda x:math.log(x+.5);k=MVK.get(m,1.5) if sp=='nfl' else MVK.get(m,2.25)
  for l,v in N.items():
    d=abs(lt(l)-lt(pt)) if l>0 else 9
    if d<=.45:
      for b,q in v.items():
        if b not in have and .03<q<.97 and (b not in C or (d,abs(q-.5))<C[b][0]):C[b]=((d,abs(q-.5)),l,q)
  return {b:1/(1+math.exp(k*(lt(pt)-lt(l))-math.log(q/(1-q)))) for b,(_,l,q) in C.items()}

RU={'player_rush_yds','player_rush_attempts','player_rush_longest'}
skip=lambda r:(r['mk'] in RU and r['mt']<0) or (r['mk']=='player_reception_yds' and r['hh'] is not None and r['hh']<=.3)
VL=[]
for r in O:
  if early(r) or 'td' in r['mk'] or 'sacks' in r['mk']:continue
  N=collections.defaultdict(dict)
  for i,(pt,q) in enumerate(r['bk']):N[pt][i]=q
  h=dict(N.get(r['l'],{}));h.update(moved('nfl',r['mk'],r['l'],N,h))
  if len(h)<3:continue
  F_=st.median(h.values());v=F_*r['dec']*BEV
  if skip(r):v-=.07
  VL.append(dict(r,F=F_,v=v))
print('Full game overs with 3+ books',len(VL))
print('\nBY PRICE, what the books say it is worth');
BX=((1.2,1.6),(1.6,1.85),(1.85,1.95),(1.95,2.1),(2.1,2.6),(2.6,5))
for a,b in BX:
  for lo,hi in((0,.9),(.9,.95),(.95,1),(1,9)):sv(f'  {a} to {b}x, worth {lo} to {hi}',[r for r in VL if a<=r['dec']<b and lo<=r['v']<hi],25)
good=lambda r:1.6<=r['dec']<1.85 or 1.95<=r['dec']<2.1
D_=collections.defaultdict(list);[D_[r['d']].append(r) for r in VL]
def top(c,b,per):  # the best few a day for each game played, one bet per player
  o=[]
  for d,q in D_.items():
    n=max(3,round(per*len({r['g'] for r in q})));seen=set()
    for r in sorted((r for r in q if c(r)),key=lambda r:-(r['v']+b(r))):
      if r['p'] in seen:continue
      seen.add(r['p']);o.append(r)
      if len(seen)==n:break
  return o
RU_=(('as the app does now',lambda r:1,lambda r:0),('.02 extra for 1.6-1.85 and 1.95-2.1x',lambda r:1,lambda r:.02*good(r)),('.04 extra',lambda r:1,lambda r:.04*good(r)),('.08 extra',lambda r:1,lambda r:.08*good(r)),('only those prices',good,lambda r:0),('only 1.85-1.95x',lambda r:1.85<=r['dec']<1.95,lambda r:0),('nothing over 2.6x',lambda r:r['dec']<2.6,lambda r:0),('nothing over 2.1x',lambda r:r['dec']<2.1,lambda r:0),('nothing over 1.95x',lambda r:r['dec']<1.95,lambda r:0),('nothing over 2x',lambda r:r['dec']<2,lambda r:0),('no hot ones under 1.7x',lambda r:not(r['dec']<1.7 and (r['hh'] or 0)>=.7),lambda r:0))
for per in(1,2,4):
  print(f'\nTHE BEST {per} A GAME EACH DAY')
  for n,c,b in RU_:sv('  '+n,top(c,b,per),20)
print('\nPRICE + HOT: worth .93+ and over in 6+ of 10')
HT=[r for r in VL if r['v']>=.93 and r['hh'] is not None and r['hh']>=.6]
sv('  all',HT,20);sv('  under 1.7x',[r for r in HT if r['dec']<1.7],15);sv('  1.7x and up',[r for r in HT if r['dec']>=1.7],20);sv('  1.6-1.85 and 1.95-2.1x',[r for r in HT if good(r)],20);sv('  1.85-1.95x',[r for r in HT if 1.85<=r['dec']<1.95],20)
print('\nHAIL MARY RANGE: 40 to 50% by the books, Underdog price')
HM=[r for r in VL if .4<=r['F']<=.5]
sv('  all',HM,20)
for a,b in((1.7,1.95),(1.95,2.1),(2.1,2.3),(2.3,2.6),(2.6,9)):sv(f'  {a} to {b}x',[r for r in HM if a<=r['dec']<b],15)
for lo,hi in((0,.9),(.9,.95),(.95,9)):sv(f'  worth {lo} to {hi}',[r for r in HM if lo<=r['v']<hi],20)
TD_=[r for r in O if 'anytime' in r['mk']]
for a,b in((1.6,2),(2,2.6),(2.6,3.2)):sv(f'  touchdowns {a} to {b}x',[r for r in TD_ if a<=r['dec']<b],20)
