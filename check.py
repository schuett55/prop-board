"""Did our rule changes make the app's slips better? Rebuilds every slip type on past games, one rule at a time, from the first rules to today's. Prints totals only.
season: the full season, each sportsbook's closing price taking its turn as Underdog's, judged by 3+ other books. month: Underdog's own last numbers and prices, with 1st quarter and half lines.
The rules were found on these same games, so a gain here is the most to expect, not a promise."""
import os,sys
PART=sys.argv.pop(1) if len(sys.argv)>1 else 'season'
HERE=os.path.dirname(os.path.abspath(__file__));exec(open(HERE+'/deep.py').read().split("OV=lambda r:r['s']=='o'")[0])
OV=lambda r:r['s']=='o'
def share_at(z,pid,tm,D):return [SHR[z].get((pid,tm,d),0)/SHR[z+'n'][tm,d] for d in D]
TC={}
def trap_at(m,pid,tm,l,day):  # trap() in engine.py, from earlier games only
  z={'player_rush_attempts':'c','player_receptions':'t'}.get(m)
  if not z or not l:return 0
  c=(m,pid,tm,day)
  if c not in TC:
    P=PLAY['nfl',pid];T_=SHR[z+'n'];D=[d for d in sorted(P) if d<day and P[d][3]==tm and T_.get((tm,d))];TC[c]=None
    if len(D)>=5:
      v=share_at(z,pid,tm,D);G_=sorted(d for t,d in T_ if t==tm and d<day)[-6:];x=st.mean(T_[tm,d] for d in G_)*(.5*st.mean(v[-3:])+.5*st.mean(v[-10:]))
      if z=='t':n=sum(SHR[z].get((pid,tm,d),0) for d in D[-10:]);k=sum(STAT.get(('nfl',m,pid),{}).get(d,0) for d in D[-10:]);x*=(k+.66*25)/(n+25)
      TC[c]=x
  x=TC[c];return 0 if x is None else int(x>=1.25*l if z=='c' else x<=.75*l)
ez=lambda r:0 if not r['rk'] else (33-2*r['rk'])/31
def prep(r):
  r['raw']=r['f']*r['dec'];r['cold']=r['mk']=='player_reception_yds' and r['hh'] is not None and r['hh']<=.3;r['tp']=trap_at(r['mk'],r['p'],r['t'],r['l'],r['d']);r['ea']='@' in r['mk'];r['hi']=OV(r) and not r['ea'] and r['dec']>1.951
STEPS=('first rules','no soft or streak credit','+ running rule','+ cold receiving rule','+ share trap','now (+ 1.95x cutoff)')
def val(r,k,tn=.037):  # value at step k
  s=1 if OV(r) else -1;h=0 if r['hh'] is None else r['hh']-.5
  if k==0:return r['raw']+s*(.04*h+.037*ez(r))
  return r['raw']+s*tn*min(0,ez(r))-(.07*s if k>=2 and r['ru'] else .07*s if k>=3 and (r['cu'] or r['cold'] and OV(r)) else 0)
def ok(r,k,oo=0):
  if OV(r):return not(k>=4 and r['tp']) and not(oo and (k>=2 and r['ru'] or k>=3 and r['cold']))
  return not oo and (k>=2 and r['ru'] or k>=3 and r['cu'])
def pools(q,k,oo=0,tn=.037,c=None):
  P=[dict(r,v=val(r,k,tn)) for r in q if ok(r,k,oo) and (c is None or c(r))];P.sort(key=lambda r:-r['v'])
  return ([r for r in P if not r['hi']],[r for r in P if r['hi']]) if k>=5 else (P,[])
def best(q,z,k,**a):P,m=pools(q,k,**a);L=fill(P,z) or (fill(P+m,z) if m else None);return [L] if L else []
def shuffled(q,z,k,**a):P,m=pools(q,k,**a);return shuf(P,z) or (shuf(P+m,z) if m else [])
def hot(q,z,k):
  P=[r for r in q if OV(r) and not r['ea'] and r['hh'] is not None and r['hh']>=.6 and r['raw']>=.93 and not(k>=2 and r['ru']) and not(k>=4 and r['tp']) and not(k>=5 and r['hi'])];P.sort(key=lambda r:-(r['raw']+.15*r['hh']));L=fill(P,z);return [L] if L else []
