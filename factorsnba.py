"""NBA: would more books help, and which factors help an over at 40 to 50% (the Buzzer Beater's kind)? His ask, Dec 28, 2026, 9:06 PM. Totals only. python factorsnba.py"""
import subprocess,os
os.makedirs('nbapast',exist_ok=True);subprocess.run(['git','fetch','-q','--depth','1','origin','nbapast'],check=True)
for f in('close','moves'):open(f'nbapast/{f}.json','wb').write(subprocess.run(['git','show',f'FETCH_HEAD:{f}.json'],check=True,capture_output=True).stdout)
import os,sys,json,re,math,random,collections,statistics as st
HERE=os.path.dirname(os.path.abspath(__file__));W='nbawork';os.makedirs(W+'/cache',exist_ok=True)
sys.argv=['engine.py',W];exec(compile(open(HERE+'/engine.py').read().split('# --- what is needed')[0],'engine.py','exec'));nba_periods=lambda b:None
TM=load_nba();TM.update({'Clippers':TM.get('Clippers','LAC')});import nbapast
C=nbapast.load('close');MV=nbapast.load('moves');random.seed(7)
GR={'elabet':'bet99','sevenbet':'bet99','lowvig':'betonlineag','jazzsports':'heritage','ballybet':'betrivers','unibet':'betrivers','betparx':'betrivers','courtside':'draftkings','dst_propbuilder':'betonlineag'};SKIPB={'underdog','kalshi','polymarket','polymarket_us','rebet','sportzino','fliff','thrillzz','onyx','prophetx'}
BX=pd.read_parquet(W+f'/cache/nba{NBAY}.parquet');BX=BX[(BX.season_type.isin([2,3]))&(BX.did_not_play!=True)&(BX.minutes>0)].copy();BX['d']=BX.game_date.astype(str).str[:10];BX['k']=BX.athlete_display_name.map(key)
n_=lambda c:BX[c].astype(float).fillna(0);BX['use']=n_('field_goals_attempted')+.44*n_('free_throws_attempted')+n_('turnovers');BX['fga']=n_('field_goals_attempted');BX['th3']=n_('three_point_field_goals_attempted')
TU=BX.groupby(['team_abbreviation','d']).use.sum().to_dict();IN={};TG=collections.defaultdict(set);ROST=collections.defaultdict(dict)
for r in BX.itertuples():IN[r.k,r.d]=dict(m=float(r.minutes),u=r.use/max(1,TU[r.team_abbreviation,r.d]),f=r.fga,h=r.th3,s=bool(r.starter),t=r.team_abbreviation);TG[r.team_abbreviation].add(r.d);ROST[r.team_abbreviation][r.k]=1
POS={v[0]:v[1] for z,v in WHO.items() if z[0]=='nba'};DAYS=collections.defaultdict(set)
for (s,i),P in PLAY.items():
  if s=='nba':
    for d,x in P.items():DAYS[x[0]].add(d)
SUM=collections.defaultdict(lambda:collections.defaultdict(float))
for (sp,mk,k),V in STAT.items():
  if sp=='nba':
    for d,v in V.items():
      if d in PLAY['nba',k]:SUM[mk,POS.get(k)][PLAY['nba',k][d][0],d]+=v
ALLOW={}
def rank(m,pos,op,day):  # 1 = gives up the most to that position a game, earlier games only, 8+ games
  c=(m,pos,day)
  if c not in ALLOW:
    s=collections.Counter()
    for (t,d),v in SUM[m,pos].items():
      if d<day:s[t]+=v
    n={t:sum(d<day for d in D) for t,D in DAYS.items()};T=[t for t in n if n[t]>=8];ALLOW[c]={t:i+1 for i,t in enumerate(sorted(T,key=lambda t:(-s[t]/n[t],t)))} if len(T)>=28 else {}
  return ALLOW[c].get(op)
