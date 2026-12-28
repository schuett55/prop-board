"""Dec 28, 2026 deep dive. Are the books' chances too high on overs, and does taking that out make better slips? Learned only from games before each day.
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
  A=[r for q in D.values() for r in q];OO=[r for r in A if OV(r)];UU=[r for r in A if not OV(r)];o=bias();fl=bias(flat=1);START=OT_DAYS[int(len(OT_DAYS)*.3)];LATE=sorted({d for d,_ in D if d>=START});OT_MID=LATE[len(LATE)//2]
  if PART=='season':
    print('TAX over bias now',round(100*o['end'][0],2),'points from',o['end'][2],'bets | by market',{m[7:]:round(100*b,1) for m,b in sorted(o['end'][1].items(),key=lambda x:x[1])})
    W=collections.defaultdict(list);[W[pd.Timestamp(d).isocalendar()[1] if pd.Timestamp(d).month>8 else 60].append((f,y)) for d,m,f,y in OT_BET];print('TAX by week, said and hit',{int(w):(round(100*st.mean(f for f,_ in v),1),round(100*st.mean(y for _,y in v),1),len(v)) for w,v in sorted(W.items())})
    # does the correction read the future better? squared miss on every over after the first 30% of days
    T=[(m,f,y,o[d],fl[d]) for d,m,f,y in OT_BET if d>=START];sq=lambda g:st.mean((min(.97,max(.03,g(x)))-x[2])**2 for x in T)
    print('TAX squared miss, later days',len(T),'as is',round(sq(lambda x:x[1]),5),'same cut for all',round(sq(lambda x:x[1]+x[4][0]),5),'cut by market',round(sq(lambda x:x[1]+x[3][1].get(x[0],x[3][0])),5))
  print(f'\\nTAX SLIPS {tag}, days from {START}, rules as now');E_={}
  few=lambda r:OV(r) and r['mk'].partition('@')[0] in RU and usual(r) is not None and usual(r)[1]<3
  def mk_(q,o_,c,fw):q=adj(q,o_,c) if c else q;return [r for r in q if not few(r)] if fw else q
  VER=(('as now',0,o,0),('few carries out',0,o,1),('cut by market',1,o,0),('cut by market 1.5',1.5,o,0),('cut by market 2',2,o,0),('cut + few carries out',1,o,1),('cut 1.5 + few out',1.5,o,1),('same cut for all',1,fl,0))
  for box,oo in(('both',0),('overs only',1)):
    for z in(3,4,5):
      SL_={nm:{(d,b):[L for L in shuffled(mk_(q,o_,c,fw),z,5,oo=oo) if len(L)==z] for (d,b),q in D.items() if d>=START} for nm,c,o_,fw in VER}
      for nm,*_ in VER:
        X=[];B0_=[]  # the same day, the same book and the same number of slips as the slips we make now
        for k,Ls in SL_[nm].items():
          b_=SL_['as now'][k];n=min(len(Ls),len(b_));X+=[(k[0],)+grade(L,z) for L in Ls[:n]];B0_+=[(k[0],)+grade(L,z) for L in b_[:n]]
        if len(X)<25:continue
        G=collections.defaultdict(lambda:[0,0,0]);
        for a,b in zip(X,B0_):g=G[a[0]];g[0]+=a[2];g[1]+=b[2];g[2]+=1
        v=list(G.values());ci=two([(lambda s:sum(a[0]-a[1] for a in s)/sum(a[2] for a in s))(random.choices(v,k=len(v))) for _ in range(400)]);h=lambda q:f"{100*st.mean(a[1]==z for a in q):4.1f}% back {st.mean(a[2] for a in q):.2f}" if len(q)>10 else 'few'
        half=lambda f:f"{h([a for a in X if f(a)])} against {h([a for a in B0_ if f(a)])}"
        print(f"  {box:10} {z} {nm:22} slips {len(X):4} days {len(v):3} all hit {h(X)} against {h(B0_)} change {st.mean(a[2] for a in X)-st.mean(a[2] for a in B0_):+.2f} [{ci[0]:+.2f} to {ci[1]:+.2f}] || {half(lambda a:a[0]<OT_MID)} || {half(lambda a:a[0]>=OT_MID)}")
  F_=[r for r in OO if few(r)];
  for m in sorted({r['mk'] for r in F_}):legs('few carries over '+m[7:],[r for r in F_ if r['mk']==m])
  for a,b in((0,1),(1,2),(2,3),(3,4),(4,5.5)):legs(f'rushing over, {a} to {b} carries a game lately',[r for r in OO if r['mk'].partition('@')[0] in RU and usual(r) and a<=usual(r)[1]<b]);legs(f'rushing under, {a} to {b} carries a game lately',[r for r in UU if r['mk'].partition('@')[0] in RU and usual(r) and a<=usual(r)[1]<b])
  if PART!='season':sys.exit()
  print(f'\\nTAX OVERS THAT DRAG THE OVERS ONLY SLIPS, {tag}');U_=[r for q in D.values() for z in(3,4,5) for L in shuffled(q,z,5,oo=1) if len(L)==z for r in L]
  for m in sorted({r['mk'] for r in U_}):legs('used, over '+m[7:],[r for r in U_ if r['mk']==m])
  for a,b in((0,8),(8,20),(20,45),(45,90),(90,999)):legs(f'used, yards line {a} to {b}',[r for r in U_ if 'yds' in r['mk'] and a<=r['l']<b])
  print(f'\\nTAX LINE AGAINST HIS USUAL, {tag}')
  for nm,B in(('over',[r for r in OO if r['n']>=3]),('under',[r for r in UU if r['n']>=3])):
    X=[(r,usual(r)) for r in B];X=[(r,u) for r,u in X if u]
    for a,b in((0,.6),(.6,.8),(.8,1),(1,1.25),(1.25,1.75),(1.75,99)):legs(f'{nm}, line {a} to {b} of his average',[r for r,u in X if a<=r['l']/max(.3,u[0])<b])
    Y=[(r,u) for r,u in X if r['mk'] in RU];legs(nm+' rushing, under 3 carries a game lately',[r for r,u in Y if u[1]<3]);legs(nm+' rushing, 3 to 7 carries',[r for r,u in Y if 3<=u[1]<7]);legs(nm+' rushing, 7+ carries',[r for r,u in Y if u[1]>=7])
    legs(nm+' rushing, few carries and line above his usual',[r for r,u in Y if u[1]<4 and r['l']>=1.4*max(.3,u[0])]);legs(nm+' rushing, few carries, worth .95+',[r for r,u in Y if u[1]<4 and r['raw']>=.95])
    legs(nm+' any, line 1.4x his usual or more, worth .95+',[r for r,u in X if r['l']>=1.4*max(.3,u[0]) and r['raw']>=.95]);legs(nm+' any, line under 1.4x his usual, worth .95+',[r for r,u in X if r['l']<1.4*max(.3,u[0]) and r['raw']>=.95])
  F=[r for r in A if r['d']>='2026-12-26'];print(f'\\nTAX NEW GAMES ONLY, Dec 26 and 27, {tag}',len({r['g'] for r in F}),'games')
  for nm,c in(('all overs',lambda r:OV(r)),('overs worth .95+',lambda r:OV(r) and r['raw']>=.95),('overs worth under .92',lambda r:OV(r) and r['raw']<.92),('running overs, tough defense',lambda r:OV(r) and r['ru']),('running unders, tough defense',lambda r:not OV(r) and r['ru']),('cold receiving overs',lambda r:OV(r) and r['cold']),('cold receiving unders',lambda r:not OV(r) and r['cu']),('share trap overs',lambda r:OV(r) and r['tp']),('overs past 1.95x',lambda r:OV(r) and r['hi']),('all unders',lambda r:not OV(r)),('unders worth .95+',lambda r:not OV(r) and r['raw']>=.95)):legs(nm,[r for r in F if c(r)])
  sys.exit()
def everything_old(tag):'''
exec(compile(SRC.replace('def everything(tag):',NEW),'check.py','exec'))
