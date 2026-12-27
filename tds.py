"""Touchdown legs for the Hail Mary, by price and by how often he scores. Do safer, lower paying picks do better, and 5-leg slips built from them? The owner's question, Dec 26, 2026. Underdog's own last number and price before each game, plus the sportsbooks' closing chance over the season. Slips are drawn at random from games on the same day, one pick per player and per game. Prints totals only."""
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

TD_=[r for r in O if 'anytime' in r['mk']];sc4=lambda r:r['hh'] is not None and sum(z>0 for z in r['L'])>=4;sc3=lambda r:sum(z>0 for z in r['L'])==3;sc2=lambda r:sum(z>0 for z in r['L'])<=2
for a,b in((2,3.2),(2,2.6),(2.6,3.2),(1.95,3),(3.2,4)):
  q=[r for r in TD_ if a<=r['dec']<b]
  for n,c in(('all',lambda r:1),('scored in 4+ of 10',sc4),('scored in 3',sc3),('scored in 2 or fewer',sc2),('RB',lambda r:r['pos']=='RB'),('WR or TE',lambda r:r['pos'] in('WR','TE')),('QB',lambda r:r['pos']=='QB')):sv(f'TD {a} to {b}x, {n}',[r for r in q if c(r)],15)
g=collections.Counter(r['g'] for r in TD_ if 2<=r['dec']<3.2 and sc4(r));print('TD a game with one that scored in 4+',len(g),'average',sum(g.values())/63)
