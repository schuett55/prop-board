"""Three new ideas, Dec 27, 2026, the owner's ask to keep digging. pairs: which legs in one game win together more than chance, on closing lines. timing: is Underdog better value a day out, in the morning or at kickoff. model: a learned score against our rules, trained before Nov 26 and tried on Underdog's own prices after. Prints totals only."""
import os,sys,textwrap
HERE=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE+'/check.py').read();WHICH=sys.argv[1]
exec(SRC.split("if PART=='season':")[0]);SEASON=[r for r in full]
if WHICH!='pairs':PART='month';exec(textwrap.dedent(SRC.split("\nelse:\n")[1].split("  print('CHECK month")[0]))
SH={'player_pass_yds':'pass yds','player_pass_attempts':'pass att','player_pass_completions':'completions','player_pass_tds':'pass TDs','player_pass_interceptions':'INTs','player_rush_yds':'rush yds','player_rush_attempts':'rush att','player_reception_yds':'rec yds','player_receptions':'catches','player_rush_reception_yds':'rush+rec','player_kicking_points':'kick pts','player_field_goals_made':'FGs','player_extra_points_made':'XPs','player_tackles_assists':'tackles','player_solo_tackles':'solo tackles'}
def pairs():
  G=collections.defaultdict(list);TOTS={}
  for gid,g in S['g'].items():
    date=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')]
    if not A or not H:continue
    sp,to=[],[]
    for b,mk,p,pt,o,u in g['r']:
      if pt is None or o is None or b=='underdog':continue
      if mk=='spreads' and TM.get(p.split()[-1])==H:sp.append((abs(ip(o)-.52),pt))
      if mk=='totals':to.append((abs(ip(o)-.52),pt))
    s=GS.get(('nfl',H,date,''))
    if s and sp and to:
      h_,t_=min(sp)[1],min(to)[1]
      if s[0]+s[1]!=t_:G[gid].append(dict(p='T',t=None,role='GAME TOTAL',f=.5,y=int(s[0]+s[1]>t_),d=date))
      if s[0]+h_!=s[1]:
        c=int(s[0]+h_>s[1]);G[gid]+=[dict(p='SH',t=H,role='TEAM COVERS',f=.5,y=c,d=date),dict(p='SA',t=A,role='TEAM COVERS',f=.5,y=1-c,d=date)]
  for r in SEASON:
    if r['mk'] not in SH or not .38<=r['f']<=.62:continue
    t=PLAY['nfl',r['p']][r['d']][3];pos='DEF' if 'tackle' in r['mk'] else 'K' if r['mk'] in KICK else r['pos'];G[r['g']].append(dict(p=r['p'],t=t,role=f"{pos} {SH[r['mk']]}",f=r['f'],y=r['y'],d=r['d']))
  B=collections.defaultdict(list);[B[r['role']].append(r['y']) for v in G.values() for r in v];B={k:st.mean(v) for k,v in B.items()};P=collections.defaultdict(list)
  for gid,v in G.items():
    v.sort(key=lambda r:r['role'])
    for i,a in enumerate(v):
      for b in v[i+1:]:
        if a['p']==b['p'] or {a['p'],b['p']}=={'SH','SA'}:continue
        rel='' if a['t'] is None or b['t'] is None else 'same team' if a['t']==b['t'] else 'opponents';P[a['role'],b['role'],rel].append((gid,a['d'],a['y'],b['y'],B[a['role']],B[b['role']]))
  dd=sorted({x[1] for v in P.values() for x in v});MID=dd[len(dd)//2];O=[]
  for k,v in P.items():
    if len({x[0] for x in v})<60 or len(v)<70:continue
    # both over against what the two hit rates multiply to; and both under
    c=lambda q:st.mean((x[2]-x[4])*(x[3]-x[5]) for x in q);p,q_=v[0][4],v[0][5];lo=1+c(v)/(p*q_);lu=1+c(v)/((1-p)*(1-q_));lm=1-c(v)/(p*(1-q_))
    a,z=[x for x in v if x[1]<MID],[x for x in v if x[1]>=MID];g=collections.defaultdict(list);[g[x[0]].append((x[2]-x[4])*(x[3]-x[5])) for x in v];w=[(sum(m),len(m)) for m in g.values()];b=two([(lambda s:sum(m for m,_ in s)/sum(n for _,n in s))(random.choices(w,k=len(w))) for _ in range(500)],q=(.025,.975))
    O.append((c(v),k,len(v),len(g),lo,lu,lm,c(a) if len(a)>=25 else None,c(z) if len(z)>=25 else None,b,p,q_))
  print('PAIRS types looked at',len(O),'games',len(G),'split at',MID,'(about',round(len(O)*.05),'would look real by luck)')
  for t,q in(('WIN TOGETHER, both overs or both unders',sorted(O,reverse=True)[:34]),('ONE OVER WITH THE OTHER UNDER',sorted(O)[:22])):
    print(t)
    for c,k,n,ng,lo,lu,lm,a,z,b,p,q_ in q:
      held=a is not None and z is not None and a*z>0 and b[0]*b[1]>0
      print(f"  {k[0]:20} + {k[1]:20} {k[2]:10} pairs {n:5} games {ng:3} both over {100*(lo-1):+4.0f}% both under {100*(lu-1):+4.0f}% split {100*(lm-1):+4.0f}% | halves {100*(a or 0)/(p*q_):+4.0f} {100*(z or 0)/(p*q_):+4.0f} | range {100*b[0]/(p*q_):+4.0f} to {100*b[1]/(p*q_):+4.0f}{'  HOLDS' if held else ''}")
def timing():
  BK=collections.defaultdict(list)
  for g,R1 in BKS.items():
    for p,mk,b,seg in R1:BK[g,key(p),mk].append((GR.get(b,b),seg))
  at=lambda seg,h:next((s for s in reversed(seg) if s[0]>=h),None);H_=(24,16,9,5,3,1.5,.75,.2);ALL={}
  for h in H_:
    o=[]
    for x in X:
      mk=x['mk']
      if '@' in mk or 'td' in mk or 'sacks' in mk or 'interception' in mk:continue
      i=max((i for i,z in enumerate(x['seg']) if z[0]>=h),default=None)
      if i is None:continue
      l=x['seg'][i][1];N=collections.defaultdict(dict)
      for b,seg in BK.get((x['g'],NAMEK[x['g']].get(x['p']),mk),[]):
        z=at(seg,h)
        if z:N[z[1]][b]=z[2]
      e=dict(N.get(l,{}));e.update(moved('nfl',mk,l,N,e))
      if len(e)<3:continue
      f=st.median(e.values());L=x['L'];hh_=sum(z>l for z in L)/len(L) if len(L)>=5 else None;cold=mk=='player_reception_yds' and hh_ is not None and hh_<=.3
      for s in 'ou':
        r=rec(x,i,s)
        if r:q=dict(g=x['g'],b='underdog',p=x['p'],mk=mk,d=x['d'],s=s,dec=r['dec'],f=f if s=='o' else 1-f,y=r['y'],hh=hh_,l=l,pos=x['pos'],t=PLAY['nfl',x['p']][x['d']][3],rk=x['rk'],n=len(e),ru=mk in RU and bool(x['rk']) and x['rk']>=25,cu=cold and any(z>l for z in L[-3:]),end=x['seg'][-1][1]);prep(q);o.append(q)
    ALL[h]=o
  print('TIMING full game lines with 3+ books, Underdog price against the books at that moment, split at',MID)
  for nm,c in(('every over',OV),('overs worth .95+',lambda r:OV(r) and r['raw']>=.95 and not r['hi']),('overs worth .97+',lambda r:OV(r) and r['raw']>=.97 and not r['hi']),('our two unders',lambda r:not OV(r) and (r['ru'] or r['cu'])),('picks our slips could use, score .97+',lambda r:ok(r,5) and not r['hi'] and val(r,5)>=.97)):
    print(' ',nm)
    for h in H_:
      q=[r for r in ALL[h] if c(r)];legs(f'  {h:g} hours before',q)
      if len(q)>=25:m=[(r['end']-r['l'])*(1 if OV(r) else -1) for r in q];print(f"      Underdog's number later moved our way {100*st.mean(a>0 for a in m):.0f}%, against us {100*st.mean(a<0 for a in m):.0f}%")
  global D
  for z in(3,5):
    print(f'  best slip and shuffles, {z} legs, built at that moment')
    for h in H_:
      D=collections.defaultdict(list);[D[r['d'],r['b']].append(r) for r in ALL[h]];R_=[(d,)+grade(L,z) for (d,b),q in D.items() for L in shuffled(q,z,5)]
      if len(R_)>=30:print(f"    {h:g} hours before: slips {len(R_)} days {len({x[0] for x in R_})} legs hit {100*sum(x[1] for x in R_)/z/len(R_):.1f} all hit {100*st.mean(x[1]==z for x in R_):.1f} back Std {st.mean(x[2] for x in R_):.2f} Flex {st.mean(x[3] for x in R_):.2f}")
def model():
  import numpy as np
  MKS_=sorted({r['mk'] for r in SEASON if r['mk'] not in('player_sacks',)});lg=lambda p:math.log(p/(1-p))
  def fx(r,hh_,n):
    m=r['mk'];rk=r['rk'];tough=max(0,(rk-24)/8) if rk else 0;soft=max(0,(9-rk)/8) if rk else 0;h=0 if hh_ is None else hh_-.5;run=m in RU;ca=m in CAT;pa=m in PASS
    return [1,lg(min(.9,max(.1,r['f_']))),h,h*run,h*ca,h*pa,tough,tough*run,tough*ca,tough*pa,soft,soft*run,soft*ca,soft*pa,float(hh_ is not None and hh_<=.3),float(hh_ is not None and hh_<=.3 and m=='player_reception_yds'),r['tp'],min(n,9)/9,math.log(r['l']+1)/5]+[float(m==k) for k in MKS_]+[float(r['pos']==k) for k in('QB','RB','WR','TE')]
  for r in SEASON:r['f_']=r['f'];r['tp']=trap_at(r['mk'],r['p'],PLAY['nfl',r['p']][r['d']][3],r['l'],r['d'])
  TR=[r for r in SEASON if r['d']<NEW_ and r['mk'] in MKS_];TE_=[r for r in SEASON if r['d']>=NEW_ and r['mk'] in MKS_];mat=lambda q,k='h':np.array([fx(r,r.get(k),r['n']) for r in q],float)
  Xt,yt,ot=mat(TR),np.array([r['y'] for r in TR],float),np.array([lg(r['f']) for r in TR]);mu_,sd=Xt.mean(0),Xt.std(0);sd[sd==0]=1
  def fit(X_,y,o,lam):
    Z=(X_-mu_)/sd;Z[:,0]=1;w=np.zeros(Z.shape[1]);P_=np.eye(Z.shape[1])*lam;P_[0,0]=1
    for _ in range(25):
      p=1/(1+np.exp(-(o+Z@w)));g=Z.T@(y-p)-P_@w;H=(Z*(p*(1-p))[:,None]).T@Z+P_;w+=np.linalg.solve(H,g)
    return w
  pr=lambda X_,o,w:(lambda Z:1/(1+np.exp(-(o+Z@w))))(np.concatenate([np.ones((len(X_),1)),((X_-mu_)/sd)[:,1:]],1));ll=lambda y,p:-np.mean(y*np.log(p)+(1-y)*np.log(1-p))
  days=sorted({r['d'] for r in TR});cv={}
  for lam in(30,100,300,1000,3000):  # chosen on the training weeks only, later weeks from earlier ones
    e=[]
    for a in(.4,.55,.7,.85):
      c0,c1=days[int(a*len(days))],days[min(len(days)-1,int((a+.15)*len(days)))];i=np.array([r['d']<c0 for r in TR]);j=np.array([c0<=r['d']<=c1 for r in TR]);w=fit(Xt[i],yt[i],ot[i],lam);e.append(ll(yt[j],pr(Xt[j],ot[j],w))-ll(yt[j],1/(1+np.exp(-ot[j]))))
    cv[lam]=float(np.mean(e))
  lam=min(cv,key=cv.get);w=fit(Xt,yt,ot,lam);print('MODEL trained on',len(TR),'lines before',NEW_,'| miss against the books alone by strength',{k:round(v,5) for k,v in cv.items()},'picked',lam)
  Xe,ye,oe=mat(TE_),np.array([r['y'] for r in TE_],float),np.array([lg(r['f']) for r in TE_]);pe=pr(Xe,oe,w);fe=1/(1+np.exp(-oe));print(f'  new games, {len(TE_)} closing lines: miss books {ll(ye,fe):.5f} learned {ll(ye,pe):.5f} books less {1-0:.0f}: flat 2.5 point cut on overs {ll(ye,np.clip(fe-.025,.05,.95)):.5f}')
  nm=['base','price','hot','hot run','hot catch','hot pass','tough','tough run','tough catch','tough pass','soft','soft run','soft catch','soft pass','cold','cold rec yds','share trap','books','size of line']+MKS_+['QB','RB','WR','TE'];o_=sorted(range(1,len(nm)),key=lambda i:-abs(w[i]));print('  what it leaned on (plus helps the over):',', '.join(f'{nm[i]} {w[i]:+.3f}' for i in o_[:14]))
  # on Underdog's own prices
  QQ=[r for r in Q if not r['ea'] and r['mk'] in MKS_]
  for r in QQ:r['f_']=r['f'] if OV(r) else 1-r['f']
  Xu=np.array([fx(r,r['hh'],r['n']) for r in QQ],float);pu=pr(Xu,np.array([lg(min(.97,max(.03,r['f_']))) for r in QQ]),w)
  for r,p in zip(QQ,pu):r['lp']=float(p if OV(r) else 1-p)
  global D
  print('  best legs a day, Underdog prices, one bet a player')
  def top(sc,c,per):
    o=[];K=collections.defaultdict(list);[K[r['d']].append(r) for r in QQ if c(r)]
    for d,q in K.items():
      seen=set();n=max(3,round(per*len({r['g'] for r in q})))
      for r in sorted(q,key=lambda r:-sc(r)):
        if r['p'] in seen:continue
        seen.add(r['p']);o.append(r)
        if len(seen)==n:break
    return o
  V_=(('our score, our rules',lambda r:val(r,5),lambda r:ok(r,5) and not r['hi']),('price only, overs under 1.95x',lambda r:r['raw'],lambda r:OV(r) and not r['hi']),('learned, our rules on what may enter',lambda r:r['lp']*r['dec'],lambda r:ok(r,5) and not r['hi']),('learned, overs only',lambda r:r['lp']*r['dec'],lambda r:OV(r) and not r['hi']),('learned, any over or under',lambda r:r['lp']*r['dec'],lambda r:not r['hi']),('learned, any under',lambda r:r['lp']*r['dec'],lambda r:not OV(r)),('half ours, half learned',lambda r:val(r,5)+r['lp']*r['dec'],lambda r:ok(r,5) and not r['hi']))
  for per in(1,2,4):
    print(f'  best {per} a game')
    for n,s,c in V_:legs('  '+n,top(s,c,per))
  for z in(3,4,5):
    print(f'  best slip and shuffles, {z} legs')
    for n,s,c in V_:
      R_=[]
      K=collections.defaultdict(list);[K[r['d']].append(dict(r,v=s(r))) for r in QQ if c(r)]
      for d,q in K.items():
        k=st.median(sorted((r['v'] for r in q),reverse=True)[:24])-.95;R_+=[(d,)+grade(L,z) for L in shuf(sorted([dict(r,v=r['v']-k) for r in q],key=lambda r:-r['v']),z)]
      if R_:print(f"    {n:40} slips {len(R_):3} legs {100*sum(x[1] for x in R_)/z/len(R_):4.1f} all hit {100*st.mean(x[1]==z for x in R_):4.1f} back Std {st.mean(x[2] for x in R_):.2f} Flex {st.mean(x[3] for x in R_):.2f}")
{'pairs':pairs,'timing':timing,'model':model}[WHICH]()