def two(v,n=400,q=(.05,.95)):b=sorted(v);return b[int(q[0]*len(b))],b[min(len(b)-1,int(q[1]*len(b)))]
def table(name,make,z,ks,names=STEPS,base=0,group=None):  # one line per version, then the change against the first one, whole days drawn at random
  R_={}
  for k in ks:R_[k]=[(d,)+grade(L,z) for (d,b),q in D.items() for L in make(q,z,k)]
  print(f'\nCHECK {name}, {z} legs')
  for k in ks:
    x=R_[k]
    if len(x)<(30 if PART=='season' else 10):print(f'  {names[k]:30} too few ({len(x)})');continue
    f=lambda q:f"legs {100*sum(a[1] for a in q)/z/len(q):4.1f} all hit {100*st.mean(a[1]==z for a in q):4.1f} back Std {st.mean(a[2] for a in q):.2f} Flex {st.mean(a[3] for a in q):.2f}" if len(q)>=(15 if PART=='season' else 5) else f'few ({len(q)})'
    G={j:collections.defaultdict(lambda:[0,0,0,0]) for j in(base,k)}
    for j in {base,k}:
      for a in R_[j]:g=G[j][a[0]];g[0]+=1;g[1]+=a[1]/z;g[2]+=a[1]==z;g[3]+=a[2]
    days=sorted(set(G[base])|set(G[k]));B=[]
    for _ in range(500):
      s=random.choices(days,k=len(days));m=[[sum(G[j][d][i] for d in s if d in G[j]) for i in range(4)] for j in(base,k)]
      if m[0][0] and m[1][0]:B.append([100*(m[1][i]/m[1][0]-m[0][i]/m[0][0]) for i in(1,2,3)])
    ch='' if k==base else ' | change: legs %+.1f [%+.1f to %+.1f] all hit %+.1f [%+.1f to %+.1f] back %+.2f [%+.2f to %+.2f]'%tuple(w for i,c in((1,1),(2,1),(3,100)) for w in [(lambda p,o:100*(p-o)/c)(sum(a[i]/(z if i==1 else 1) if i!=2 else a[1]==z for a in x)/len(x) if i!=3 else st.mean(a[2] for a in x),sum(a[1]/z if i==1 else a[1]==z for a in R_[base])/len(R_[base]) if i!=3 else st.mean(a[2] for a in R_[base]))]+[u/c for u in two([b[i-1] for b in B])])
    print(f"  {names[k]:30} slips {len(x):5} pays {st.mean(a[4] for a in x):5.1f}x {f(x)}{ch} || first half {f([a for a in x if a[0]<MID])} || second half {f([a for a in x if a[0]>=MID])}")
def legs(n,q):
  if len(q)<25:return print(f'  {n:44} too few ({len(q)})')
  G=collections.defaultdict(list);[G[r['d'],r['g']].append(r['y']*r['dec']) for r in q];v=[(sum(a),len(a)) for a in G.values()];b=two([(lambda s:sum(a for a,_ in s)/sum(c for _,c in s))(random.choices(v,k=len(v))) for _ in range(300)]);w=lambda q:f"{100*st.mean(r['y'] for r in q):4.1f}/{100*st.mean(1/r['dec'] for r in q):4.1f} ({len(q)})" if len(q)>=(15 if PART=='season' else 5) else f'few ({len(q)})'
  print(f"  {n:44} said {100*st.mean(r['f'] for r in q):4.1f} hit {100*st.mean(r['y'] for r in q):4.1f} needs {100*st.mean(1/r['dec'] for r in q):4.1f} back {st.mean(r['y']*r['dec'] for r in q):.2f} [{b[0]:.2f} to {b[1]:.2f}] bets {len({(r['g'],r['p'],r['mk']) for r in q}):4} | first half {w([r for r in q if r['d']<MID])} | second half {w([r for r in q if r['d']>=MID])}")