OUTC={}
def outs(tm,day):  # regulars (26+ minutes over their last 10, played in the team's last 5 before) who did not play tonight
  if (tm,day) not in OUTC:
    D=sorted(d for d in TG[tm] if d<day)[-5:];n=0;top=0
    for k in ROST[tm]:
      P=sorted(d for d in PLAY['nba',k] if d<day)[-10:]
      if len(P)>=5 and PLAY['nba',k][P[-1]][3]==tm and P[-1] in D and (k,day) not in IN:
        m=st.mean(IN[k,d]['m'] for d in P)
        if m>=26:n+=1;top=max(top,st.mean(IN[k,d]['u'] for d in P))
    OUTC[tm,day]=(n,top)
  return OUTC[tm,day]
def feats(k,d,mk,l,sp_,tot):
  P=PLAY['nba',k];tm=P[d][3];op=P[d][0];D=[z for z in sorted(P) if z<d];V=STAT.get(('nba',mk,k),{});L=[V.get(z,0) for z in D][-10:];o=dict(pos=POS.get(k),tm=tm,L=L,h=sum(x>l for x in L)/len(L) if len(L)>=8 else None,h5=sum(x>l for x in L[-5:]) if len(L)>=5 else None,avg=st.mean(L) if len(L)>=5 else None,rk=rank(mk,POS.get(k),op,d),home=P[d][1],fav=sp_,tot=tot)
  if len(D)>=8:
    a,b=[IN[k,z] for z in D[-3:]],[IN[k,z] for z in D[-10:]];o.update(mn=st.mean(x['m'] for x in b),m3=st.mean(x['m'] for x in a),u10=st.mean(x['u'] for x in b),u3=st.mean(x['u'] for x in a),f10=st.mean(x['f'] for x in b),f3=st.mean(x['f'] for x in a),st=sum(x['s'] for x in a))
  T=sorted(z for z in TG[tm] if z<d);DT=pd.Timestamp(d);o['b2b']=bool(T) and (DT-pd.Timestamp(T[-1])).days==1;o['rest']=(DT-pd.Timestamp(T[-1])).days if T else None;o['back']=len(T)>=3 and bool(D) and D[-1]<T[-2] ;OT=sorted(z for z in TG[op] if z<d);o['ob2b']=bool(OT) and (DT-pd.Timestamp(OT[-1])).days==1;o['out'],o['outu']=outs(tm,d);return o
lt=lambda x:math.log(x+.5);dec=lambda a:1+(a/100 if a>0 else 100/-a)
MAINB={'draftkings','fanduel','betmgm','betrivers','fanatics','hardrock','thescorebet','bovada','novig','pinnacle'}
def books(g,gid=None):  # (player,bet)->{book:{number:(chance,over dec,under dec)}}. The big books keep NBA lines up during games, so their closing lines are missing; the last 30 days get them from the number history
  P=collections.defaultdict(lambda:collections.defaultdict(dict))
  for b,mk,p,pt,o,u in g['r']:
    if b in SKIPB or mk.endswith('+') or mk in('spreads','totals') or o is None or u is None or pt is None or not pt%1:continue
    a,z=ip(o),ip(u)
    if 1<=a+z<1.2:P[key(p),mk][GR.get(b,b)].setdefault(pt,(a/(a+z),dec(o),dec(u)))
  for p,mk,b,seg in (MV.get(gid) or {}).get('b') or []:
    if b in MAINB:P[key(p),mk][b]={seg[-1][1]:(seg[-1][2],0,0)}
  return P
def chance(B,l,mk,skip=None):  # the books' chance at number l, moved there from close numbers
  o=[]
  for b,N in B.items():
    if b==skip:continue
    if l in N:o.append(N[l][0]);continue
    q=[(abs(lt(l)-lt(p)),p,v[0]) for p,v in N.items() if .03<v[0]<.97]
    if q and min(q)[0]<.45:_,p,f=min(q);o.append(1/(1+math.exp(MVK.get(mk,2)*(lt(l)-lt(p))-math.log(f/(1-f)))))
  return (st.median(o),len(o)) if o else (None,0)
