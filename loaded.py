"""A whole slip when several good prices are up at the same moment, Dec 28, 2026, the owner's point that one prop does not build a slip. Walks through every game day with Underdog's and the books' saved number changes, and only counts a slip if its prices are still there 5 minutes later. Prints totals only."""
import os,sys,textwrap,bisect
HERE=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE+'/check.py').read();exec(SRC.split("if PART=='season':")[0]);Q0=list(Q);PART='month'
exec(textwrap.dedent(SRC.split("\nelse:\n")[1].split("  print('CHECK month")[0]))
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
def at_(o,d,m):
  k=[x for x in OT_DAYS if x<=d];z=o[k[-1]] if k and k[-1]==d else o['end'] if d>OT_DAYS[-1] else o[next((x for x in OT_DAYS if x>=d),'end')];return z[1].get(m.partition('@')[0],z[0]),z[2]
def adj(q,o,c=1):
  R=[]
  for r in q:
    b,n=at_(o,r['d'],r['mk']);f=min(.97,max(.03,r['f']+c*(b if OV(r) else -b)));R.append(dict(r,f0=r['f'],f=f,raw=f*r['dec']))
  return R
def usual(r):  # his last 10 before that day
  c=(r['p'],r['mk'],r['d'])
  if c not in OT_UC:
    pl=PLAY.get(('nfl',r['p']),{});V=STAT.get(('nfl',r['mk'],r['p']),{});DS=[z for z in sorted(pl) if z<r['d']][-10:]
    ca=STAT.get(('nfl','player_rush_attempts',r['p']),{});OT_UC[c]=None if len(DS)<4 else (st.mean(V.get(z,0) for z in DS),st.mean(ca.get(z,0) for z in DS[-4:]),st.median(V.get(z,0) for z in DS))
  return OT_UC[c]
OT_UC={}

UM={s_:sorted((ip(int(k)),v) for k,v in m.items()) for s_,m in json.load(open(HERE+'/udmap.json')).items()}
SX={}
def slipx(o,u):  # what a slip pays, rebuilt from Underdog's own price (twoprice.py)
  if (o,u) not in SX:
    q=ip(o)/(ip(o)+ip(u));SX[o,u]=(1,1) if abs(q-.5)<=.0225 else tuple(min(UM[s_],key=lambda z:abs(z[0]-ip(p)))[1] for s_,p in(('o',o),('u',u)))
  return SX[o,u]
random.seed(3);BK=collections.defaultdict(dict);DELAY=300
for g,R1 in BKS.items():
  for p,mk,b,seg in R1:
    if seg:BK[g,key(p),mk].setdefault(GR.get(b,b),seg)
def at(seg,h):
  z=None
  for s in seg:
    if s[0]>=h:z=s
    else:break
  return z
E=[]  # one entry per bet: times and rows
KO={g:pd.Timestamp(v['t']).timestamp() for g,v in U.items()}
for x in X:
  mk=x['mk']
  if '@' in mk or 'td' in mk or 'sacks' in mk or 'interception' in mk or 'targets' in mk:continue
  B=BK.get((x['g'],NAMEK[x['g']].get(x['p']),mk),{})
  if len(B)<3:continue
  us=x['seg'];ev=sorted({s[0] for s in us if s[0]<=60}|{s[0] for v in B.values() for s in v if s[0]<=60}|{h/2 for h in range(0,97)},reverse=True);T_=[];R_=[];t0=KO[x['g']]
  for h in ev:
    s=at(us,h)
    if not s:continue
    i=us.index(s);he=us[i+1][0] if i+1<len(us) else 0;o,u=(s[2],s[3]) if s[0]-h<h-he else (s[4],s[5]);l=s[1]
    if not o or not u or not l%1:row=None
    else:
      N=collections.defaultdict(dict)
      for b,v in B.items():
        z=at(v,h)
        if z:N[z[1]][b]=z[2]
      hv=dict(N.get(l,{}));ex=len(hv);hv.update(moved('nfl',mk,l,N,hv))
      row=None if len(hv)<3 else (l,slipx(o,u),st.median(hv.values()),len(hv),ex)
    T_.append(t0-h*3600);R_.append(row)
  if T_:E.append((x,T_,R_))
