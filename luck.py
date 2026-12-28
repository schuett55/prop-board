"""Luck and real chances from every play of the season, teams that keep beating their lines, and full slips on top of the rules live on Dec 28, 2026. Only games before each day, both halves, and scrambled data to count luck. Prints totals only. python luck.py season|month"""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE_+'/check.py').read();assert SRC.count('def everything(tag):')==1
NEW='''
import numpy as np,warnings;warnings.filterwarnings('ignore')
import styletab,playtab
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
  p_,N_=styletab.load();po_={w[0]:w[1] for k,w in WHO.items() if k[0]=='nfl'};T_=styletab.build(p_,N_,po_);get=styletab.asof(T_);P_=playtab.Past(playtab.tables(p_,N_,po_));M_=P_.m
  def one(q):  # one row per bet
    G=collections.defaultdict(list);[G[r['d'],r['g'],r['p'],r['mk']].append(r) for r in q if OV(r) and '@' not in r['mk']];return [dict(v[0],f=st.mean(x['f'] for x in v),y=st.mean(x['y'] for x in v),dec=st.mean(x['dec'] for x in v)) for v in G.values()]
  H1=one(Q0);tm_=collections.defaultdict(list);pl_=collections.defaultdict(list);op_=collections.defaultdict(list)
  for r in H1:
    e=r['y']-r['f'];tm_[r['t'],r['d']].append(e);pl_[r['p'],r['d']].append(e);op_[PLAY['nfl',r['p']][r['d']][0],r['d']].append(e)
  LT=playtab.Past({'T':{k:st.mean(v) for k,v in tm_.items()},'P':{k:st.mean(v) for k,v in pl_.items()},'V':{k:st.mean(v) for k,v in op_.items()}})
  LG={'D xy':P_.M['D xy'],'D xc':P_.M['D xc'],'G xy':P_.M['G xy'],'L st':P_.M['L st'],'L td':P_.M['L td']}
  div=lambda a,b:None if a is None or not b else a/b
  FC={}
  def feats(r):
    c=(r['p'],r['mk'],r['d'],r['l'])
    if c in FC:return FC[c]
    p,d,l,t,m=r['p'],r['d'],r['l'],r['t'],r['mk'];o=PLAY['nfl',p][d][0];F={};s=None;half=max(l,.5)
    W={'player_reception_yds':('R ','xy','y'),'player_receptions':('R ','xc','c'),'player_reception_longest':('R ','xl','big'),'player_rush_yds':('C ','xy','y'),'player_rush_longest':('C ','xy','big'),'player_rush_attempts':('C ','n','n'),'player_pass_yds':('Q ','xy','y'),'player_pass_completions':('Q ','xc','c'),'player_pass_attempts':('Q ','n','n'),'player_longest_completion':('Q ','xl','big'),'player_pass_interceptions':('Q ','near','int')}.get(m)
    if W:
      a,x,y=W;ex=M_(a+x,p,d);ac=M_(a+y,p,d);ex3=M_(a+x,p,d,3,3);F['his real chances against the line']=div(ex,half);F['last 3 games chances against his last 8']=div(ex3,ex)
      if x!='n':F['running over what his plays were worth']=div(ac,ex) if ex and ex>.05 else None
      ly=P_.l(a+y,p,d);
      if ly and sum(ly)>0:F['one big game carries his numbers']=max(ly)/sum(ly)
      if a!='R ' and a!='C ' or a=='R ':
        j,yy=M_(a+'junk',p,d),M_(a+'y',p,d);F['part of his yards from blowouts']=div(j,yy) if yy and yy>5 else None
      else:F['part of his carries from blowouts']=div(M_('C junk',p,d),M_('C n',p,d));F['carries in close games against the line']=div(M_('C close',p,d),half) if m=='player_rush_attempts' else None
      if m in('player_reception_yds','player_rush_yds','player_pass_yds'):F['one long play a game, part of his yards']=div(M_(a+'big',p,d),ac)
      dk={'R ':('D xc','D c') if x=='xc' else ('D xy','D y'),'Q ':('D xc','D c') if x=='xc' else ('D xy','D y'),'C ':('G xy','G y')}[a];dx,dy=M_(dk[0],o,d),M_(dk[1],o,d);F['the defense has been unlucky (gave up more than it should)']=div(dy,dx);F['real chances the defense gives up']=dx
      if ex and dx and x!='n':F['his chances and the defense together, against the line']=ex*dx/P_.M[dk[0]]/half
      if m=='player_pass_interceptions':F['near picks against picks']=None if ex is None else ex-ac
    elif 'kick' in m or 'field' in m or 'extra' in m:
      ks,kt,ls,lt=M_('K st',t,d),M_('K td',t,d),M_('L st',o,d),M_('L td',o,d);F['drives that stall in range']=ks;F['the defense makes drives stall']=ls
      if None not in(ks,kt,ls,lt):F['stalled drives, both']=ks+ls;F['touchdown drives, both']=kt+lt
    F['his team has been beating its lines']=LT.m('T',t,d);F['he has been beating his lines']=LT.m('P',p,d);F['players have been beating their lines on this defense']=LT.m('V',o,d);F['shotgun offense']=get('O shotgun',t,d)
    FC[c]=F;return F
  B1=one(Q);GRP={'catches':{'player_receptions'},'receiving yards':{'player_reception_yds'},'longest catch':{'player_reception_longest'},'rush yards':{'player_rush_yds','player_rush_longest'},'rush attempts':{'player_rush_attempts'},'pass yards':{'player_pass_yds'},'pass attempts and completions':{'player_pass_attempts','player_pass_completions'},'interceptions':{'player_pass_interceptions'},'kickers':{'player_kicking_points','player_field_goals_made','player_extra_points_made'}};GRP['ALL BETS']=set().union(*GRP.values())
  rs=np.random.RandomState(5);out=[];luck=[0]*20;tests=0
  dd_=sorted({r['d'] for r in B1 if any(v is not None for v in feats(r).values())});HF=dd_[int(len(dd_)*.55)]
  def score(v,res,h1):
    ok=~np.isnan(v);o=[]
    if ok.sum()<150:return o
    for lab,a,b in(('third',1/3,2/3),('tenth',.12,.88)):
      lo,hi=np.nanquantile(v,[a,b])
      for nm,m in(('low '+lab,v<=lo),('high '+lab,v>=hi)):
        m=m&ok;n1,n2=(m&h1).sum(),(m&~h1).sum()
        if n1<25 or n2<25:continue
        x,y=res[m&h1].mean(),res[m&~h1].mean();w=res[m];o.append((nm,w.mean(),x,y,w.mean()/(.5/len(w)**.5),len(w)))
    return o
  flag=lambda t:t[2]*t[3]>0 and abs(t[4])>=2.2 and min(abs(t[2]),abs(t[3]))>=.02
  for gn,ms in GRP.items():
    q=[r for r in B1 if r['mk'] in ms]
    if len(q)<150:continue
    mm=collections.defaultdict(list);[mm[r['mk']].append(r['y']-r['f']) for r in q];mm={k:st.mean(v) for k,v in mm.items()}
    res=np.array([r['y']-r['f']-mm[r['mk']] for r in q]);h1=np.array([r['d']<HF for r in q]);FS=[feats(r) for r in q];pid=[r['p'] for r in q];uk=sorted(set(pid),key=str);ix=np.array([uk.index(x) for x in pid])
    for n in sorted({k for f in FS for k in f}):
      v=np.array([np.nan if f.get(n) is None else f[n] for f in FS],float)
      for t in score(v,res,h1):
        tests+=1
        if flag(t):out.append((abs(t[4]),gn,n,t))
      w0=np.array([np.nanmean(v[ix==i]) if (~np.isnan(v[ix==i])).any() else np.nan for i in range(len(uk))])
      for j in range(20):luck[j]+=sum(flag(t) for t in score(w0[rs.permutation(len(uk))][ix],res,h1))
  print(f'LUCK looks {tests}, passed {len(out)}, luck alone passes {st.mean(luck):.1f} (from {min(luck)} to {max(luck)}), halves split at',HF)
  for _,g_,n,t in sorted(out,reverse=True)[:40]:print(f"  LUCK {g_:30} {t[0]:10} {n:60} {100*t[1]:+5.1f} ({100*t[2]:+.1f} then {100*t[3]:+.1f}) z {t[4]:+.1f}, {t[5]} bets")
  print('LUCK the main ideas, whatever they show')
  for gn,n in (('receiving yards','running over what his plays were worth'),('receiving yards','his real chances against the line'),('receiving yards','his chances and the defense together, against the line'),('catches','running over what his plays were worth'),('catches','his real chances against the line'),('rush yards','running over what his plays were worth'),('rush yards','his real chances against the line'),('rush yards','his chances and the defense together, against the line'),('pass yards','running over what his plays were worth'),('pass yards','his real chances against the line'),('longest catch','his real chances against the line'),('rush attempts','carries in close games against the line'),('ALL BETS','part of his yards from blowouts'),('ALL BETS','one big game carries his numbers'),('ALL BETS','his team has been beating its lines'),('ALL BETS','he has been beating his lines'),('kickers','stalled drives, both')):
    q=[(feats(r).get(n),r) for r in B1 if r['mk'] in GRP[gn]];q=[(v,r) for v,r in q if v is not None]
    if len(q)<75:continue
    w=sorted(v for v,_ in q);a,b=w[len(w)//3],w[2*len(w)//3]
    for t,c in((f'low, up to {a:.2f}',lambda v:v<=a),('middle',lambda v:a<v<b),(f'high, from {b:.2f}',lambda v:v>=b)):legs(f'IDEA {gn}: {n}, {t}',[r for v,r in q if c(v)])
  # everything at once: a cautious score learned only from earlier days, on top of the books' chance
  FN=sorted({k for r in H1 for k in feats(r)});MK=sorted({r['mk'] for r in H1})
  def row(r):
    F=feats(r);return [np.nan if F.get(n) is None else F[n] for n in FN]
  XA=np.array([row(r) for r in H1],float);mk=np.array([r['mk'] for r in H1]);Y_=np.array([r['y']-r['f'] for r in H1]);DD=np.array([r['d'] for r in H1]);MDL={}
  def fit(day,lam):
    k=(day,lam)
    if k in MDL:return MDL[k]
    tr=DD<day
    if tr.sum()<1200:MDL[k]=None;return None
    md={};Z=np.zeros_like(XA)
    for m in MK:
      i=tr&(mk==m)
      if i.sum()<60:continue
      mu=np.nanmean(XA[i],0);sd=np.nanstd(XA[i],0);sd[~(sd>0)]=1;md[m]=(mu,sd);Z[mk==m]=np.clip(np.nan_to_num((XA[mk==m]-mu)/sd),-2.5,2.5)
    A_=Z[tr];mb={m:Y_[tr&(mk==m)].sum()/((tr&(mk==m)).sum()+200) for m in MK};yy=Y_[tr]-np.array([mb[m] for m in mk[tr]]);w=np.linalg.solve(A_.T@A_+lam*np.eye(A_.shape[1]),A_.T@yy);MDL[k]=(md,w);return MDL[k]
  days=sorted(set(DD))
  def pred(r,lam=1500):
    d=r['d'];b=fit(min([x for x in days if x>=d],default='2099'),lam)
    if not b or r['mk'] not in b[0] or '@' in r['mk']:return 0.
    mu,sd=b[0][r['mk']];return float(np.clip(np.nan_to_num((np.array(row(r),float)-mu)/sd),-2.5,2.5)@b[1])
  for lam in(500,1500,5000):
    q=[(pred(r,lam),r) for r in B1];q=[(v,r) for v,r in q if v]
    if len(q)<100:continue
    ll=lambda f,y:-(y*math.log(min(.98,max(.02,f)))+(1-y)*math.log(1-min(.98,max(.02,f))));print(f"LEARNED strength {lam}: miss with it {st.mean(ll(r['f']+v,r['y']) for v,r in q):.5f}, books alone {st.mean(ll(r['f'],r['y']) for v,r in q):.5f} (lower is better), {len(q)} bets")
    q.sort(key=lambda x:x[0]);n=len(q)
    for a,b,t in((0,.2,'lowest fifth'),(.2,.8,'middle'),(.8,1,'highest fifth')):legs(f'LEARNED strength {lam}, {t}',[r for v,r in q[int(a*n):int(b*n)]])
  # full slips on top of the live rules
  ob=bias();START=OT_DAYS[int(len(OT_DAYS)*.3)] if PART=='season' else '2026-01-01'
  few=lambda r:OV(r) and r['mk']=='player_rush_yds' and usual(r) is not None and usual(r)[1]<3
  small=lambda r:OV(r) and 'yds' in r['mk'] and '@' not in r['mk'] and r['l']<20
  live=lambda q,oo,z:[r for r in(adj(q,ob,1) if oo else q) if not few(r) and not(small(r) and not(oo and z==5))]
  TMS=sorted({t for t,_ in tm_},key=str);RKC={}
  def trank(t,d):  # 0 coldest to 1 hottest among all teams before that day
    if d not in RKC:
      v=sorted((x,u) for u in TMS for x in [LT.m('T',u,d)] if x is not None);RKC[d]={u:i/max(1,len(v)-1) for i,(x,u) in enumerate(v)} if len(v)>=20 else {}
    return RKC[d].get(t)
  SG={}
  def srank(t,d):
    if d not in SG:v=sorted((x,u) for u in TMS for x in [get('O shotgun',u,d)] if x is not None);SG[d]={u:i/max(1,len(v)-1) for i,(x,u) in enumerate(v)} if len(v)>=20 else {}
    return SG[d].get(t)
  def lose(c,k):return lambda q:[dict(r,f=r['f']-k,raw=(r['f']-k)*r['dec']) if OV(r) and c(r) else r for r in q]
  def drop(c):return lambda q:[r for r in q if not(OV(r) and c(r))]
  hot=lambda x:(lambda r:(trank(r['t'],r['d']) or 0)>=x);catch=lambda r:'reception' in r['mk'];lucky=lambda x:(lambda r:(feats(r).get('running over what his plays were worth') or 0)>=x);thin=lambda r:(feats(r).get('his real chances against the line') or 9)<.85
  VER=(('live now',lambda q:q),('hot third of teams out',drop(hot(.67))),('hot quarter of teams out',drop(hot(.75))),('hot half of teams out',drop(hot(.5))),('hot third loses 2 points',lose(hot(.67),.02)),('hot third loses 4 points',lose(hot(.67),.04)),('cold third out, to compare',drop(lambda r:(lambda v:v is not None and v<=.33)(trank(r['t'],r['d'])))),('middle third out, to compare',drop(lambda r:(lambda v:v is not None and .33<v<.67)(trank(r['t'],r['d'])))),
   ('shotgun third out, catching',drop(lambda r:catch(r) and (srank(r['t'],r['d']) or 0)>=.67)),('lucky 1.2+ out',drop(lucky(1.2))),('thin real chances out',drop(thin)),('learned score added',lambda q:[dict(r,f=r['f']+(v if OV(r) else -v),raw=(r['f']+(v if OV(r) else -v))*r['dec']) for r in q for v in [pred(r)]]))
  LTD=sorted({d for d,_ in D if d>=START});HM_=LTD[len(LTD)//2]
  for box,oo in(('both',0),('overs only',1)):
    for z in(3,4,5):
      LP={kk:live(q,oo,z) for kk,q in D.items() if kk[0]>=START};SL_={nm:{kk:shuffled(mk_(q),z,5,oo=oo) for kk,q in LP.items()} for nm,mk_ in VER}
      for nm,_ in VER:
        X=[];Y=[]
        for kk in LP:a,b=SL_[nm][kk],SL_['live now'][kk];n=min(len(a),len(b));X+=[(kk[0],)+grade(L,z) for L in a[:n]];Y+=[(kk[0],)+grade(L,z) for L in b[:n]]
        if len(X)<25:continue
        G=collections.defaultdict(lambda:[0,0,0])
        for x,y in zip(X,Y):g=G[x[0]];g[0]+=x[2];g[1]+=y[2];g[2]+=1
        v=list(G.values());ci=two([(lambda s:sum(x[0]-x[1] for x in s)/sum(x[2] for x in s))(random.choices(v,k=len(v))) for _ in range(300)]);f=lambda q:f"{100*st.mean(x[1]==z for x in q):.1f}% {st.mean(x[2] for x in q):.2f}" if len(q)>12 else 'few'
        print(f"  SLIPS {box} {z} | {nm:30} | {len(X):4} | {f(X)} vs {f(Y)} | {st.mean(x[2] for x in X)-st.mean(x[2] for x in Y):+.2f} [{ci[0]:+.2f} to {ci[1]:+.2f}] | {f([x for x in X if x[0]<HM_])} vs {f([x for x in Y if x[0]<HM_])} | {f([x for x in X if x[0]>=HM_])} vs {f([x for x in Y if x[0]>=HM_])}")
  sys.exit()
def everything_old(tag):'''
exec(compile(SRC.replace('def everything(tag):',NEW),'check.py','exec'))