def rest(tag):
  print(f'\nCHECK LEGS USED, now, {tag}');U_=[r for q in D.values() for z in(3,4,5) for L in best(q,z,5) for r in L]
  legs('all legs in Best 3 to 5',U_);legs('overs',[r for r in U_ if OV(r)]);legs('unders, running',[r for r in U_ if not OV(r) and r['ru']]);legs('unders, cold receiving',[r for r in U_ if not OV(r) and r['cu']]);legs('full game',[r for r in U_ if not r['ea']]);legs('1st quarter or half',[r for r in U_ if r['ea']]);legs('  1st quarter',[r for r in U_ if '@q1' in r['mk']]);legs('  1st half',[r for r in U_ if '@h1' in r['mk']])
  for a,b in((0,.9),(.9,.95),(.95,1),(1,1.05),(1.05,9)):legs(f'worth {a} to {b} on our score',[r for r in U_ if a<=r['v']<b])
  for m in sorted({r['mk'] for r in U_}):
    for s in 'ou':legs(f"  {T(m.partition('@')[0])}{m[len(m.partition('@')[0]):]} {'over' if s=='o' else 'under'}",[r for r in U_ if r['mk']==m and r['s']==s]) if sum(r['mk']==m and r['s']==s for r in U_)>=40 else None
# possible next changes, all measured against now
ALT_=('now','no tough matchup nudge','double tough nudge','4+ books','5+ books','no rush attempts unders','only legs worth .95+ on price','only legs worth .97+ on price','no 1Q or 1H lines','1Q and 1H overs lose .03','our unders only fill in')
def alt(q,z,k,sh=1):
  a={}
  if k==1:a['tn']=0
  if k==2:a['tn']=.074
  if k==3:a['c']=lambda r:r['n']>=4
  if k==4:a['c']=lambda r:r['n']>=5
  if k==5:a['c']=lambda r:OV(r) or r['mk']!='player_rush_attempts'
  if k==6:a['c']=lambda r:r['raw']>=.95
  if k==7:a['c']=lambda r:r['raw']>=.97
  if k==8:a['c']=lambda r:not r['ea']
  if k==9:q=[dict(r,raw=r['raw']-.03) if r['ea'] and OV(r) else r for r in q]
  if k==10:q=[dict(r,raw=r['raw']-.07) if not OV(r) else r for r in q]
  return shuffled(q,z,5,**a) if sh else best(q,z,5,**a)
def everything(tag):
  for z in(3,4,5):table(f'{tag}: BEST SLIP',best,z,range(6))
  for z in(3,4,5):table(f'{tag}: BEST SLIP AND ITS SHUFFLES',shuffled,z,range(6))
  for z in(3,5):table(f'{tag}: OVERS ONLY BOX WITH SHUFFLES',lambda q,z,k:shuffled(q,z,k,oo=1),z,range(6))
  for z in(3,4,5):table(f'{tag}: PRICE + HOT',hot,z,(0,2,4,5))
  for z in(3,4,5):table(f'{tag}: IDEAS, with shuffles',alt,z,range(len(ALT_)) if PART=='month' else (0,1,2,3,4,5,6,7,10),names=ALT_)
  rest(tag)
