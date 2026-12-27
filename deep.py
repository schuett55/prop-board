"""The app's whole slips rebuilt for every game day of the season, and what kind of legs did well. We have no Underdog prices before Nov 26, so each sportsbook takes its turn as the stand-in: its closing price, judged by 3+ other books. Prints totals only."""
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
    if b not in N[key(p),mk][pt]:N[key(p),mk][pt][b]=ip(o)/(ip(o)+ip(u));PR[key(p),mk,pt,b]=(dc(o),dc(u))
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
      f=st.median(h.values());hh=sum(z>pt for z in L)/len(L) if len(L)>=5 else None;tough=mk in RU and bool(rk) and rk>=25;cold=mk=='player_reception_yds' and hh is not None and hh<=.3;c3=cold and any(z>pt for z in L[-3:]);q_=sorted(h.values());n_=len(h);sp_=q_[-1]-q_[0]
      for sd in 'ou':
        F_=f if sd=='o' else 1-f;dec=PR[k,mk,pt,b][sd=='u'];k_=1 if sd=='o' else -1
        v=F_*dec-(.07*k_ if tough else .07*k_ if c3 or cold and sd=='o' else 0)
        Q.append(dict(g=gid,b=b,p=pid,mk=mk,d=date,s=sd,dec=dec,f=F_,v=v,raw=F_*dec,y=int((a>pt)==(sd=='o')),new=date>=NEW_,hh=hh,l=pt,pos=w[1],t=A if pl[date][0]==H else H,rk=rk,ru=tough,cu=c3,n=n_,sp=sp_,ap=tough or c3))