print('LOADED bets followed',len(E),'moments',sum(len(t) for _,t,_ in E),'games',len({x['g'] for x,_,_ in E}))
RC={}
def rowof(k,T,s):  # the bet as it stood at time T
  x,T_,R_=E[k];i=bisect.bisect_right(T_,T)-1
  if i<0 or not R_[i] or T>=KO[x['g']]-60:return None
  l,m,f,n,ex=R_[i];mu_=m[s=='u'];c=(k,s,l,m,f,n)
  if c not in RC:
    if not mu_ or x['a']==l:RC[c]=None
    else:
      L=x['L'];hh_=sum(z>l for z in L)/len(L) if len(L)>=5 else None;cold=x['mk']=='player_reception_yds' and hh_ is not None and hh_<=.3
      r=dict(k=k,g=x['g'],b='underdog',p=x['p'],mk=x['mk'],d=x['d'],s=s,dec=1.87*mu_,f=f if s=='o' else 1-f,y=int((x['a']>l)==(s=='o')),hh=hh_,l=l,pos=x['pos'],t=PLAY['nfl',x['p']][x['d']][3],rk=x['rk'],n=n,ru=x['mk'] in RU and bool(x['rk']) and x['rk']>=25,cu=cold and any(z>l for z in L[-3:]));prep(r);r['v']=val(r,5);RC[c]=r
  return RC[c]