R,E=[],[];GM={};used=0;miss=0
for gid,g in C.items():
  if not g.get('r'):continue
  t0=pd.Timestamp(g['t']);d=t0.tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')]
  if not A or not H or d not in TG[H]:miss+=1;continue
  used+=1;S_=collections.defaultdict(list);T_=[]
  for b,mk,p,pt,o,u in g['r']:
    if mk=='spreads' and pt is not None and o is not None and abs(ip(o)-.52)<.03:S_[TM.get(p.split()[-1])].append(pt)
    if mk=='totals' and pt is not None and o is not None and u is not None and abs(ip(o)-.52)<.03:T_.append(pt)
  hs=-st.median(S_[H]) if S_[H] else None;tot=st.median(T_) if T_ else None;GM[gid]=(d,A,H,hs,tot);P=books(g,gid)
  for (k,mk),B in P.items():
    if d not in PLAY.get(('nba',k),{}):continue
    N=collections.Counter(p for v in B.values() for p in v);C_=[p for p in N if N[p]>=3]
    tm=PLAY['nba',k][d][3];fv=None if hs is None else hs if tm==H else -hs;a=STAT.get(('nba',mk,k),{}).get(d,0)
    if C_:
      l=min(C_,key=lambda p:abs(st.median(v[p][0] for v in B.values() if p in v)-.5));v=[x[l][0] for x in B.values() if l in x];R.append(dict(feats(k,d,mk,l,fv,tot),g=gid,d=d,p=k,mk=mk,l=l,f=st.median(v),n=len(v),y=int(a>l)))
    if len(B)>=3:  # each sportsbook's own main number stands in for Underdog, judged by the others
      F=None
      for b,N_ in B.items():
        l=min(N_,key=lambda p:abs(N_[p][0]-.5));q,n=chance(B,l,mk,b)
        if n>=2 and b not in MAINB and N_[l][1]>1.2 and N_[l][2]>1.2:
          F=feats(k,d,mk,l,fv,tot);E.append(dict(F,g=gid,d=d,p=k,mk=mk,l=l,b=b,f=q,n=n,o=N_[l][1],u=N_[l][2],y=int(a>l)))
