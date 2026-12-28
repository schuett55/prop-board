"""The whole method checked end to end: how the chance is figured, what each rule adds, whether our order means anything, and how big the board is. Dec 28, 2026. Prints totals only. python audit.py season|month"""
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
  o=bias()
  few=lambda r:OV(r) and r['mk']=='player_rush_yds' and usual(r) is not None and usual(r)[1]<3
  sml=lambda r:OV(r) and 'yds' in r['mk'] and not r['ea'] and r['l']<20
  for q in D.values():
    for r in q:r['few']=few(r);r['sml']=sml(r);r['tax']=at(o,r['d'],r['mk'])[0]*r['dec'];r['rnd']=random.random()
  def pool_(q,oo,off=(),mode='now'):
    P=[]
    for r in q:
      s=1 if OV(r) else -1
      if mode in('price','random','chance') and (OV(r) or not oo or mode=='price2'):pass
      if mode=='anyprice':ok_=OV(r) or not oo
      elif OV(r):ok_=not('trap' not in off and r['tp']) and not('few' not in off and r['few']) and not(oo and ('run' not in off and r['ru'] or 'cold' not in off and r['cold']))
      else:ok_=not oo and ('run' not in off and r['ru'] or 'cold' not in off and r['cu'])
      if not ok_:continue
      v=r['raw']
      if mode!='anyprice':
        if 'tough' not in off:v+=s*.037*min(0,ez(r))
        v-=.07*s if 'run' not in off and r['ru'] else .07*s if 'cold' not in off and (r['cu'] or r['cold'] and OV(r)) else 0
        if oo and 'tax' not in off:v+=r['tax']
      if mode=='random':v=1+r['rnd']
      if mode=='chance':v=1+r['f']
      if mode=='flip':v=2-v
      P.append(dict(r,v=v))
    P.sort(key=lambda r:-r['v']);A=P
    if mode!='anyprice':
      A=[r for r in P if 'hi' in off or not r['hi']]
    B=[r for r in A if 'sml' in off or mode=='anyprice' or not r['sml']]
    return B,A,P
  def make(q,z,oo,**a):
    B,A,P=pool_(q,oo,**a)
    if oo and z==5:B=A
    for X in(B,A,P):
      L=shuf(X,z)
      if L:return L
    return []
  VER=(('NOW',{}),('NO RULES, best price, overs and unders',dict(mode='anyprice')),('our pool, RANDOM order',dict(mode='random')),('our pool, WORST first',dict(mode='flip')),('our pool, highest chance first',dict(mode='chance')),('without 1.95x cutoff',dict(off=('hi',))),('without tough run defense rule',dict(off=('run',))),('without cold receiving rule',dict(off=('cold',))),('without share traps',dict(off=('trap',))),('without hardly runs it',dict(off=('few',))),('without yards under 20 rule',dict(off=('sml',))),('without tough matchup nudge',dict(off=('tough',))),('without overs penalty',dict(off=('tax',))))
  for box,oo in(('both',0),('overs only',1)):
    for z in(3,4,5):
      SL_={nm:{k:make(q,z,oo,**a) for k,q in D.items()} for nm,a in VER}
      for nm,_ in VER:
        if nm.endswith('penalty') and not oo:continue
        X=[];B0=[]
        for k,Ls in SL_[nm].items():
          b_=SL_['NOW'][k];n=min(len(Ls),len(b_));X+=[(k[0],)+grade(L,z) for L in Ls[:n]];B0+=[(k[0],)+grade(L,z) for L in b_[:n]]
        if len(X)<25:print(f'  AUDIT {box} {z} {nm} too few');continue
        G=collections.defaultdict(lambda:[0,0,0])
        for a,b in zip(X,B0):g=G[a[0]];g[0]+=a[2];g[1]+=b[2];g[2]+=1
        v=list(G.values());ci=two([(lambda s:sum(a[1]-a[0] for a in s)/sum(a[2] for a in s))(random.choices(v,k=len(v))) for _ in range(300)])
        h=lambda q:f"{100*st.mean(a[1]==z for a in q):4.1f}% {st.mean(a[2] for a in q):.2f}" if len(q)>10 else 'few'
        print(f"  AUDIT {box:10} {z} {nm:40} slips {len(X):4} legs {100*sum(a[1] for a in X)/z/len(X):.1f} all hit {h(X)} | NOW same days {h(B0)} | NOW better by {st.mean(a[2] for a in B0)-st.mean(a[2] for a in X):+.2f} [{ci[0]:+.2f} to {ci[1]:+.2f}] || {h([a for a in X if a[0]<MID])} vs {h([a for a in B0 if a[0]<MID])} || {h([a for a in X if a[0]>=MID])} vs {h([a for a in B0 if a[0]>=MID])}")
      # main slip against the shuffles, and by how many games are on that day
      N=SL_['NOW']
      for i in range(7):
        X=[(k[0],)+grade(Ls[i],z) for k,Ls in N.items() if len(Ls)>i]
        if len(X)>=25:print(f"  SHUF {box:10} {z} slip number {i+1}: {len(X)} legs {100*sum(a[1] for a in X)/z/len(X):.1f} all hit {100*st.mean(a[1]==z for a in X):.1f} back {st.mean(a[2] for a in X):.2f}")
      for a,b in((1,1),(2,3),(4,8),(9,20)):
        X=[(k[0],)+grade(L,z) for k,Ls in N.items() if a<=len({r['g'] for r in D[k]})<=b for L in Ls]
        if len(X)>=25:print(f"  BOARD {box:10} {z} days with {a} to {b} games: slips {len(X)} on {len({x[0] for x in X})} days, legs {100*sum(x[1] for x in X)/z/len(X):.1f} all hit {100*st.mean(x[1]==z for x in X):.1f} back {st.mean(x[2] for x in X):.2f}")
      # do legs in one slip hit together more or less than they should
      LL=[L for Ls in N.values() for L in Ls]
      print(f"  TOGETHER {box:10} {z}: said {100*st.mean(math.prod(r['f'] for r in L) for L in LL):.1f}, if every leg hit at our real rate {100*(sum(r['y'] for L in LL for r in L)/z/len(LL))**z:.1f}, did {100*st.mean(all(r['y'] for r in L) for L in LL):.1f}; different legs used {len({(r['d'],r['g'],r['p'],r['mk'],r['s']) for L in LL for r in L})}")
  # does the order mean anything, leg by leg
  for box,oo in(('both',0),('overs only',1)):
    R=collections.defaultdict(list)
    for k,q in D.items():
      seen=set();i=0
      for r in pool_(q,oo)[0]:
        if r['p'] in seen:continue
        seen.add(r['p']);i+=1;R[next(j for j,c in enumerate((3,6,12,24,50,999)) if i<=c)].append(r)
    for j,n in enumerate(('1 to 3','4 to 6','7 to 12','13 to 24','25 to 50','51 and on')):legs(f'ORDER {box}, player ranked {n}',R[j])
    A=[r for q in D.values() for r in pool_(q,oo)[0]]
    for a,b in((0,.86),(.86,.89),(.89,.92),(.92,.95),(.95,.98),(.98,1.02),(1.02,9)):legs(f'SCORE {box}, {a} to {b}',[r for r in A if a<=r['v']<b])
  if PART!='season':sys.exit()
  # HOW THE CHANCE IS FIGURED: one row per bet, at the number most books use
  LG=lambda p:math.log(p/(1-p));IL=lambda x:1/(1+math.exp(-x))
  def power(a,b):
    lo,hi=.5,3
    for _ in range(40):
      m=(lo+hi)/2;lo,hi=(m,hi) if a**m+b**m>1 else (lo,m)
    return a**lo
  M=collections.defaultdict(list);BK=collections.defaultdict(list);T0={}
  for gid,g in S['g'].items():
    t0=pd.Timestamp(g['t']);date=t0.tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')];N=collections.defaultdict(lambda:collections.defaultdict(dict))
    if not A or not H:continue
    for b,mk,p,pt,ov,un in g['r']:
      if mk.endswith('+') or '@' in mk or mk in('spreads','totals') or 'td' in mk or 'sacks' in mk or ov is None or un is None or pt is None or not pt%1 or not 1<=ip(ov)+ip(un)<1.2 or b=='underdog':continue
      N[key(p),mk][pt].setdefault(GR.get(b,b),(ip(ov),ip(un)))
    for (k,mk),L_ in N.items():
      w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
      if not w or date not in PLAY.get(('nfl',w[0]),{}):continue
      pt=max(L_,key=lambda z:len(L_[z]));v=L_[pt]
      if len(v)<4:continue
      y=int(STAT.get(('nfl',mk,w[0]),{}).get(date,0)>pt);P={b:a/(a+c) for b,(a,c) in v.items()};q=sorted(P.values());pw=[power(a,c) for a,c in v.values()];hold={b:a+c-1 for b,(a,c) in v.items()}
      e={'median, what we use':st.median(q),'average':st.mean(q),'average on the odds scale':IL(st.mean(LG(x) for x in q)),'drop highest and lowest':st.mean(q[1:-1]),'other way to take out the cut (power)':st.median(pw),'books with the smallest cut only (3)':st.mean(P[b] for b in sorted(hold,key=hold.get)[:3]),'low cut books count more':sum(P[b]/(hold[b]+.01) for b in P)/sum(1/(hold[b]+.01) for b in P),'median pushed away from even 10%':IL(1.1*LG(st.median(q))),'median pulled to even 10%':IL(.9*LG(st.median(q))),'median, overs 1.65 points lower':st.median(q)-.0165}
      for n_,f in e.items():M[n_].append((date,gid,f,y))
      for b in P:
        r_=[x for c,x in P.items() if c!=b]
        BK[b].append((gid,P[b],st.median(r_),y,mk))
  ll=lambda f,y:-(math.log(max(.01,f)) if y else math.log(max(.01,1-f)));base=M['median, what we use'];print('METHOD bets',len(base),'games',len({x[1] for x in base}))
  for n_,v in M.items():
    df=collections.defaultdict(float)
    for a,b in zip(v,base):df[a[1]]+=ll(a[2],a[3])-ll(b[2],b[3])
    d_=list(df.values());ci=two([sum(random.choices(d_,k=len(d_)))/len(v)*1e5 for _ in range(400)]);print(f"  METHOD {n_:40} miss {st.mean(ll(f,y) for _,_,f,y in v):.5f}, against ours {sum(d_)/len(v)*1e5:+.0f} [{ci[0]:+.0f} to {ci[1]:+.0f}] (minus is better), said {100*st.mean(f for _,_,f,_ in v):.1f} hit {100*st.mean(y for *_,y in v):.1f}")
  for b,v in sorted(BK.items(),key=lambda x:-len(x[1])):
    if len(v)<400:continue
    df=collections.defaultdict(float)
    for g,a,m,y,_ in v:df[g]+=ll(a,y)-ll(m,y)
    d_=list(df.values());ci=two([sum(random.choices(d_,k=len(d_)))/len(v)*1e5 for _ in range(300)]);print(f"  BOOK {b:14} {len(v):5} bets, alone against the others {sum(d_)/len(v)*1e5:+.0f} [{ci[0]:+.0f} to {ci[1]:+.0f}]")
  sys.exit()
def everything_old(tag):'''
exec(compile(SRC.replace('def everything(tag):',NEW),'check.py','exec'))
