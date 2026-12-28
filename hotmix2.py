"""One hot player at a safer payout mixed into the Overs only box, on top of the rules live on Dec 28, 2026, against a player who is not hot at the same payout. Prints totals only. python hotmix2.py season|month"""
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
  ob=bias();START=OT_DAYS[int(len(OT_DAYS)*.3)] if PART=='season' else '2026-01-01'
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
  A=[r for r in A if r['hh'] is not None and 1.05<=r['dec']<=6]
  few=lambda r:OV(r) and r['mk']=='player_rush_yds' and usual(r) is not None and usual(r)[1]<3
  small=lambda r:OV(r) and 'yds' in r['mk'] and not r['ea'] and r['l']<20
  live=lambda q,oo,z:[r for r in(adj(q,ob,1) if oo else q) if not few(r) and not(small(r) and not(oo and z==5))]
  def mixslips(q,h,z,k,oo,n=5):  # k hot ones, the rest our normal picks, up to n slips that do not repeat much
    P,_=pools(q,5,oo);h=sorted((dict(r,v=r['raw'],HT=1) for r in h),key=lambda r:(-round(r['hh'],2),-r['raw']));o=[];use=collections.Counter()
    for _ in range(n):
      hs=sorted(h,key=lambda r:(use[r['p']],-round(r['hh'],2),-r['raw']));ps=sorted(P,key=lambda r:-(r['v']-.03*use[r['p']]))
      L=fill(hs+ps,z,lambda L,r:sum(bool(x.get('HT')) for x in L)<k if r.get('HT') else sum(bool(x.get('HT')) for x in L)==k)
      if not L or {r['p'] for r in L} in [{r['p'] for r in x} for x in o]:break
      o.append(L)
      for r in L:use[r['p']]+=1
    return o

  LT=sorted({d for d,_ in D if d>=START});HM_=LT[len(LT)//2]
  WHO_=(('hot 7+ of 10',.65,1.01),('hot 8+ of 10',.75,1.01),('NOT hot, 3 to 6 of 10',.25,.65),('anybody',0,1.01));PX=((1.25,1.4),(1.4,1.7),(1.4,1.55),(1.55,1.7),(1.5,1.8),(1.7,1.95));PR=(('any price',0),('worth .9+',.9),('worth .93+',.93))
  for box,oo in(('overs only',1),('both',0)):
    for z in(3,4,5):
      LP={kk:live(q,oo,z) for kk,q in D.items() if kk[0]>=START};BS={kk:shuffled(q,z,5,oo=oo)[:5] for kk,q in LP.items()}
      for a,b in PX:
        for pn,pc in PR:
          for wn,ha,hb in WHO_:
            X=[];Y=[]
            H2=collections.defaultdict(list)
            for r in A:
              if a<=r['dec']<b and ha<=r['hh']<hb and r['raw']>=pc and not r['ru'] and not r['tp'] and not r['cold'] and not few(r):H2[r['d'],r['b']].append(r)
            for kk,q in LP.items():
              h=H2.get(kk)
              if not h:continue
              # not hot ones go by price, hot ones by how hot
              h=h if 'hot ' in wn and 'NOT' not in wn else [dict(r,hh=.5) for r in h]
              m=mixslips(q,h,z,1,oo);n=min(len(m),len(BS[kk]));X+=[(kk[0],)+grade(L,z)+(sum(r['y'] for r in L if r.get('HT')),) for L in m[:n]];Y+=[(kk[0],)+grade(L,z) for L in BS[kk][:n]]
            if len(X)<(60 if PART=='season' else 25):continue
            G=collections.defaultdict(lambda:[0,0,0])
            for x,y in zip(X,Y):g=G[x[0]];g[0]+=x[2];g[1]+=y[2];g[2]+=1
            v=list(G.values());ci=two([(lambda s:sum(x[0]-x[1] for x in s)/sum(x[2] for x in s))(random.choices(v,k=len(v))) for _ in range(300)])
            f=lambda q:f"{100*st.mean(x[1]==z for x in q):.1f}% {st.mean(x[2] for x in q):.2f}" if len(q)>12 else 'few'
            print(f"  HM2 {box} {z} | {a} to {b} | {pn} | {wn} | {len(X)} slips, that leg hit {100*st.mean(x[5] for x in X):.0f}% | {f(X)} pays {st.mean(x[4] for x in X):.1f} vs {f(Y)} pays {st.mean(x[4] for x in Y):.1f} | {st.mean(x[2] for x in X)-st.mean(x[2] for x in Y):+.2f} [{ci[0]:+.2f} to {ci[1]:+.2f}] | {f([x for x in X if x[0]<HM_])} vs {f([x for x in Y if x[0]<HM_])} | {f([x for x in X if x[0]>=HM_])} vs {f([x for x in Y if x[0]>=HM_])}")
  sys.exit()
def everything_old(tag):'''
exec(compile(SRC.replace('def everything(tag):',NEW),'check.py','exec'))