import math
PASS={'player_pass_yds','player_pass_attempts','player_pass_completions','player_longest_completion','player_pass_rush_yds'};CAT={'player_receptions','player_reception_yds','player_reception_longest'}
tied=lambda a,b:a['t']==b['t'] and a['g']==b['g'] and (a['mk'] in PASS and b['mk'] in CAT or b['mk'] in PASS and a['mk'] in CAT)
D=collections.defaultdict(list);[D[r['d'],r['b']].append(r) for r in Q]
PAY={3:(6.5,3.25,1.09),4:(12,6,1.4),5:(20,10,2.5)}
def fill(P,z,ok=lambda L,r:1):
  ng=len({r['g'] for r in P}) or 1
  for cap in range(-(-z//ng),z+1):
    L=[]
    for r in P:
      if len(L)<z and all(q['p']!=r['p'] for q in L) and not any(tied(q,r) for q in L) and not(len(L)==z-1 and len({q['t'] for q in L+[r]})<2) and sum(q['g']==r['g'] for q in L)<cap and sum(q['mk']==r['mk'] for q in L)<2 and ok(L,r):L.append(r)
    if len(L)==z:return L
def shuf(P,z):
  A=[fill(P,z)]
  if not A[0]:return []
  T=list(dict.fromkeys(r['p'] for r in P if r['v']>=.88))[:24];V=[r for r in P if r['v']>=.88 and r['p'] in T]
  while len(A)<7:
    use=collections.Counter(q['p'] for L in A for q in L);old=[{q['p'] for q in L} for L in A]
    L=fill(sorted(V,key=lambda r:-(r['v']-.03*use[r['p']])),z,lambda L,r:all(r['p'] not in o or sum(q['p'] in o for q in L)<z-2 for o in old))
    if not L:break
    A.append(L)
  return A
def grade(L,z):
  f=math.prod(r['dec']/1.87 for r in L);w=sum(r['y'] for r in L);a,b,c=PAY[z];return w,a*f*(w==z),b*f if w==z else c*math.prod(min(1,r['dec']/1.87) for r in L if r['y']) if w==z-1 else 0,a*f
def run(n,c,z,sh=False):
  R_=[]
  for (d,b),q in D.items():
    P=sorted((r for r in q if c(r)),key=lambda r:-r['v'])
    for L in (shuf(P,z) if sh else [x for x in [fill(P,z)] if x]):R_.append((d,)+grade(L,z))
  if len(R_)<40:print(f'  {n:46} too few ({len(R_)})');return
  W=lambda q:f"legs {100*sum(x[1] for x in q)/z/len(q):4.1f} all hit {100*st.mean(x[1]==z for x in q):4.1f} one miss {100*st.mean(x[1]==z-1 for x in q):4.1f} Std {st.mean(x[2] for x in q):.2f} Flex {st.mean(x[3] for x in q):.2f}" if len(q)>=20 else 'too few'
  G=collections.defaultdict(list);[G[x[0]].append(x[2]) for x in R_];v=[(sum(z_),len(z_)) for z_ in G.values()];bs=sorted((lambda s:sum(a for a,_ in s)/sum(b for _,b in s))(random.choices(v,k=len(v))) for _ in range(300))
  print(f"  {n:46} slips {len(R_):4} pays {st.mean(x[4] for x in R_):5.1f}x {W(R_)} [Std {bs[7]:.2f} to {bs[-8]:.2f}] | before Nov 26: {W([x for x in R_ if x[0]<NEW_])} | since: {W([x for x in R_ if x[0]>=NEW_])}")
OV=lambda r:r['s']=='o';NOW_=lambda r:OV(r) or r['ap'];CAP=lambda r:r['s']=='u' or r['dec']<=1.951
RL=(('as the app is now',NOW_),('with the 1.95x cutoff',lambda r:NOW_(r) and CAP(r)),('Overs only box, no cutoff',lambda r:OV(r) and not r['ap']),('Overs only box, with cutoff',lambda r:OV(r) and CAP(r) and not r['ap']),('cutoff, running unders only',lambda r:(OV(r) or r['ru']) and CAP(r)),('cutoff, cold receiving unders only',lambda r:(OV(r) or r['cu']) and CAP(r)),('cutoff at 1.9x',lambda r:NOW_(r) and (r['s']=='u' or r['dec']<=1.901)),('any under or over, best price',lambda r:CAP(r) or r['s']=='u'),('Overs only, cutoff, no rush attempts',lambda r:OV(r) and CAP(r) and not r['ap'] and r['mk']!='player_rush_attempts'))
print('DEEP',len({r['g'] for r in Q}),'games, game days',len({r['d'] for r in Q}),'stand-ins',collections.Counter(b for _,b in D))
for z in(3,4,5):
  print(f'\nDEEP THE {z} LEG SLIP')
  for n,c in RL:run(n,c,z)
print('\nDEEP WITH SHUFFLES, 3 legs then 5')
for z in(3,5):
  for n,c in RL[:4]:run(n+f', {z}',c,z,True)
def sv(n,q,least=40):
  if len(q)<least:return
  P=lambda z:f"hit {100*st.mean(r['y'] for r in z):4.1f} needs {100*st.mean(1/r['dec'] for r in z):4.1f} back {st.mean(r['y']*r['dec'] for r in z):.2f} ({len(z)})" if len(z)>=25 else f'too few ({len(z)})'
  a,b=[r for r in q if not r['new']],[r for r in q if r['new']];w=[st.mean(r['y']*r['dec'] for r in x) for x in(a,b) if len(x)>=25]
  print(f"  {n:46} {P(q)} bets {len({(r['g'],r['p'],r['mk']) for r in q})} | {P(a)} | {P(b)}{'  BOTH OVER' if len(w)==2 and min(w)>1 else '  BOTH BAD' if len(w)==2 and max(w)<.9 else ''}")
K=[r for r in Q if OV(r) and CAP(r) and not r['ap'] and not(r['mk']=='player_reception_yds' and r['hh'] is not None and r['hh']<=.3)];KG=[r for r in K if r['v']>=.95]
print('\nDEEP WHAT KIND OF OVER, 1.95x and under, worth .95+');sv('all of them',KG)
print(' how good the price is')
for a,b in((0,.88),(.88,.91),(.91,.93),(.93,.95),(.95,.97),(.97,1),(1,9)):sv(f'worth {a} to {b}',[r for r in K if a<=r['v']<b])
print(' how many other sportsbooks')
for a,b in((3,3),(4,4),(5,6),(7,20)):sv(f'{a} to {b} books',[r for r in KG if a<=r['n']<=b])
print(' how close they are to each other (gap, high to low)')
for a,b in((0,.02),(.02,.04),(.04,.07),(.07,1)):sv(f'gap {a} to {b}',[r for r in KG if a<=r['sp']<b])
print(' bet type')
for m in sorted({r['mk'] for r in K}):sv(T(m),[r for r in KG if r['mk']==m])
print(' position')
for p in('QB','RB','WR','TE','LB','S','CB','K'):sv(p,[r for r in KG if r['pos']==p])
print(' matchup')
for n,c in(('softest 8',lambda r:r['rk'] and r['rk']<=8),('middle',lambda r:r['rk'] and 8<r['rk']<25),('toughest 8',lambda r:r['rk'] and r['rk']>=25)):sv(n,[r for r in KG if c(r)])
print(' last 10')
for a,b in((0,.31),(.31,.51),(.51,.71),(.71,1.1)):sv(f'over in {a} to {b}',[r for r in KG if r['hh'] is not None and a<=r['hh']<b])
print(' both good price and')
sv('3 books within .03 and 5+ books',[r for r in KG if r['n']>=5 and r['sp']<.03]);sv('catching bets',[r for r in KG if r['mk'] in CAT]);sv('running bets',[r for r in KG if r['mk'] in RU]);sv('passing bets',[r for r in KG if r['mk'] in PASS]);sv('low lines',[r for r in KG if r['mk'] in('player_reception_yds','player_rush_yds','player_reception_longest') and r['l']<20]);sv('high lines',[r for r in KG if r['mk'] in('player_reception_yds','player_rush_yds','player_reception_longest') and r['l']>=45])
print('\nDEEP THE TWO UNDERS')
for n,c in(('running, top 8 defense',lambda r:r['ru']),('  worth .95+ before the bump',lambda r:r['ru'] and r['raw']>=.95),('cold receiving',lambda r:r['cu']),('  worth .95+ before the bump',lambda r:r['cu'] and r['raw']>=.95),('every other under, worth .95+',lambda r:not r['ap'] and r['raw']>=.95)):sv(n,[r for r in Q if r['s']=='u' and c(r)])
