"""The two proposed rules on the whole season. We have no Underdog prices before Nov 26, so each sportsbook takes its turn as the stand-in: its closing price, judged by 3+ other books. Prints totals only."""
import os,re
HERE=os.path.dirname(os.path.abspath(__file__));exec(open(HERE+'/study.py').read().split('print(f"Games used')[0])
eng=open(HERE+'/engine.py').read();exec(eng[eng.index('def moved('):eng.index('OPP={}')])
dc=lambda a:1+(a/100 if a>0 else 100/-a);NEW_='2026-11-26';Q=[]
RU={'player_rush_yds','player_rush_attempts','player_rush_longest'};STAND=('fanduel','draftkings','betmgm','betrivers','fanatics','bovada','hardrock','thescorebet','betonlineag','novig','pinnacle')
for gid,g in S['g'].items():
  t0=pd.Timestamp(g['t']);date=t0.tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')];N=collections.defaultdict(lambda:collections.defaultdict(dict));PR={}
  if not A or not H:continue
  for b,mk,p,pt,o,u in g['r']:
    if mk.endswith('+') or '@' in mk or mk in('spreads','totals') or 'td' in mk or 'sacks' in mk or o is None or u is None or pt is None or not pt%1 or not 1<=ip(o)+ip(u)<1.2:continue
    b=GR.get(b,b)
    if b not in N[key(p),mk][pt]:N[key(p),mk][pt][b]=ip(o)/(ip(o)+ip(u));PR[key(p),mk,pt,b]=dc(o)
  for (k,mk),L_ in N.items():
    w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
    if not w or date not in PLAY.get(('nfl',w[0]),{}):continue
    pid=w[0];pl=PLAY['nfl',pid];V=STAT.get(('nfl',mk,pid),{});a=V.get(date,0);rk=None;L=[V.get(z,0) for z in sorted(pl) if z<date][-10:]
    main={}
    for pt,v in L_.items():
      for b,q in v.items():
        if b not in main or abs(q-.5)<abs(main[b][1]-.5):main[b]=(pt,q)
    rk=rank(mk,w[1],pl[date][0],date)
    for b in STAND:
      if b not in main:continue
      pt=main[b][0];O_={z:{c:q for c,q in v.items() if c!=b} for z,v in L_.items()};h=dict(O_.get(pt,{}));h.update(moved('nfl',mk,pt,O_,h))
      if len(h)<3:continue
      f=st.median(h.values());dec=PR[k,mk,pt,b];hh=sum(z>pt for z in L)/len(L) if len(L)>=5 else None;v=f*dec-(.07 if (mk in RU and rk and rk>=25) or (mk=='player_reception_yds' and hh is not None and hh<=.3) else 0)
      Q.append(dict(g=gid,b=b,p=pid,mk=mk,d=date,dec=dec,f=f,v=v,y=int(a>pt),new=date>=NEW_,hh=hh))
def sv(n,q,least=40):
  if len(q)<least:print(f'{n:44} n {len(q):5} too few');return
  G=collections.defaultdict(list);[G[r['g']].append(r['y']*r['dec']) for r in q];v=[(sum(z),len(z)) for z in G.values()];bs=sorted((lambda s:sum(z for z,_ in s)/sum(c for _,c in s))(random.choices(v,k=len(v))) for _ in range(400))
  P=lambda z:f"hit {100*st.mean(r['y'] for r in z):4.1f} needs {100*st.mean(1/r['dec'] for r in z):4.1f} back {st.mean(r['y']*r['dec'] for r in z):.2f} ({len(z)})" if len(z)>=least else f'too few ({len(z)})'
  print(f"{n:44} {P(q)} [{bs[10]:.2f} to {bs[-11]:.2f}] bets {len({(r['g'],r['p'],r['mk']) for r in q})} | Sep 9 to Nov 25: {P([r for r in q if not r['new']])} | since: {P([r for r in q if r['new']])}")
print('SEASON',len({r['g'] for r in Q}),'games,',len({r['g'] for r in Q if not r['new']}),'before Nov 26. Overs',len(Q),'different bets',len({(r['g'],r['p'],r['mk']) for r in Q}),'stand-ins',collections.Counter(r['b'] for r in Q))
print('\n1 BY PRICE');BX=((1.2,1.6),(1.6,1.75),(1.75,1.85),(1.85,1.95),(1.95,2.1),(2.1,2.3),(2.3,2.6),(2.6,9),(2.1,9))
for a,b in BX:sv(f'{a} to {b}x',[r for r in Q if a<=r['dec']<b])
print('\n2 BY PRICE, only good ones (worth .95+)')
for a,b in BX:sv(f'{a} to {b}x',[r for r in Q if a<=r['dec']<b and r['v']>=.95])
print('\n3 OVER 2.1x, each stand-in')
for b in STAND:sv(b,[r for r in Q if r['b']==b and r['dec']>=2.1],25)
print('\n4 OVER 2.1x by bet type')
for m in sorted({r['mk'] for r in Q}):sv(T(m),[r for r in Q if r['mk']==m and r['dec']>=2.1],40)
def top(c,per):
  D=collections.defaultdict(list);o=[];[D[r['d'],r['b']].append(r) for r in Q]
  for q in D.values():
    n=max(3,round(per*len({r['g'] for r in q})));seen=set()
    for r in sorted((r for r in q if c(r)),key=lambda r:-r['v']):
      if r['p'] in seen:continue
      seen.add(r['p']);o.append(r)
      if len(seen)==n:break
  return o
print('\n5 THE BEST FEW A DAY, the way the app picks')
for per in(1,2,4):
  for n,c in(('as now',lambda r:1),('nothing over 2.3x',lambda r:r['dec']<2.3),('nothing over 2.1x',lambda r:r['dec']<2.1),('nothing over 1.95x',lambda r:r['dec']<1.95)):sv(f'best {per} a game, {n}',top(c,per))
print('\n6 HAIL MARY RANGE, other books say 40 to 50%');HM=[r for r in Q if .4<=r['f']<=.5]
for lo,hi in((0,.9),(.9,.93),(.93,.96),(.96,9),(.9,9)):sv(f'worth {lo} to {hi}',[r for r in HM if lo<=r['v']<hi])
print('   without our two known bad overs')
for lo,hi in((0,.9),(.9,9)):sv(f'worth {lo} to {hi}',[r for r in HM if lo<=r['f']*r['dec']<hi and r['v']==r['f']*r['dec']])
print('\n7 HOT (6+ of 10), worth .93+');HT=[r for r in Q if r['hh'] is not None and r['hh']>=.6 and r['v']>=.93]
for a,b in((1.2,1.7),(1.7,2.1),(2.1,9)):sv(f'{a} to {b}x',[r for r in HT if a<=r['dec']<b])
