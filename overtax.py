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
BET=uniq([r for r in Q0 if OV(r)]);BY=collections.defaultdict(list)
for d,m,f,y in BET:BY[d].append((m,f,y))
DAYS=sorted(BY)
def bias(K=200,K0=300,flat=0):  # day -> {market: how far overs run from the books' chance, from earlier days only}
  o={};s=collections.defaultdict(float);n=collections.Counter();S_=N_=0
  for d in DAYS:
    b0=S_/(N_+K0);o[d]=(b0,{} if flat else {m:(s[m]+K*b0)/(n[m]+K) for m in n},N_)
    for m,f,y in BY[d]:s[m]+=y-f;n[m]+=1;S_+=y-f;N_+=1
  o['end']=(S_/(N_+K0),{} if flat else {m:(s[m]+K*S_/(N_+K0))/(n[m]+K) for m in n},N_);return o
def at(o,d,m):
  k=[x for x in DAYS if x<=d];z=o[k[-1]] if k and k[-1]==d else o['end'] if d>DAYS[-1] else o[next((x for x in DAYS if x>=d),'end')];return z[1].get(m.partition('@')[0],z[0]),z[2]
def adj(q,o,c=1):
  R=[]
  for r in q:
    b,n=at(o,r['d'],r['mk']);f=min(.97,max(.03,r['f']+c*(b if OV(r) else -b)));R.append(dict(r,f0=r['f'],f=f,raw=f*r['dec']))
  return R
def usual(r):  # his last 10 before that day
  c=(r['p'],r['mk'],r['d'])
  if c not in UC:
    pl=PLAY.get(('nfl',r['p']),{});V=STAT.get(('nfl',r['mk'],r['p']),{});DS=[z for z in sorted(pl) if z<r['d']][-10:]
    ca=STAT.get(('nfl','player_rush_attempts',r['p']),{});UC[c]=None if len(DS)<4 else (st.mean(V.get(z,0) for z in DS),st.mean(ca.get(z,0) for z in DS[-4:]),st.median(V.get(z,0) for z in DS))
  return UC[c]
UC={}
def everything(tag):
  A=[r for q in D.values() for r in q];OO=[r for r in A if OV(r)];UU=[r for r in A if not OV(r)];o=bias();fl=bias(flat=1);START=DAYS[int(len(DAYS)*.3)]
  if PART=='season':
    print('TAX over bias now',round(100*o['end'][0],2),'points from',o['end'][2],'bets | by market',{m[7:]:round(100*b,1) for m,b in sorted(o['end'][1].items(),key=lambda x:x[1])})
    W=collections.defaultdict(list);[W[pd.Timestamp(d).isocalendar()[1] if pd.Timestamp(d).month>8 else 60].append((f,y)) for d,m,f,y in BET];print('TAX by week, said and hit',{int(w):(round(100*st.mean(f for f,_ in v),1),round(100*st.mean(y for _,y in v),1),len(v)) for w,v in sorted(W.items())})
    # does the correction read the future better? squared miss on every over after the first 30% of days
    T=[(m,f,y,o[d],fl[d]) for d,m,f,y in BET if d>=START];sq=lambda g:st.mean((min(.97,max(.03,g(x)))-x[2])**2 for x in T)
    print('TAX squared miss, later days',len(T),'as is',round(sq(lambda x:x[1]),5),'same cut for all',round(sq(lambda x:x[1]+x[4][0]),5),'cut by market',round(sq(lambda x:x[1]+x[3][1].get(x[0],x[3][0])),5))
  print(f'\\nTAX SLIPS {tag}, days from {START}, rules as now');E_={}
  for nm,c,oo_ in(('as now',0,o),('same cut for all',1,fl),('cut by market',1,o),('cut by market, double',2,o)):
    for box,oo in(('both',0),('overs only',1)):
      for z in(3,4,5):
        X=[]
        for (d,b),q in D.items():
          if d<START:continue
          for L in shuffled(adj(q,oo_,c),z,5,oo=oo):
            if len(L)==z:X.append((d,)+grade(L,z)+(math.prod(r['f'] for r in L),))
        if len(X)<25:continue
        G=collections.defaultdict(list);[G[a[0]].append(a[2]) for a in X];v=[(sum(a),len(a)) for a in G.values()];b=two([(lambda s:sum(a for a,_ in s)/sum(c for _,c in s))(random.choices(v,k=len(v))) for _ in range(300)]);h=lambda q:f"{100*st.mean(a[1]==z for a in q):.1f}% back {st.mean(a[2] for a in q):.2f}" if len(q)>10 else 'few'
        print(f"  {box:10} {z} {nm:22} slips {len(X):4} said {100*st.mean(a[-1] for a in X):4.1f}% all hit {h(X)} [{b[0]:.2f} to {b[1]:.2f}] legs {100*sum(a[1] for a in X)/z/len(X):.1f} || {h([a for a in X if a[0]<MID])} || {h([a for a in X if a[0]>=MID])}")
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