ob=bias();few=lambda r:OV(r) and r['mk']=='player_rush_yds' and usual(r) is not None and usual(r)[1]<3;small=lambda r:OV(r) and 'yds' in r['mk'] and r['l']<20
dd=sorted({(x['d'],x['g']) for x,_,_ in E});MID=dd[len(dd)//2][0];DAYS=collections.defaultdict(list);[DAYS[x['d']].append(k) for k,(x,_,_) in enumerate(E)]
# 1 single bets: the first moment a bet is worth this much and still there 5 minutes later
FIRST=[]
for k,(x,T_,R_) in enumerate(E):
  for s in 'ou':
    seen=set()
    for T in T_:
      a=rowof(k,T,s)
      if not a or a['raw']<.95:continue
      z=rowof(k,T+DELAY,s)
      if not z or z['l']!=a['l'] or z['raw']<a['raw']-.02:continue
      for w in(.95,.97,1,1.03,1.06,1.1):
        if a['raw']>=w and w not in seen:seen.add(w);FIRST.append(dict(z,w=w,h=(KO[x['g']]-T)/3600))
print('\nLOADED single bets, first moment worth this much and still there 5 minutes later')
for s in 'ou':
  for w in(.95,.97,1,1.03,1.06,1.1):legs(f"BET {'over' if s=='o' else 'under'} worth {w}+",[r for r in FIRST if r['s']==s and r['w']==w])
for w in(.97,1,1.03):
  for a,b in((0,1),(1,3),(3,6),(6,12),(12,24),(24,60)):legs(f'BET worth {w}+, first seen {a} to {b} hours before',[r for r in FIRST if r['w']==w and a<=r['h']<b])
for m in sorted({r['mk'] for r in FIRST}):
  for s in 'ou':legs(f"BET worth 1+ {m[7:]} {s}",[r for r in FIRST if r['w']==1 and r['mk']==m and r['s']==s])
for nm,c in(('allowed by our rules, overs',lambda r:OV(r) and ok(r,5) and not few(r) and not r['hi']),('left out by our rules, overs',lambda r:OV(r) and not(ok(r,5) and not few(r) and not r['hi'])),('5+ books',lambda r:r['n']>=5),('7+ books',lambda r:r['n']>=7),('pays 1.87x flat',lambda r:abs(r['dec']-1.87)<.01),('pays more',lambda r:r['dec']>1.88),('pays less',lambda r:r['dec']<1.86)):legs(f'BET worth 1+, {nm}',[r for r in FIRST if r['w']==1 and c(r)])
# 2 how many are up at once
MKR={'live':(0,lambda r:ok(r,5) and not few(r) and not r['hi'] and not small(r)),'overs':(1,lambda r:OV(r) and ok(r,5,1) and not few(r) and not r['hi'] and not small(r)),'any':(0,lambda r:True)}
def pool(day,T,box,w):
  oo,c=MKR[box];o=[]
  for k in DAYS[day]:
    for s in 'ou':
      r=rowof(k,T,s)
      if r and c(r):
        v=r['raw'] if box=='any' else r['v']
        if oo:v+=at_b(r)*r['dec']
        if v>=w:o.append(dict(r,v=v))
  o.sort(key=lambda r:-r['v']);return o
AB={}
def at_b(r):
  c=(r['d'],r['mk'])
  if c not in AB:AB[c]=globals()['at_'](ob,*c)[0]
  return AB[c]
print('\nLOADED how many good ones are up at once, 8 AM to the last kickoff, every 15 minutes')
WIN={}
for d in DAYS:
  ks=sorted({KO[E[k][0]['g']] for k in DAYS[d]});WIN[d]=(max(pd.Timestamp(d+' 08:00',tz='America/Chicago').timestamp(),ks[0]-14*3600),ks[-1],len({E[k][0]['g'] for k in DAYS[d]}),ks[0])
for box in MKR:
  for w in(.95,.97,1,1.03):
    c=[];
    for d,(a,b,ng,_) in WIN.items():
      if ng<4:continue
      T=a
      while T<b-900:P=pool(d,T,box,w);c.append((len({r['p'] for r in P}),len({r['g'] for r in P})));T+=900
    if c:g_=sorted(x[1] for x in c);print(f"  UP {box:5} worth {w}+: players up at once, middle {st.median(x[0] for x in c):.0f}, best tenth {sorted(x[0] for x in c)[int(.9*len(c))]}; part of the time from 3+ games {100*st.mean(x>=3 for x in g_):.0f}%, 4+ {100*st.mean(x>=4 for x in g_):.0f}%, 5+ {100*st.mean(x>=5 for x in g_):.0f}%")
# 3 whole slips
def one(P,z):  # one leg a game
  L=[]
  for r in P:
    if len(L)<z and all(q['p']!=r['p'] and q['g']!=r['g'] for q in L) and not(len(L)==z-1 and len({q['t'] for q in L+[r]})<2) and sum(q['mk']==r['mk'] for q in L)<2:L.append(r)
  return L if len(L)==z else None
def still(L,T,box,w,slack=.02):
  o=[]
  for r in L:
    q=rowof(r['k'],T,r['s'])
    if not q or q['l']!=r['l'] or q['dec']<r['dec']-.03 or q['raw']<r['raw']-slack:return None
    o.append(q)
  return o
def out(nm,z,S_,B_):
  if len(S_)<15:return print(f'  SLIP {nm:46} {z} legs too few ({len(S_)})')
  f=lambda q:f"legs {100*sum(x[1] for x in q)/z/len(q):.1f} all {100*st.mean(x[1]==z for x in q):.1f}% back {st.mean(x[2] for x in q):.2f} pays {st.mean(x[4] for x in q):.1f}" if len(q)>7 else 'few'
  G=collections.defaultdict(lambda:[0,0]);[(G[x[0]].__setitem__(0,G[x[0]][0]+x[1]),G[x[0]].__setitem__(1,G[x[0]][1]+z)) for x in S_];v=list(G.values());b=two([(lambda s:sum(a for a,_ in s)/sum(n for _,n in s))(random.choices(v,k=len(v))) for _ in range(300)])
  print(f"  SLIP {nm:46} {z} legs, {len(S_):4} on {len(G)} days | {f(S_)} [legs {100*b[0]:.0f} to {100*b[1]:.0f}] | same days, same count, board at a set time: {f(B_)} || {f([x for x in S_ if x[0]<MID])} || {f([x for x in S_ if x[0]>=MID])}")
print('\nLOADED whole slips, one leg a game, days with enough games, at most 6 a day and no player twice a day')
for box in MKR:
  oo=MKR[box][0]
  for z in(3,4,5):
    FIX={}
    for d,(a,b,ng,k1) in WIN.items():
      if ng<z:continue
      P=pool(d,k1-5400,box,.88);FIX[d]=[];us=set()  # the board an hour and a half before the first game
      while len(FIX[d])<6:
        L=one([r for r in P if r['p'] not in us],z)
        if not L:break
        FIX[d].append(L);us|={r['p'] for r in L}
    allf=[(d,)+grade(L,z) for d,v in FIX.items() for L in v];first=[(d,)+grade(v[0],z) for d,v in FIX.items() if v]
    out(f'{box}: set time, best slip only',z,first,first);out(f'{box}: set time, up to 6',z,allf,allf)
    for w in(.95,.97,.99,1.01,1.03):
      S_=[];B_=[];wait=[]
      for d,(a,b,ng,k1) in WIN.items():
        if ng<z:continue
        T=a;us=set();n=0
        while T<b-600 and n<6:
          P=[r for r in pool(d,T,box,w) if r['p'] not in us];L=one(P,z) if len(P)>=z else None
          if L:
            q=still(L,T+DELAY,box,w)
            if q:S_.append((d,)+grade(q,z));us|={r['p'] for r in q};n+=1;T+=DELAY;continue
          T+=300
        B_+=[(d,)+grade(L,z) for L in FIX[d][:n]]
      out(f'{box}: as soon as every leg is worth {w}+',z,S_,B_)