DD=sorted({(r['d'],r['g']) for r in R});CUT=DD[len(DD)//2][0]
for r in R+E:r['late']=r['d']>=CUT
def boot(Q,v):
  G=collections.defaultdict(list);[G[r['g']].append(v(r)) for r in Q];z=[(sum(x),len(x)) for x in G.values()];b=sorted((lambda s:sum(x for x,_ in s)/sum(n for _,n in s))(random.choices(z,k=len(z))) for _ in range(300));return b[7],b[-8]
LOOKS=[0,0]
def show(n,Q,least=60):
  if len(Q)<least:return
  a,b=[r for r in Q if not r['late']],[r for r in Q if r['late']];D=lambda q:100*(st.mean(r['y'] for r in q)-st.mean(r['f'] for r in q));t=lambda q:f'{D(q):+5.1f} ({len(q)})' if len(q)>=30 else f'  - ({len(q)})';lo,hi=boot(Q,lambda r:r['y']-r['f']);h=len(a)>=30 and len(b)>=30 and D(a)*D(b)>0 and lo*hi>0;LOOKS[0]+=1;LOOKS[1]+=h
  print(f"{n:52} said {100*st.mean(r['f'] for r in Q):4.1f} hit {100*st.mean(r['y'] for r in Q):4.1f} gap {D(Q):+5.1f} [{100*lo:+.1f} to {100*hi:+.1f}] | early {t(a)} | late {t(b)}{'  HOLDS' if h else ''}")
def pay(n,Q,s='o',least=60,k=1):  # money back per $1 at the price shown
  if len(Q)<least:return
  y=lambda r:r['y'] if s=='o' else 1-r['y'];v=lambda r:y(r)*r[s]*k;a,b=[r for r in Q if not r['late']],[r for r in Q if r['late']];lo,hi=boot(Q,v);w=[st.mean(map(v,q)) for q in(a,b) if len(q)>=25];LOOKS[0]+=1
  print(f"{n:52} hit {100*st.mean(map(y,Q)):4.1f} needs {100*st.mean(1/(r[s]*k) for r in Q):4.1f} back {st.mean(map(v,Q)):.2f} [{lo:.2f} to {hi:.2f}] n {len(Q)} bets {len({(r['g'],r['p'],r['mk']) for r in Q})} | early {st.mean(map(v,a)) if len(a)>=25 else 0:.2f} | late {st.mean(map(v,b)) if len(b)>=25 else 0:.2f}{'  BEATS IT' if len(w)==2 and min(w)>1 and lo>1 else ''}")
LB=lambda m:LAB['nba'].get(m,m);MS=sorted({r['mk'] for r in R})
print(f'Games used {used}, not matched {miss}, player bets with 3+ books {len(R)}, book prices judged by others {len(E)}, split at {CUT}')
mt=lambda r:0 if not r['rk'] else 1 if r['rk']<=8 else -1 if r['rk']>=23 else 0

import bookadd
L=[]
for gid,g in C.items():
  if not g.get('r'):continue
  d=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d');P=collections.defaultdict(dict)
  for b,mk,p,pt,o,u in g['r']:
    if b=='underdog' or mk.endswith('+') or mk in('spreads','totals') or o is None or u is None or pt is None or not pt%1:continue
    a,z=ip(o),ip(u)
    if .99<=a+z<1.25 and .2<a/(a+z)<.8:P[key(p),mk,pt].setdefault(b,a/(a+z))
  for p,mk,b,seg in (MV.get(gid) or {}).get('b') or []:
    if b in MAINB:P[key(p),mk,seg[-1][1]][b]=seg[-1][2]
  for (k,mk,pt),v in P.items():
    if d in PLAY.get(('nba',k),{}):L.append((gid,v,int(STAT.get(('nba',mk,k),{}).get(d,0)>pt)))
bookadd.report(L,'NBA')
def S2(n,Q):
  if len(Q)>=60:print('LK NBA',end=' ');show(n,Q)
nn=lambda x:x is not None
F2=(('all',lambda r:True),('3 or 4 books',lambda r:r['n']<5),('5 or 6 books',lambda r:5<=r['n']<7),('7+ books',lambda r:r['n']>=7),('hit in 7+ of 10',lambda r:nn(r['h']) and r['h']>=.7),('hit in 5 or 6',lambda r:nn(r['h']) and .5<=r['h']<.7),('hit in 4 or fewer',lambda r:nn(r['h']) and r['h']<.5),('soft defense',lambda r:mt(r)==1),('tough defense',lambda r:mt(r)==-1),('minutes up 10%+',lambda r:'mn' in r and r['m3']>=1.1*r['mn']),('regular out',lambda r:r['out']>0),('nobody out',lambda r:r['out']==0),('starter, spread 12+',lambda r:nn(r['fav']) and abs(r['fav'])>=12 and r.get('st')==3),('starter, spread under 12',lambda r:nn(r['fav']) and abs(r['fav'])<12 and r.get('st')==3),('30+ minutes',lambda r:r.get('mn',0)>=30),('under 24 minutes',lambda r:0<r.get('mn',0)<24),('second night',lambda r:r['b2b']))
for t,q in(('40 to 50%',[r for r in R if .4<=r['f']<.5]),('50 to 60%',[r for r in R if .5<=r['f']<.6])):
  for n,c in F2:S2(f'{t}, {n}',[r for r in q if c(r)])
  for m in MS:S2(f'{t}, {LB(m)}',[r for r in q if r['mk']==m])
for n,c in F2:
  q=[r for r in E if c(r) and r['f']*r['o']>=1.0]
  if len(q)>=60:print('LK NBA PRICE',end=' ');pay(n+', fair or better price',q)
