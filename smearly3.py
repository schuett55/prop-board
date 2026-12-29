"""Small early lines exactly the way the app picks them (a sportsbook on the number, 45%+, worth .9+), by kind, price and quarter or half, and what the top six each day did. Second look, Dec 28, 2026. Underdog's own prices, totals only. python smearly3.py"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));exec(open(HERE+'/moves.py').read().split("print('Games',len(U)")[0])
import zipfile,io,csv,offs
from common import unlock
K=offs.load();OW_=collections.defaultdict(dict);TW=collections.defaultdict(dict)
for gid,g in S['g'].items():
  for b,mk,p,pt,o,u in g['r']:
    if '@' not in mk or o is None or pt is None:continue
    b=GR.get(b,b)
    if mk.endswith('+'):OW_[gid,key(p),mk[:-1],pt].setdefault(b,ip(o)*ONEWAY(b))
    elif b!='underdog' and u is not None and 1<=ip(o)+ip(u)<1.25:TW[gid,key(p),mk,pt].setdefault(b,ip(o)/(ip(o)+ip(u)))
for gid,R_ in K.items():
  for p,mk,b,seg in R_:
    if '@' in mk and seg:TW[gid,key(p),mk,seg[-1][1]].setdefault(GR.get(b,b),seg[-1][2])
NK=collections.defaultdict(dict)
for gid,g in U.items():
  for p,mk,_ in g['r']:
    for t in(TM.get(g['a'].split()[-1]),TM.get(g['h'].split()[-1])):
      w=WHO.get(('nfl',key(p),t))
      if w:NK[gid][w[0]]=key(p)
Z=[]
for x in EA:
  if 'td' in x['mk']:continue
  for s in 'ou':
    r=fin(x,s)
    if not r:continue
    k=(x['g'],NK[x['g']].get(x['p']),x['mk'],r['l']);h=dict(OW_.get(k,{}));t=TW.get(k,{});h.update(t);r.update(s=s,n=len(h),n2=len(t),F=None,hh=hh(x,r['l']))
    if h:q=st.median(h.values());r['F']=q if s=='o' else 1-q;r['w']=r['F']*r['dec']
    Z.append(r)

import re
SM=lambda r:not re.search('pass|completion|tackle|td|interc|sack',r['mk']) and r['l']<=(9.5 if 'yds' in r['mk'] or 'longest' in r['mk'] else 1.5)
O=[r for r in Z if r['s']=='o' and r['F'] and SM(r) and r['F']>=.45 and r['w']>=.9 and len(r['L'])>=4 and not(r['mk']=='player_rush_yds@q1' and r['l']==.5) and not(r['mk']=='player_reception_yds@h1' and r['rk'] and r['rk']>=25)]
uc=lambda r:r['mk']=='player_receptions@q1' and r['l']==.5 and len(r['L'])>=6 and st.median(r['L'])>=1 and r['dec']*BEV*1.87*.5373>0 and r['dec']>=1.695
q1=lambda r:r['mk'].endswith('@q1');ds=sorted({(r['d'],r['g']) for r in O});CT=ds[len(ds)//2][0]
def P(n,q):
  if len(q)<15:return print(f'  RB SM3 {n:56} few ({len(q)})')
  G=collections.defaultdict(list);[G[r['g']].append(r['y']*r['dec']*BEV) for r in q];v=list(G.values());b=sorted((lambda z:sum(map(sum,z))/sum(map(len,z)))(random.choices(v,k=len(v))) for _ in range(400));h=lambda e:(f"{st.mean(r['y']*r['dec']*BEV for r in e):.2f}" if len(e)>9 else '-')
  print(f"  RB SM3 {n:56} said {100*st.mean([r['F'] for r in q if r['F']] or [0]):.1f} hit {100*st.mean(r['y'] for r in q):.1f} needs {100*st.mean(1/(r['dec']*BEV) for r in q):.1f} back {st.mean(r['y']*r['dec']*BEV for r in q):.2f} [{b[20]:.2f} {b[-21]:.2f}] ({len(q)}) halves {h([r for r in q if r['d']<CT])} {h([r for r in q if r['d']>=CT])}")
print('  RB SM3 games',len({r['g'] for r in O}),'days',len({r['d'] for r in O}),'on the list',len(O))
P('the list as it is',O)
for per,f in(('1Q',q1),('1H',lambda r:not q1(r))):
  Q=[r for r in O if f(r)];P(per+' all',Q)
  for a,c in((.9,.95),(.95,1),(1,1.05),(1.05,9)):P(f'{per} worth {a} to {c}',[r for r in Q if a<=r['w']<c])
  for n in((1,1),(2,2),(3,99)):P(f'{per} {n[0]} to {n[1]} books',[r for r in Q if n[0]<=r['n']<=n[1]])
  for m in sorted({r['mk'] for r in Q}):
    P(f'{per} {m[7:]}',[r for r in Q if r['mk']==m]);P(f'{per} {m[7:]} worth 1+',[r for r in Q if r['mk']==m and r['w']>=1])
P('best kind (uc)',[r for r in O if uc(r)])
P('uc with no price floor at all',[r for r in Z if r['s']=='o' and uc(r)]);P('uc 1.7 to 1.95x',[r for r in Z if r['s']=='o' and uc(r) and r['dec']<1.95]);P('uc 1.95x+',[r for r in Z if r['s']=='o' and uc(r) and r['dec']>=1.95])
N=[r for r in O if q1(r) and not uc(r)];P('1Q, not uc',N)
P('1Q catches, not uc',[r for r in N if 'receptions@' in r['mk']]);P('1Q yards for a back, runs 1.5 to 9.5',[r for r in N if r['mk']=='player_rush_yds@q1' and r['pos']=='RB']);P('1Q rush yards, quarterback',[r for r in N if r['mk']=='player_rush_yds@q1' and r['pos']=='QB'])
P('1Q not uc, no catches, no QB runs',[r for r in N if 'receptions@' not in r['mk'] and not(r['mk']=='player_rush_yds@q1' and r['pos']=='QB')])
P('1Q not uc, worth 1+',[r for r in N if r['w']>=1])
def day(f,k,cap=6):
  o=[]
  for d in sorted({r['d'] for r in O}):
    seen=set();c=0
    for r in sorted((r for r in O if r['d']==d and f(r)),key=k):
      if r['p'] in seen:continue
      seen.add(r['p']);o.append(r);c+=1
      if c==cap:break
  return o
K=lambda r:(not uc(r),-r['w'])
P('SHOWN each day now (top 6)',day(lambda r:1,K));P('SHOWN 1Q only (top 6)',day(q1,K));P('SHOWN 1Q only, no other catches, no QB runs',day(lambda r:uc(r) or q1(r) and 'receptions@' not in r['mk'] and not(r['mk']=='player_rush_yds@q1' and r['pos']=='QB'),K));P('SHOWN uc + 1Q worth 1+',day(lambda r:uc(r) or q1(r) and r['w']>=1,K));P('SHOWN best kind only',day(uc,K))
c=collections.Counter(r['d'] for r in O if uc(r));print('  RB SM3 days with one of the best kind',len(c),'of',len({r['d'] for r in Z}),'typical day',st.median(c.values()) if c else 0)

A=[r for r in Z if r['s']=='o' and uc(r)];on=lambda r:r['F'] and r['F']>=.45 and r['w']>=.9
P('uc on the list now',[r for r in A if on(r)]);P('uc left out, all',[r for r in A if not on(r)]);P('uc left out, has a book',[r for r in A if r['F'] and not on(r)]);P('uc left out, no book',[r for r in A if not r['F']])
P('uc left out, chance under 45',[r for r in A if r['F'] and r['F']<.45]);P('uc left out, chance 45+, worth under .9',[r for r in A if r['F'] and r['F']>=.45 and r['w']<.9]);P('uc with a book, worth under .8',[r for r in A if r['F'] and r['w']<.8]);P('uc with a book, paying over 2.35x',[r for r in A if r['F'] and r['dec']>2.35]);P('uc with a book, all',[r for r in A if r['F']])
G1=lambda r:uc(r) or q1(r) and 'receptions@' not in r['mk'] and not(r['mk']=='player_rush_yds@q1' and r['pos']=='QB')
def day2(cap):
  o=[]
  for d in sorted({r['d'] for r in Z}):
    seen=set();c=0
    for r in sorted([r for r in O if r['d']==d and G1(r)]+[r for r in A if r['d']==d and r['F'] and r not in O],key=lambda r:(not uc(r),-r['w'])):
      if r['p'] in seen:continue
      seen.add(r['p']);o.append(r);c+=1
      if c==cap:break
  return o
for c in(3,6,8):P(f'NEW LIST every uc with a book + the rest, top {c}',day2(c))
q=day2(6);P('  its uc part',[r for r in q if uc(r)]);P('  its other part',[r for r in q if not uc(r)]);print('  RB SM3 new list days',len({r['d'] for r in q}),'players uc',len({r['p'] for r in A if r['F']}))

E1=lambda r:q1(r) and not uc(r) and 'receptions@' not in r['mk'] and not(r['mk']=='player_rush_yds@q1' and r['pos']=='QB')
def rk_(f,k):  # his place on the day's list, one bet a player
  o=[]
  for d in sorted({r['d'] for r in O}):
    seen=set();c=0
    for r in sorted((r for r in O if r['d']==d and f(r)),key=k):
      if r['p'] in seen:continue
      seen.add(r['p']);c+=1;o.append((c,r))
  return o
q=rk_(uc,lambda r:-r['w'])
for a,c in((1,3),(1,6),(7,99),(1,99)):P(f'SPOTS best kind, places {a} to {c}',[r for i,r in q if a<=i<=c])
print('  RB SM3 best kind a day',sorted(collections.Counter(r['d'] for _,r in q).values()))
up={(r['d'],r['p']) for _,r in q}
for n,k in(('price',lambda r:-r['w']),('chance',lambda r:-r['F']),('runs first, then price',lambda r:('rush' not in r['mk'],-r['w']))):
  e=rk_(lambda r:E1(r) and (r['d'],r['p']) not in up,k)
  for a,c in((1,3),(4,6),(7,10),(11,99),(1,6),(1,10),(1,99)):P(f'SPOTS about even by {n}, places {a} to {c}',[r for i,r in e if a<=i<=c])
print('  RB SM3 about even a day',sorted(collections.Counter(r['d'] for _,r in e).values()))
