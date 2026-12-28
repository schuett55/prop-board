"""Slip recipes, on top of overtax.py. Dec 28, 2026. Are the books' chances too high on overs, and does taking that out make better slips? Learned only from games before each day.
Also: lines far from what he usually does, small roles, and how our rules did on games they were not found on. Prints totals only. python overtax.py season|month"""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE_+'/check.py').read();assert SRC.count('def everything(tag):')==1
NEW='''
Q0=list(Q)  # the full season at closing prices, whichever part runs
def uniq(q):  # one entry per bet, averaged over the books that took a turn
  G=collections.defaultdict(list)
  for r in q:G[r['d'],r['g'],r['p'],r['mk']].append(r)
  return [(k[0],k[3],st.mean(r['f'] for r in v),st.mean(r['y'] for r in v)) for k,v in G.items()]
OT_BET=uniq([r for r in Q0 if OV(r)]);OT_BY=collections.defaultdict(list)
for d,m,f,y in OT_BET:OT_BY[d].append((m,f,y))
OT_DAYS=sorted(OT_BY)
def bias(K=200,K0=300,flat=0):  # day -> {market: how far overs run from the books' chance, from earlier days only}
  o={};s=collections.defaultdict(float);n=collections.Counter();S_=N_=0
  for d in OT_DAYS:
    b0=S_/(N_+K0);o[d]=(b0,{} if flat else {m:(s[m]+K*b0)/(n[m]+K) for m in n},N_)
    for m,f,y in OT_BY[d]:s[m]+=y-f;n[m]+=1;S_+=y-f;N_+=1
  o['end']=(S_/(N_+K0),{} if flat else {m:(s[m]+K*S_/(N_+K0))/(n[m]+K) for m in n},N_);return o
def at(o,d,m):
  k=[x for x in OT_DAYS if x<=d];z=o[k[-1]] if k and k[-1]==d else o['end'] if d>OT_DAYS[-1] else o[next((x for x in OT_DAYS if x>=d),'end')];return z[1].get(m.partition('@')[0],z[0]),z[2]
def adj(q,o,c=1):
  R=[]
  for r in q:
    b,n=at(o,r['d'],r['mk']);f=min(.97,max(.03,r['f']+c*(b if OV(r) else -b)));R.append(dict(r,f0=r['f'],f=f,raw=f*r['dec']))
  return R
def usual(r):  # his last 10 before that day
  c=(r['p'],r['mk'],r['d'])
  if c not in OT_UC:
    pl=PLAY.get(('nfl',r['p']),{});V=STAT.get(('nfl',r['mk'],r['p']),{});DS=[z for z in sorted(pl) if z<r['d']][-10:]
    ca=STAT.get(('nfl','player_rush_attempts',r['p']),{});OT_UC[c]=None if len(DS)<4 else (st.mean(V.get(z,0) for z in DS),st.mean(ca.get(z,0) for z in DS[-4:]),st.median(V.get(z,0) for z in DS))
  return OT_UC[c]
OT_UC={}
def everything(tag):
  o=bias();START=OT_DAYS[int(len(OT_DAYS)*.3)];LATE=sorted({d for d,_ in D if d>=START});OT_MID=LATE[len(LATE)//2];A=[r for q in D.values() for r in q];POS={}
  def pos(r):
    if r['p'] not in POS:
      c=collections.Counter(w[1] for k,w in WHO.items() if k[0]=='nfl' and w[0]==r['p']);POS[r['p']]=c.most_common(1)[0][0] if c else ''
    return POS[r['p']]
  RY=[r for r in A if r['mk']=='player_rush_yds' and usual(r)]
  for p_ in('RB','QB','WR'):
    for a,b in((0,2),(2,3),(3,4),(4,6),(6,10),(10,40)):legs(f'COMBO {p_} rush yards over, {a} to {b} carries lately',[r for r in RY if OV(r) and pos(r)==p_ and a<=usual(r)[1]<b])
  few=lambda r:OV(r) and r['mk']=='player_rush_yds' and usual(r) is not None and usual(r)[1]<3 and pos(r)!='QB'
  small=lambda r:OV(r) and 'yds' in r['mk'] and not r['ea'] and r['l']<20
  VOL={'player_receptions','player_rush_attempts','player_pass_attempts','player_pass_completions'};m_=lambda r:r['mk'].partition('@')[0]
  base=lambda q,oo:[r for r in(adj(q,o,1) if oo else q) if not few(r)]
  need=lambda k,c:lambda L:sum(c(r) for r in L)>=k
  ln=lambda c:(lambda r:OV(r) and 'yds' in r['mk'] and not r['ea'] and r['l']<c)
  cut=lambda c:(lambda q,oo:[r for r in base(q,oo) if not ln(c)(r)])
  VER=(('as now',lambda q,oo:q,None),('THE TWO FIXES',base,None))+tuple((f'fixes, no yards over under {c}',cut(c),None) for c in(10,15,20,25,30))+(('fixes, no catching yards over under 20',lambda q,oo:[r for r in base(q,oo) if not(ln(20)(r) and r['mk']=='player_reception_yds')],None),('fixes, no running yards over under 20',lambda q,oo:[r for r in base(q,oo) if not(ln(20)(r) and r['mk']!='player_reception_yds')],None),('fixes, no yards or longest under 20',lambda q,oo:[r for r in base(q,oo) if not(ln(20)(r) or OV(r) and 'long' in r['mk'] and not r['ea'] and r['l']<20)],None))
  for box,oo in(('both',0),('overs only',1)):
    for z in(3,4,5):
      SL_={nm:{(d,b):[L for L in shuffled(mk(q,oo),z,5,oo=oo) if len(L)==z and (c is None or c(L))] for (d,b),q in D.items() if d>=START} for nm,mk,c in VER}
      for nm,*_ in VER:
        X=[];B0_=[]
        for k,Ls in SL_[nm].items():
          b_=SL_['as now'][k];n=min(len(Ls),len(b_));X+=[(k[0],)+grade(L,z) for L in Ls[:n]];B0_+=[(k[0],)+grade(L,z) for L in b_[:n]]
        if len(X)<25:print(f'  {box:10} {z} {nm:38} too few');continue
        G=collections.defaultdict(lambda:[0,0,0])
        for a,b in zip(X,B0_):g=G[a[0]];g[0]+=a[2];g[1]+=b[2];g[2]+=1
        v=list(G.values());ci=two([(lambda s:sum(a[0]-a[1] for a in s)/sum(a[2] for a in s))(random.choices(v,k=len(v))) for _ in range(300)]);h=lambda q:f"{100*st.mean(a[1]==z for a in q):4.1f}% {st.mean(a[2] for a in q):.2f}" if len(q)>10 else 'few'
        half=lambda f:f"{h([a for a in X if f(a)])} vs {h([a for a in B0_ if f(a)])}"
        print(f"  {box:10} {z} {nm:38} slips {len(X):4} {h(X)} vs {h(B0_)} change {st.mean(a[2] for a in X)-st.mean(a[2] for a in B0_):+.2f} [{ci[0]:+.2f} to {ci[1]:+.2f}] || {half(lambda a:a[0]<OT_MID)} || {half(lambda a:a[0]>=OT_MID)}")
  YD=[r for r in A if 'yds' in r['mk'] and not r['ea'] and r['n']>=3]
  for m in('player_reception_yds','player_rush_yds','player_rush_reception_yds'):
    for lo,hi in((0,10),(10,15),(15,20),(20,30),(30,45),(45,70),(70,200)):
      for w in(0,.93):
        legs(f'SHORT {m[7:]} over, line {lo} to {hi}, worth {w}+',[r for r in YD if OV(r) and r['mk']==m and lo<=r['l']<hi and r['raw']>=w])
  for m in('player_reception_yds','player_rush_yds'):legs(f'SHORT {m[7:]} UNDER, line under 20, worth .95+',[r for r in YD if not OV(r) and r['mk']==m and r['l']<20 and r['raw']>=.95])
  E1=[r for r in Q0 if r['ea'] and OV(r)];print('EARLY sides',len(E1),'books',collections.Counter(r['n'] for r in E1).most_common(4))
  for m in sorted({r['mk'] for r in E1}):legs('EARLY over '+m[7:]+' near even',[r for r in E1 if r['mk']==m and .4<=r['f']<=.6])
  sys.exit()
def everything_old(tag):'''
exec(compile(SRC.replace('def everything(tag):',NEW),'check.py','exec'))
