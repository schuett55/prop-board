"""The owner's idea, Dec 28, 2026: hot players at a bad price mixed in with our picks to hit more often, at every payout size. Prints totals only. python hotmix.py season|month"""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE_+'/check.py').read();assert SRC.count('def everything(tag):')==1
NEW='''
def everything(tag):
  A=[dict(r) for q in D.values() for r in q if OV(r) and not r['ea']]
  if PART=='season':  # other numbers too, not only the main one, so every payout size is covered
    have={(r['g'],r['p'],r['mk'],r['l'],r['b']) for r in A}
    for gid,g in S['g'].items():
      date=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d');A_,H_=[TM.get(g[x].split()[-1]) for x in('a','h')];N=collections.defaultdict(lambda:collections.defaultdict(dict));PR_={}
      if not A_ or not H_:continue
      for b,mk,p,pt,o,u in g['r']:
        if b=='underdog' or mk.endswith('+') or '@' in mk or mk in('spreads','totals') or 'td' in mk or 'sacks' in mk or o is None or u is None or pt is None or not pt%1 or not 1<=ip(o)+ip(u)<1.2:continue
        b=GR.get(b,b);N[key(p),mk][pt].setdefault(b,ip(o)/(ip(o)+ip(u)));PR_.setdefault((key(p),mk,pt,b),dc(o))
      for (k,mk),L_ in N.items():
        w=WHO.get(('nfl',k,A_)) or WHO.get(('nfl',k,H_))
        if not w or date not in PLAY.get(('nfl',w[0]),{}):continue
        pl=PLAY['nfl',w[0]];V=STAT.get(('nfl',mk,w[0]),{});L=[V.get(z,0) for z in sorted(pl) if z<date][-10:]
        if len(L)<5:continue
        rk=rank(mk,w[1],pl[date][0],date)
        for pt,v in L_.items():
          for b in v:
            o_=[q for c,q in v.items() if c!=b]
            if len(o_)<3 or b not in STAND or (gid,w[0],mk,pt,b) in have:continue
            r=dict(g=gid,b=b,p=w[0],mk=mk,d=date,s='o',dec=PR_[k,mk,pt,b],f=st.median(o_),y=int(V.get(date,0)>pt),hh=sum(z>pt for z in L)/len(L),l=pt,pos=w[1],t=A_ if pl[date][0]==H_ else H_,rk=rk,n=len(o_),ru=mk in RU and bool(rk) and rk>=25,cu=False);prep(r);A.append(r)
  A=[r for r in A if r['hh'] is not None and 1.05<=r['dec']<=6];XB=((1.05,1.25),(1.25,1.4),(1.4,1.55),(1.55,1.7),(1.7,1.8),(1.8,1.95),(1.95,2.3),(2.3,3),(3,6));print('HOTMIX overs',len(A))
  for hn,ha,hb in(('cold 0 to 3 of 10',0,.35),('4 to 5 of 10',.35,.55),('hot 6 to 7 of 10',.55,.75),('hot 8+ of 10',.75,1.01),('all 9 or 10 of 10',.85,1.01)):
    for a,b in XB:legs(f'HOTMIX {hn}, pays {a} to {b}x',[r for r in A if ha<=r['hh']<hb and a<=r['dec']<b])
  for pn,pa,pb in(('bad price, worth under .9',0,.9),('low price, .9 to .93',.9,.93),('okay, .93 to .95',.93,.95),('good, .95+',.95,9)):
    for hn,ha,hb in(('hot 6 to 7',.55,.75),('hot 8+',.75,1.01)):
      for a,b in((1.05,1.4),(1.4,1.7),(1.7,1.95),(1.95,3)):legs(f'HOTPRICE {hn}, {pn}, pays {a} to {b}x',[r for r in A if ha<=r['hh']<hb and pa<=r['raw']<pb and a<=r['dec']<b])
  HB=collections.defaultdict(list)
  for r in A:
    if r['hh']>=.75 and not r['ru'] and not r['tp'] and r['dec']<=1.95:HB[r['d'],r['b']].append(r)
  def mixslips(q,h,z,k,oo,n=5):  # k hot ones, the rest our normal picks, up to n slips that do not repeat much
    P,_=pools(q,5,oo);h=sorted((dict(r,v=r['raw'],HT=1) for r in h),key=lambda r:(-round(r['hh'],2),-r['raw']));o=[];use=collections.Counter()
    for _ in range(n):
      hs=sorted(h,key=lambda r:(use[r['p']],-round(r['hh'],2),-r['raw']));ps=sorted(P,key=lambda r:-(r['v']-.03*use[r['p']]))
      L=fill(hs+ps,z,lambda L,r:sum(bool(x.get('HT')) for x in L)<k if r.get('HT') else sum(bool(x.get('HT')) for x in L)==k)
      if not L or {r['p'] for r in L} in [{r['p'] for r in x} for x in o]:break
      o.append(L)
      for r in L:use[r['p']]+=1
    return o
  VER=[]
  for a,b in((1.05,1.25),(1.25,1.4),(1.4,1.55),(1.55,1.7),(1.7,1.95),(1.05,1.95)):
    for pn,c in(('any price',lambda r:1),('bad price',lambda r:r['raw']<.93),('fair price .93+',lambda r:r['raw']>=.93)):VER.append((f'pays {a} to {b}, {pn}',a,b,c))
  for box,oo in(('both',0),('overs only',1)):
    for z in(3,4,5):
      BASE_={kk:shuffled(q,z,5,oo=oo)[:5] for kk,q in D.items()}
      for k in(1,2,3) if z==5 else (1,2):
        for nm,a,b,c in VER:
          X=[];Y=[]
          for kk,q in D.items():
            h=[r for r in HB.get(kk,()) if a<=r['dec']<b and c(r)]
            if len(h)<k:continue
            m=mixslips(q,h,z,k,oo);n=min(len(m),len(BASE_[kk]));X+=[(kk[0],)+grade(L,z) for L in m[:n]];Y+=[(kk[0],)+grade(L,z) for L in BASE_[kk][:n]]
          if len(X)<(60 if PART=='season' else 25):continue
          G=collections.defaultdict(lambda:[0,0,0])
          for x,y in zip(X,Y):g=G[x[0]];g[0]+=x[2];g[1]+=y[2];g[2]+=1
          v=list(G.values());ci=two([(lambda s:sum(x[0]-x[1] for x in s)/sum(x[2] for x in s))(random.choices(v,k=len(v))) for _ in range(200)])
          h_=lambda q:f"hit {100*st.mean(x[1]==z for x in q):4.1f}% back {st.mean(x[2] for x in q):.2f} flex {st.mean(x[3] for x in q):.2f}" if len(q)>12 else 'few'
          print(f"  MIXED {box:10} {z} legs, {k} hot, {nm:28} slips {len(X):4} pays {st.mean(x[4] for x in X):5.1f}x {h_(X)} vs now {st.mean(x[4] for x in Y):5.1f}x {h_(Y)} change {st.mean(x[2] for x in X)-st.mean(x[2] for x in Y):+.2f} [{ci[0]:+.2f} to {ci[1]:+.2f}] || {h_([x for x in X if x[0]<MID])} vs {h_([x for x in Y if x[0]<MID])} || {h_([x for x in X if x[0]>=MID])} vs {h_([x for x in Y if x[0]>=MID])}")
  sys.exit()
def everything_old(tag):'''
exec(compile(SRC.replace('def everything(tag):',NEW),'check.py','exec'))
