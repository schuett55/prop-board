"""Locks from anything, not only unders (his ask, Dec 28, 2026, 9:07 PM): two team bets that pay about double, on every NFL closing moneyline, spread and total since 2010. Underdog pays about .961 / the fair chance on a team bet (GPAY, checked on his phone). python lockteam.py GAMES.CSV"""
import sys,pandas as pd,collections,statistics as st,random,itertools
rnd=random.Random(4);g=pd.read_csv(sys.argv[1],low_memory=False);g=g[(g.season>=2010)&g.home_score.notna()&g.home_moneyline.notna()&g.away_moneyline.notna()]
ip=lambda a:100/(a+100) if a>0 else -a/(-a+100)
D=collections.defaultdict(list);W=.961
for r in g.itertuples():
  def add(k,f,y,**z):D[r.gameday].append(dict(g=r.game_id,s=r.season,k=k,f=f,x=W/f,y=y,**z))
  a,h=ip(r.away_moneyline),ip(r.home_moneyline);m=r.home_score-r.away_score;t=r.home_score+r.away_score
  if m!=0:add('ml',h/(a+h),int(m>0),home=1,sp=r.spread_line);add('ml',a/(a+h),int(m<0),home=0,sp=-r.spread_line)
  if r.home_spread_odds==r.home_spread_odds and r.away_spread_odds==r.away_spread_odds and m!=r.spread_line:
    a,h=ip(r.away_spread_odds),ip(r.home_spread_odds);add('spread',h/(a+h),int(m>r.spread_line),home=1,sp=r.spread_line);add('spread',a/(a+h),int(m<r.spread_line),home=0,sp=-r.spread_line)
  if r.over_odds==r.over_odds and r.under_odds==r.under_odds and t!=r.total_line:
    a,h=ip(r.over_odds),ip(r.under_odds);add('over',a/(a+h),int(t>r.total_line),home=0,sp=0);add('under',h/(a+h),int(t<r.total_line),home=0,sp=0)
A=[r for v in D.values() for r in v]
era=(('2010-15',2010,2015),('2016-20',2016,2020),('2021-23',2021,2023),('2024-26',2024,2026))
def ci(v):b=sorted(st.mean(rnd.choices(v,k=len(v))) for _ in range(400));return f'[{b[20]:.2f} {b[-21]:.2f}]'
def leg(n,c):
  q=[r for r in A if c(r)]
  if len(q)<60:return
  print(f"LEG {n:34} {len(q):5} said {100*st.mean(r['f'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f} back {st.mean(r['y']*r['x'] for r in q):.2f} {ci([r['y']*r['x'] for r in q])} | "+' '.join(f"{e} {st.mean(r['y']*r['x'] for r in z):.2f} ({len(z)})" for e,a,b in era for z in [[r for r in q if a<=r['s']<=b]] if len(z)>9))
M=lambda r:r['k']=='ml'
for a,b in((.5,.55),(.55,.6),(.6,.65),(.65,.7),(.7,.75),(.75,.8),(.8,.95)):leg(f'moneyline {a} to {b}',lambda r:M(r) and a<=r['f']<b)
for a,b in((.6,.75),):
  leg('home favorites 60 to 75',lambda r:M(r) and a<=r['f']<b and r['home']);leg('road favorites 60 to 75',lambda r:M(r) and a<=r['f']<b and not r['home'])
leg('moneyline dogs 35 to 50',lambda r:M(r) and .35<=r['f']<.5);leg('spread, favorite',lambda r:r['k']=='spread' and r['sp']>0);leg('spread, dog',lambda r:r['k']=='spread' and r['sp']<0);leg('over',lambda r:r['k']=='over');leg('under',lambda r:r['k']=='under')
def two(n,c,lo=1.8,hi=2.2,z=2,mode='likely'):
  P=[];days=0
  for d,v in sorted(D.items()):
    if len({r['g'] for r in v})<2:continue
    days+=1;L=sorted((r for r in v if c(r) and r['x']>1.1),key=lambda r:-r['f'])[:40];b=None
    for C in itertools.combinations(L,z):
      if len({r['g'] for r in C})<z:continue
      x=f=1
      for r in C:x*=r['x'];f*=r['f']
      if lo<=x<=hi:
        s=f if mode=='likely' else -abs(x-2)
        if b is None or s>b[0]+1e-9:b=(s,x,f,int(all(r['y'] for r in C)),C[0]['s'])
    if b:P.append(b)
  w=[p[1]*p[3] for p in P];print(f"TWO {n:34} {len(P)} of {days} days won {100*st.mean(p[3] for p in P):.1f} said {100*st.mean(p[2] for p in P):.1f} pays {st.mean(p[1] for p in P):.2f} back {st.mean(w):.2f} {ci(w)} | "+' '.join(f"{e} {st.mean(p[1]*p[3] for p in q):.2f} ({len(q)})" for e,a,b in era for q in [[p for p in P if a<=p[4]<=b]] if q))
two('two favorites to win',M);two('two favorites, closest to 2x',M,mode='mid');two('two home favorites',lambda r:M(r) and r['home']);two('two road favorites',lambda r:M(r) and not r['home'])
two('two favorites, 2.0 to 2.4',M,2.0,2.4);two('three favorites',M,1.8,2.2,3);two('anything team',lambda r:True);two('a big favorite and any side',lambda r:True,2.2,2.8)
for z in(2,3,4):
  for lo,hi in((2.8,3.5),(3.5,5)):
    try:two(f'{z} favorites, {lo} to {hi}x',M,lo,hi,z)
    except Exception:print(z,lo,'none')
print('RECENT, two favorites to win');
for d,v in sorted(D.items())[-14:]:
  L=sorted((r for r in v if M(r) and r['f']>.5),key=lambda r:-r['f']);b=None
  for a,c in itertools.combinations(L,2):
    if a['g']!=c['g'] and 1.8<=a['x']*c['x']<=2.2 and (b is None or a['f']*c['f']>b[0]):b=(a['f']*c['f'],a,c)
  if b:print(d,[(r['g'],'home' if r['home'] else 'road',round(r['f'],2),'won' if r['y'] else 'lost') for r in b[1:]],round(b[1]['x']*b[2]['x'],2))
  else:print(d,'games',len({r['g'] for r in v}),'no pair')