if PART=='season':
  for r in Q:prep(r)
  dd=sorted({(r['d'],r['g']) for r in Q});MID=dd[len(dd)//2][0]
  print('CHECK season',len({r['g'] for r in Q}),'games',len({r['d'] for r in Q}),'days, split at',MID,'sides',len(Q));everything('SEASON')
  # the Hail Mary: any number at 40 to 50%, touchdowns 35 to 55%
  H_=[];sp_t=collections.defaultdict(list)
  for gid,g in S['g'].items():
    t0=pd.Timestamp(g['t']);date=t0.tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')];N=collections.defaultdict(lambda:collections.defaultdict(dict));PR={};SPD=[];TOT=[]
    if not A or not H:continue
    for b,mk,p,pt,o,u in g['r']:
      if b=='underdog' or mk.endswith('+') or o is None:continue
      if mk=='spreads' and pt is not None and TM.get(p.split()[-1])==H:SPD.append((abs(ip(o)-.52),pt))
      if mk=='totals' and pt is not None:TOT.append((abs(ip(o)-.52),pt))
      if '@' in mk or mk in('spreads','totals','player_1st_td','player_pass_tds','player_pass_interceptions','player_extra_points_made','player_assists','player_solo_tackles','player_tackles_assists') or 'sacks' in mk:continue
      b=GR.get(b,b)
      if mk=='player_anytime_td':
        if pt in(None,.5) and b not in N[key(p),mk][.5]:N[key(p),mk][.5][b]=ip(o)/(ip(o)+ip(u)) if u else ip(o)*.95;PR[key(p),mk,.5,b]=dc(o)
      elif u is not None and pt is not None and pt%1 and 1<=ip(o)+ip(u)<1.2 and b not in N[key(p),mk][pt]:N[key(p),mk][pt][b]=ip(o)/(ip(o)+ip(u));PR[key(p),mk,pt,b]=dc(o)
    hs=min(SPD)[1] if SPD else None;tot=min(TOT)[1] if TOT else None
    for (k,mk),L_ in N.items():
      w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
      if not w or date not in PLAY.get(('nfl',w[0]),{}):continue
      pid,pos=w[:2];pl=PLAY['nfl',pid];DS=[z for z in sorted(pl) if z<date]
      if len(DS)<6:continue
      op=pl[date][0];tm=A if op==H else H;V=STAT.get(('nfl',mk,pid),{});L=[V.get(z,0) for z in DS[-10:]];rk=rank(mk,pos,op,date);td='td' in mk;fav=0 if hs is None else -hs if tm==H else hs
      try:us=[pl[z][2][0] or 0 for z in DS[-10:]];more=st.mean(us)>0 and st.mean(us[-3:])>=1.1*st.mean(us)
      except (TypeError,IndexError):more=False
      for pt,v in L_.items():
        for b in v:
          o_=[q for c,q in v.items() if c!=b]
          if b not in STAND or len(o_)<3:continue
          f=st.median(o_)
          if not(.35<=f<=.55 if td else .4<=f<=.5):continue
          h=sum(z>pt for z in L);own=(h>=4 if td else h>=len(L)/2)+more+(td and sum(RZ[pid].get(z,0) for z in DS[-5:])>=5);gm=(td and tot is not None and (tot+fav)/2>=26)+(pos=='RB' and fav>=4 and mk in('player_rush_attempts','player_rush_yds','player_anytime_td'))
          H_.append(dict(g=gid,b=b,p=pid,mk=mk,d=date,s='o',dec=PR[k,mk,pt,b],f=f,y=int(V.get(date,0)>pt),l=pt,pos=pos,t=tm,rk=rk,n=len(o_),hh=h/len(L),h=h,own=own,gm=gm,td=td,ru=mk in RU and bool(rk) and rk>=25,cu=False))
  DH=collections.defaultdict(list)
  for r in H_:prep(r);DH[r['d'],r['b']].append(r)
  HN=('first rules','+ no soft credit, 3 rules','+ worth .9 floor','now (+ touchdown spots)')
  def hm(q,z,k):
    C=[]
    for r in q:
      soft=bool(r['rk']) and r['rk']<=8;w=r['own']+r['gm']+(soft and k==0)
      if not(r['own'] or soft and k==0) or k>=1 and (r['ru'] or r['cold'] or r['tp']) or k>=2 and not r['td'] and r['raw']<.9:continue
      form=r['h']>=(4 if r['td'] else 5);C.append(((0 if r['rk'] and r['rk']>=25 else 1 if not soft or k else 3 if form else 2,w,r['raw'],r['hh']),r))
    C.sort(key=lambda x:x[0],reverse=True);bp={}
    for a,r in C:bp.setdefault((r['p'],r['mk']),(a,r))
    C=[r for _,r in bp.values()];ng=len({r['g'] for r in C}) or 1;cap=max(1,-(-z//ng));L=[]
    if k==3:
      for mo in(1,cap):
        for r in C:
          if r['td'] and 2<=r['dec']<=2.6 and r['h']>=4 and len(L)<(1 if z==3 else 2) and all(x['p']!=r['p'] for x in L) and sum(x['g']==r['g'] for x in L)<mo:L.append(r)
    for r in C:
      if len(L)==z:break
      if any(x['p']==r['p'] or tied(x,r) for x in L) or sum(x['mk']==r['mk'] for x in L)>=(1 if z==3 and ng>1 else 2) or sum(x['g']==r['g'] for x in L)>=cap or len(L)==z-1 and len({x['t'] for x in L+[r]})<2:continue
      L.append(r)
    return [L] if len(L)==z else []
  D=DH
  for z in(3,4,5):table('SEASON: HAIL MARY (no 1Q or 1H legs, no injury or weather reasons)',hm,z,range(4),names=HN)
  U_=[r for q in D.values() for z in(3,4,5) for L in hm(q,z,3) for r in L];print('\nCHECK HAIL MARY LEGS, now');legs('all',U_);legs('touchdowns',[r for r in U_ if r['td']]);legs('  2 to 2.6x, scored in 4+',[r for r in U_ if r['td'] and 2<=r['dec']<=2.6 and r['h']>=4]);legs('the rest',[r for r in U_ if not r['td']])
else:
  import offs
  BKS=offs.load();G0=dict(S=S)
  src=open(HERE+'/moves.py').read().split("print('Games',len(U)")[0];src=src[src.index('import hist'):];_y=Q;exec(src);random.seed(7)
  BC=collections.defaultdict(dict)
  for g,R1 in BKS.items():
    for p,mk,b,seg in R1:
      if seg:BC[g,key(p),mk].setdefault(GR.get(b,b),(seg[-1][1],seg[-1][2]))
  NAMEK=collections.defaultdict(dict)
  for gid,g in U.items():
    for p,mk,_ in g['r']:
      for t in(TM.get(g['a'].split()[-1]),TM.get(g['h'].split()[-1])):
        w=WHO.get(('nfl',key(p),t))
        if w:NAMEK[gid][w[0]]=key(p)
  Q=[]
  for x in X:
    mk=x['mk']
    if 'td' in mk or 'sacks' in mk or 'interception' in mk:continue
    B={b:v for b,v in BC.get((x['g'],NAMEK[x['g']].get(x['p']),mk),{}).items()};ea='@' in mk
    if not ea and len(B)<len(x['bk']):B={i:v for i,v in enumerate(x['bk'])}
    for s in 'ou':
      r=fin(x,s)
      if not r:continue
      l=r['l'];N=collections.defaultdict(dict)
      for b,(pt,q) in B.items():N[pt][b]=q
      h=dict(N.get(l,{}))
      if not ea:h.update(moved('nfl',mk,l,N,h))
      if len(h)<3:continue
      f=st.median(h.values());L=x['L'];hh_=sum(z>l for z in L)/len(L) if len(L)>=5 else None;cold=mk=='player_reception_yds' and hh_ is not None and hh_<=.3
      r2=dict(g=x['g'],b='underdog',p=x['p'],mk=mk,d=x['d'],s=s,dec=r['dec'],f=f if s=='o' else 1-f,y=r['y'],hh=hh_,l=l,pos=x['pos'],t=PLAY['nfl',x['p']][x['d']][3],rk=None if ea and False else x['rk'],n=len(h),ru=mk in RU and bool(x['rk']) and x['rk']>=25,cu=cold and any(z>l for z in L[-3:]));prep(r2);Q.append(r2)
  D=collections.defaultdict(list);[D[r['d'],r['b']].append(r) for r in Q];dd=sorted({(r['d'],r['g']) for r in Q});MID=dd[len(dd)//2][0]
  print('CHECK month, Underdog prices',len({r['g'] for r in Q}),'games',len({r['d'] for r in Q}),'days, split at',MID,'sides',len(Q),'early',sum(r['ea'] for r in Q));everything('MONTH')
  print('\nCHECK 1ST QUARTER AND HALF OVERS WITH 3+ BOOKS ON THE NUMBER, all of them')
  EO=[r for r in Q if r['ea'] and OV(r)];legs('all',EO)
  for a,b in((0,.9),(.9,.95),(.95,1),(1,9)):legs(f'worth {a} to {b}',[r for r in EO if a<=r['raw']<b])
  for m in sorted({r['mk'] for r in EO}):legs('  '+m[7:],[r for r in EO if r['mk']==m])
  legs('1Q over .5 catches, usually has one, 1.7x+',[r for r in EO if r['mk']=='player_receptions@q1' and r['l']==.5 and (r['hh'] or 0)>=.5 and r['dec']>=1.695]);legs('the other ones worth .95+',[r for r in EO if r['raw']>=.95 and not(r['mk']=='player_receptions@q1' and r['l']==.5 and (r['hh'] or 0)>=.5 and r['dec']>=1.695)])
  print('\nFULL GAME OVERS WITH 3+ BOOKS, to compare');EF=[r for r in Q if not r['ea'] and OV(r) and not r['hi']]
  for a,b in((0,.9),(.9,.95),(.95,1),(1,9)):legs(f'worth {a} to {b}',[r for r in EF if a<=r['raw']<b])
