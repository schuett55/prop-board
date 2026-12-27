"""Every mix of prices, overs only, 2 to 5 legs. Do safer, lower paying picks do better, and 5-leg slips built from them? The owner's question, Dec 26, 2026. Underdog's own last number and price before each game, plus the sportsbooks' closing chance over the season. Slips are drawn at random from games on the same day, one pick per player and per game. Prints totals only."""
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

import itertools
BN=((1.2,1.45),(1.45,1.6),(1.6,1.75),(1.75,1.85),(1.85,1.95),(1.95,2.1),(2.1,2.3),(2.3,2.6),(2.6,3.2),(3.2,4.5));nm=lambda b:f'{b[0]}-{b[1]}';F={2:3.5,3:6.5,4:12,5:20}
def stats(Q):  # hit rate, money back on one leg (feed multiplier times hit), usual price
  return st.mean(r['y'] for r in Q),st.mean(r['y']*r['dec']/1.87 for r in Q),st.mean(r['dec'] for r in Q)
H={h:{b:[r for r in O if b[0]<=r['dec']<b[1] and (h=='all' or (r['d']>=CUT)==(h=='late'))] for b in BN} for h in('all','early','late')}
for b in BN:sv('one leg paying '+nm(b),H['all'][b],25)
S3={h:{b:stats(q) for b,q in v.items() if len(q)>=25} for h,v in H.items()};BB=[b for b in BN if all(b in S3[h] for h in S3)]
back=lambda c,h:F[len(c)]*math.prod(S3[h][b][1] for b in c)
def line(c):return f"{' + '.join(nm(b) for b in c):50} hits {100*math.prod(S3['all'][b][0] for b in c):5.1f}% pays about {F[len(c)]*math.prod(S3['all'][b][2]/1.87 for b in c):6.1f}x back {back(c,'all'):.2f} (halves {back(c,'early'):.2f} and {back(c,'late'):.2f})"
tot=0
for k in(3,4,5):
  C=list(itertools.combinations_with_replacement(BB,k));tot+=len(C);R_=sorted(C,key=lambda c:-back(c,'all'));N=((1.85,1.95),)*k
  print(f'\n{k} LEGS, {len(C)} mixes. Over 1.00: {sum(back(c,"all")>1 for c in C)}, in both halves {sum(min(back(c,"early"),back(c,"late"))>1 for c in C)}. All normal is number {R_.index(N)+1}:');print('  ',line(N));print('  best')
  for c in R_[:8]:print('  ',line(c))
  print('  best with at least one leg at 1.95 or more and one under 1.75')
  for c in [c for c in R_ if any(b[0]>=1.95 for b in c) and any(b[1]<=1.75 for b in c)][:5]:print('  ',line(c))
  print('  worst');print('  ',line(R_[-1]))
  E_=sorted(C,key=lambda c:-back(c,'early'))[:max(5,len(C)//10)];print(f"  the best tenth in the first half of the month gave back {st.mean(back(c,'early') for c in E_):.2f}, then {st.mean(back(c,'late') for c in E_):.2f}; every mix {st.mean(back(c,'early') for c in C):.2f}, then {st.mean(back(c,'late') for c in C):.2f}")
print('mixes tried',tot)
# the same with 2+ sportsbooks agreeing
print('\nONE LEG, 2+ sportsbooks on the number and worth .95+')
bg=lambda r:r['bf'] is not None and r['bf']*r['dec']*BEV
for b in BN:sv('  '+nm(b),[r for r in H['all'][b] if bg(r) and bg(r)>=.95],25)
