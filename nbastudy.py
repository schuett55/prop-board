"""NBA rules tested on every finished game this season (nbapast.py saved them). Prints totals only, never names, picks or odds.
"said" = the sportsbooks' chance, "hit" = what happened, "needs" = break-even at the price. Every feature uses earlier games only. HOLDS = same direction in both halves of the season and outside the noise."""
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
print('\n1 EVERY OVER');show('all overs',R);[show('  '+LB(m),[r for r in R if r['mk']==m]) for m in MS];[show(f'  {p}',[r for r in R if r['pos']==p]) for p in 'GFC']
print('\n2 MATCHUP, 8 softest and 8 toughest');K=[r for r in R if r['rk']]
for n,t in(('soft',1),('average',0),('tough',-1)):
  show(n,[r for r in K if mt(r)==t])
for n,c in(('softest 4',lambda r:r['rk']<=4),('toughest 4',lambda r:r['rk']>=27)):show(n,[r for r in K if c(r)])
for n,t in(('soft',1),('tough',-1)):
  for m in MS:show(f'  {LB(m)}, {n}',[r for r in K if r['mk']==m and mt(r)==t])
  for p in 'GFC':show(f'  {p}, {n}',[r for r in K if r['pos']==p and mt(r)==t])
print('\n3 FORM')
for n,c in(('over in 6+ of 10',lambda r:r['h']>=.6),('8+ of 10',lambda r:r['h']>=.8),('4 or 5',lambda r:.3<r['h']<.6),('3 or fewer',lambda r:r['h']<=.3),('1 or none',lambda r:r['h']<=.1),('over in all of last 5',lambda r:r['h5']==5),('none of last 5',lambda r:r['h5']==0),('average 10%+ over the line',lambda r:r['avg']>=1.1*r['l']),('average 10%+ under',lambda r:r['avg']<=.9*r['l'])):show(n,[r for r in R if r['h'] is not None and c(r)])
for m in MS:show(f'  {LB(m)}, hot 6+',[r for r in R if r['mk']==m and (r['h'] or 0)>=.6]);show(f'  {LB(m)}, cold 0-3',[r for r in R if r['mk']==m and r['h'] is not None and r['h']<=.3])
for n,c in(('hot and soft',lambda r:r['h']>=.6 and mt(r)==1),('hot and tough',lambda r:r['h']>=.6 and mt(r)==-1),('cold and soft',lambda r:r['h']<=.3 and mt(r)==1),('cold and tough',lambda r:r['h']<=.3 and mt(r)==-1)):show(n,[r for r in K if r['h'] is not None and c(r)])
print('\n4 MINUTES AND SHOT SHARE, last 3 against last 10');M_=[r for r in R if 'mn' in r]
for n,c in(('minutes up 10%+',lambda r:r['m3']>=1.1*r['mn']),('minutes up 20%+',lambda r:r['m3']>=1.2*r['mn']),('minutes down 10%+',lambda r:r['m3']<=.9*r['mn']),('minutes down 20%+',lambda r:r['m3']<=.8*r['mn']),('share of the offense up 15%+',lambda r:r['u3']>=1.15*r['u10']),('share down 15%+',lambda r:r['u3']<=.85*r['u10']),('shots up 20%+',lambda r:r['f3']>=1.2*r['f10']),('shots down 20%+',lambda r:r['f3']<=.8*r['f10']),('shots up, but cold (0-3 of 10)',lambda r:r['f3']>=1.15*r['f10'] and r['h'] is not None and r['h']<=.3),('hot on fewer shots',lambda r:r['f3']<=.9*r['f10'] and (r['h'] or 0)>=.6),('plays under 24 minutes',lambda r:r['mn']<24),('24 to 30',lambda r:24<=r['mn']<30),('30 to 34',lambda r:30<=r['mn']<34),('34+',lambda r:r['mn']>=34),('off the bench',lambda r:r['st']==0),('starter',lambda r:r['st']==3),('star, 28%+ of the offense',lambda r:r['u10']>=.28)):
  show(n,[r for r in M_ if c(r)]);show('  points only, '+n,[r for r in M_ if c(r) and r['mk']=='player_points'])
print('\n5 SPREAD, TOTAL, REST, HOME, SOMEONE OUT')
nn=lambda x:x is not None
for n,c in(('favored by 10+',lambda r:nn(r['fav']) and r['fav']>=10),('favored by 5 to 9.5',lambda r:nn(r['fav']) and 5<=r['fav']<10),('close, under 5',lambda r:nn(r['fav']) and abs(r['fav'])<5),('underdog by 5 to 9.5',lambda r:nn(r['fav']) and -10<r['fav']<=-5),('underdog by 10+',lambda r:nn(r['fav']) and r['fav']<=-10),('spread 12+, either side',lambda r:nn(r['fav']) and abs(r['fav'])>=12),('spread 12+, starters',lambda r:nn(r['fav']) and abs(r['fav'])>=12 and r.get('st')==3),('spread 12+, bench',lambda r:nn(r['fav']) and abs(r['fav'])>=12 and r.get('st')==0),('total 238+',lambda r:nn(r['tot']) and r['tot']>=238),('total under 222',lambda r:nn(r['tot']) and r['tot']<222),('home',lambda r:r['home']),('away',lambda r:not r['home']),('second night in a row',lambda r:r['b2b']),('  30+ minutes, second night',lambda r:r['b2b'] and r.get('mn',0)>=30),('other team on a second night',lambda r:r['ob2b'] and not r['b2b']),('3+ days rest',lambda r:nn(r['rest']) and r['rest']>=4),('first game back after missing 2+',lambda r:r['back']),('a regular out',lambda r:r['out']>=1),('two or more regulars out',lambda r:r['out']>=2),('a big scorer out (24%+ of the offense)',lambda r:r['outu']>=.24),('nobody out',lambda r:r['out']==0)):
  show(n,[r for r in R if c(r)])
  for m in('player_points','player_rebounds','player_assists','player_threes'):show(f'  {LB(m)}, {n}',[r for r in R if r['mk']==m and c(r)],100)
print('\n6 REAL PRICES, each sportsbook standing in for Underdog, judged by 3+ others, moved to its number')
val=lambda r,s='o':(r['f'] if s=='o' else 1-r['f'])*r[s]
for s,sn in(('o','over'),('u','under')):
  pay(f'every {sn}',E,s)
  for a,b in((0,.88),(.88,.91),(.91,.93),(.93,.95),(.95,.97),(.97,1),(1,1.04),(1.04,9)):pay(f'  {sn}, worth {a} to {b} (value .5373 scale x)',[r for r in E if a<=val(r,s)<b],s)
  for a,b in((1.2,1.6),(1.6,1.75),(1.75,1.85),(1.85,1.95),(1.95,2.1),(2.1,9)):pay(f'  {sn} paying {a} to {b}x',[r for r in E if a<=r[s]<b],s)
  G_=[r for r in E if val(r,s)>=.97]
  for m in MS:pay(f'  {sn}, worth .97+, {LB(m)}',[r for r in G_ if r['mk']==m],s)
  for a,b in((1.2,1.75),(1.75,1.85),(1.85,1.95),(1.95,2.1),(2.1,9)):pay(f'  {sn}, worth .97+, paying {a} to {b}x',[r for r in G_ if a<=r[s]<b],s)
  for n,c in(('soft',lambda r:mt(r)==1),('tough',lambda r:mt(r)==-1),('hot 6+',lambda r:(r['h'] or 0)>=.6),('cold 0-3',lambda r:nn(r['h']) and r['h']<=.3),('5+ books',lambda r:r['n']>=5),('7+ books',lambda r:r['n']>=7)):pay(f'  {sn}, worth .97+, {n}',[r for r in G_ if c(r)],s)
SMB={'bet99','tonybet','betonlineag','onexbet','stoiximan','superbet_ro'}
print('\n7 WHAT THE APP ADDS: best 10% of near-even overs each day, by scoring rule')
ez=lambda r:0 if not r['rk'] else (31-2*r['rk'])/29
RU={'price only':lambda r:0,'+ matchup .037 (now)':lambda r:.037*ez(r),'+ form .04 (now)':lambda r:.04*((r['h'] if nn(r['h']) else .5)-.5),'+ both (the app now)':lambda r:.037*ez(r)+.04*((r['h'] if nn(r['h']) else .5)-.5),'+ tough only':lambda r:.037*min(0,ez(r)),'+ double matchup':lambda r:.074*ez(r),'- form (cold better)':lambda r:-.04*((r['h'] if nn(r['h']) else .5)-.5)}
for top in(.05,.1,.2):
  for n,w in RU.items():
    O=[];Dd=collections.defaultdict(list);[Dd[r['d']].append(r) for r in E if .45<=r['f']<=.6 and r['b'] in SMB]
    for d,q in Dd.items():
      q=sorted(q,key=lambda r:-(val(r)+w(r)));sn=set();k=0
      for r in q:
        if (r['p'],r['mk']) in sn:continue
        sn.add((r['p'],r['mk']));O.append(r);k+=1
        if k>=max(3,int(top*len({(z['p'],z['mk']) for z in q}))):break
    pay(f'top {int(100*top)}% a day, {n}',O)
print('\n8 WHOLE SLIPS, one player a game, six sportsbooks standing in, Standard')
SMB={'bet99','tonybet','betonlineag','onexbet','stoiximan','superbet_ro'}
BP={3:6.5/1.87**3,4:12/1.87**4,5:20/1.87**5}
def slip(q,z,sc,cap=1):
  L=[]
  for s,r in q:
    if all(x['p']!=r['p'] and x['g']!=r['g'] for x in L) and sum(x['mk']==r['mk'] for x in L)<2:L.append(r)
    if len(L)==z:return L
for z in(3,4,5):
  for n,w,flt in(('price only',RU['price only'],lambda r:1),('the app now',RU['+ both (the app now)'],lambda r:1),('now, nothing over 1.95x',RU['+ both (the app now)'],lambda r:r['o']<=1.95),('price only, nothing over 1.95x',RU['price only'],lambda r:r['o']<=1.95),('matchup only',RU['+ matchup .037 (now)'],lambda r:1),('form only',RU['+ form .04 (now)'],lambda r:1)):
    T=[]
    for (d,b) in sorted({(r['d'],r['b']) for r in E if r['b'] in SMB}):
      q=sorted(((val(r)+w(r),i,r) for i,r in enumerate(E) if 0),key=lambda x:-x[0]) if 0 else sorted(((val(r)+w(r),r) for r in BYD[d,b] if flt(r)),key=lambda x:-x[0]) if 'BYD' in globals() else None
      if q is None:
        BYD=collections.defaultdict(list);[BYD[r['d'],r['b']].append(r) for r in E];q=sorted(((val(r)+w(r),r) for r in BYD[d,b] if flt(r)),key=lambda x:-x[0])
      L=slip(q,z,w)
      if L:T.append((d,all(r['y'] for r in L),math.prod(r['o'] for r in L)*BP[z],sum(r['y'] for r in L)))
    if T:
      e=[t for t in T if t[0]<CUT];l=[t for t in T if t[0]>=CUT];x=lambda q:f"legs {100*sum(t[3] for t in q)/len(q)/z:.1f} all hit {100*st.mean(t[1] for t in q):.1f}% back {st.mean(t[1]*t[2] for t in q):.2f}" if q else '-'
      print(f'{z} legs, {n:32} slips {len(T)} pays {st.median(t[2] for t in T):.1f}x {x(T)} | early {x(e)} | late {x(l)}')
print('Looks so far, and how many held:',LOOKS)
# ---- Underdog itself, the last 30 days
print('\n9 UNDERDOG, last price before the game');BEV=1/.5373/1.87;X=[]
for gid,g in MV.items():
  if not g.get('r') or gid not in GM:continue
  d,A,H,hs,tot=GM[gid];P=books(C[gid],gid);BH=collections.defaultdict(list)
  for p,mk,b,seg in g.get('b') or []:BH[key(p),mk].append((GR.get(b,b),seg))
  for p,mk,seg in g['r']:
    k=key(p)
    if d not in PLAY.get(('nba',k),{}):continue
    s=seg[-1];l=s[1];o,u=(s[4] if s[4] is not None else s[2]),(s[5] if s[5] is not None else s[3]);tm=PLAY['nba',k][d][3];fv=None if hs is None else hs if tm==H else -hs;a=STAT.get(('nba',mk,k),{}).get(d,0);f,n=chance(P.get((k,mk),{}),l,mk)
    if a==l:continue
    X.append(dict(feats(k,d,mk,l,fv,tot),g=gid,d=d,p=k,mk=mk,l=l,f=f,n=n,a=a,seg=seg,bh=BH.get((k,mk),[]),y=int(a>l),o=dec(o)*BEV*1 if o is not None else None,u=dec(u)*BEV if u is not None else None))
DX=sorted({(r['d'],r['g']) for r in X});CX=DX[len(DX)//2][0] if DX else '';[r.update(late=r['d']>=CX) for r in X];print('games',len(DX),'bets',len(X),'split at',CX,'| back uses 1x = a 53.7% break-even')
UQ=lambda s,c=lambda r:1:[r for r in X if r[s] is not None and c(r)]
v9=lambda r,s:(r['f'] if s=='o' else 1-r['f'])*r[s]
for s,sn in(('o','over'),('u','under')):
  pay(f'every {sn}',UQ(s),s);[pay(f'  {LB(m)} {sn}',UQ(s,lambda r:r['mk']==m),s) for m in MS]
  for a,b in((1.0,1.5),(1.5,1.7),(1.7,1.85),(1.85,1.95),(1.95,2.15),(2.15,3)):pay(f'  {sn} paying {a} to {b}x',UQ(s,lambda r:a<=r[s]*1.87/1.86<b),s,40)
  for a,b in((0,.88),(.88,.91),(.91,.93),(.93,.95),(.95,.98),(.98,9),(.95,9)):pay(f'  {sn}, 3+ books, worth {a} to {b}',UQ(s,lambda r:r['n']>=3 and a<=v9(r,s)<b),s,40)
  for n,c in(('soft',lambda r:mt(r)==1),('tough',lambda r:mt(r)==-1),('hot 6+',lambda r:(r['h'] or 0)>=.6),('cold 0-3',lambda r:nn(r['h']) and r['h']<=.3),('a regular out',lambda r:r['out']>=1),('a big scorer out',lambda r:r['outu']>=.24),('second night in a row',lambda r:r['b2b']),('minutes up 10%+',lambda r:'mn' in r and r['m3']>=1.1*r['mn']),('minutes down 10%+',lambda r:'mn' in r and r['m3']<=.9*r['mn']),('spread 12+',lambda r:nn(r['fav']) and abs(r['fav'])>=12)):
    pay(f'  {sn}, {n}',UQ(s,c),s);pay(f'    and worth .95+',UQ(s,lambda r:c(r) and r['n']>=3 and v9(r,s)>=.95),s,40)
print('\n10 UNDERDOG OUT OF STEP: its number under or over every sportsbook, first moment per bet, at the price then')
def at(seg,h):
  z=None
  for s in seg:
    if s[0]>=h:z=s
    else:break
  return z
Q=[]
for x in X:
  if not x['bh']:continue
  s=x['seg'];ev=sorted({z[0] for z in s}|{z[0] for _,q in x['bh'] for z in q if z[0]<=s[0][0]},reverse=True);dn=set();op={}
  for j,h in enumerate(ev):
    i=max((i for i,z in enumerate(s) if z[0]>=h),default=None)
    if i is None:continue
    N={}
    for b,q in x['bh']:
      z=at(q,h)
      if z and b not in SKIPB:N[b]=z[1]
    v=list(N.values());l=s[i][1];nx=ev[j+1] if j+1<len(ev) else 0
    for sd in 'ou':
      ok=len(v)>=2 and (min(v)>l if sd=='o' else max(v)<l)
      if ok and sd not in op:
        m=st.median(v);pr=s[i][2] if sd=='o' else s[i][3]
        if pr is None or x['a']==l:continue
        op[sd]=e=dict(x,l=l,h_=h,nb=len(v),gap=abs(m-l)/max(1,m),sd=sd,ud=s[i][0]==h and i>0,dur=0,y=int(x['a']>l),o=dec(pr)*BEV if sd=='o' else None,u=dec(pr)*BEV if sd=='u' else None);Q.append(e)
      if ok and sd in op:op[sd]['dur']+=h-nx
      if not ok:op.pop(sd,None)
one=lambda L:list({(q['g'],q['p'],q['mk']):q for q in sorted(L,key=lambda q:q['h_'])}.values())
for sd,sn in(('o','Underdog low, over'),('u','Underdog high, under')):
  Z=[q for q in Q if q['sd']==sd]
  for nb in(2,3,5):
    for g in(0,.05,.1,.15,.2):pay(f'{sn}, {nb}+ books, {int(100*g)}%+ apart',one([q for q in Z if q['nb']>=nb and q['gap']>=g]),sd,40)
  A_=[q for q in Z if q['nb']>=3 and q['gap']>=.05]
  if A_:D_s=sorted(q['dur'] for q in A_);print(f"  times {len(A_)}, {len(A_)/max(1,len(DX)):.1f} a game, gone in 5 min {100*sum(z<.084 for z in D_s)/len(D_s):.0f}%, 15 min {100*sum(z<.25 for z in D_s)/len(D_s):.0f}%, an hour {100*sum(z<1 for z in D_s)/len(D_s):.0f}%")
  for a,b,n in((0,1,'last hour'),(1,3,'1 to 3 hours before'),(3,8,'3 to 8 hours'),(8,99,'earlier')):pay(f'  {sn}, 3+ books 5%+, {n}',one([q for q in A_ if a<=q['h_']<b]),sd,40)
  pay(f'  {sn}, Underdog moved',one([q for q in A_ if q['ud']]),sd,40);pay(f'  {sn}, the books moved, Underdog late',one([q for q in A_ if not q['ud'] and q['h_']<q['seg'][0][0]]),sd,40)
  for m in MS:pay(f'  {sn}, 3+ books 5%+, {LB(m)}',one([q for q in A_ if q['mk']==m]),sd,40)
print('\n11 THE SEASON FINDINGS ON UNDERDOG (its second half overlaps the season test, so not new evidence)')
CD={'rebounds, favored by 10+':lambda r:r['mk']=='player_rebounds' and nn(r['fav']) and r['fav']>=10,'rebounds, starters, spread 12+':lambda r:r['mk']=='player_rebounds' and nn(r['fav']) and abs(r['fav'])>=12 and r.get('st')==3,'anything, favored by 10+':lambda r:nn(r['fav']) and r['fav']>=10,'anything, starters, spread 12+':lambda r:nn(r['fav']) and abs(r['fav'])>=12 and r.get('st')==3,'rebounds, tough':lambda r:r['mk']=='player_rebounds' and mt(r)==-1,'rebounds, soft':lambda r:r['mk']=='player_rebounds' and mt(r)==1,'any with rebounds, tough':lambda r:'rebounds' in r['mk'] and mt(r)==-1,'rebounds, home':lambda r:r['mk']=='player_rebounds' and r['home'],'rebounds, 30+ minutes, second night':lambda r:r['mk']=='player_rebounds' and r['b2b'] and r.get('mn',0)>=30,'any with rebounds, second night, 30+ min':lambda r:'rebounds' in r['mk'] and r['b2b'] and r.get('mn',0)>=30,'reb + ast':lambda r:r['mk']=='player_rebounds_assists','assists, a regular out':lambda r:r['mk']=='player_assists' and r['out']>=1,'threes, tough':lambda r:r['mk']=='player_threes' and mt(r)==-1,'shots up 20%+':lambda r:'f3' in r and r['f3']>=1.2*r['f10'],'points, shots up 20%+':lambda r:r['mk']=='player_points' and 'f3' in r and r['f3']>=1.2*r['f10'],'any with points, shots up 20%+':lambda r:'points' in r['mk'] and 'f3' in r and r['f3']>=1.2*r['f10'],'minutes up 20%+':lambda r:'mn' in r and r['m3']>=1.2*r['mn'],'C, soft':lambda r:r['pos']=='C' and mt(r)==1}
for n,c in CD.items():
  for s_,sn in(('o','over'),('u','under')):pay(f'{sn}, {n}',UQ(s_,c),s_,40)
print('\n12 SLIPS ON UNDERDOG PRICES, the app picking for NBA: 3+ books, one pick a game, two of a kind at most. Best slip plus six more a day built by moving down the list')
def sc12(r,s_,m,h):
  k=1 if s_=='o' else -1;return v9(r,s_)+(.037*k*ez(r) if m else 0)+(.04*k*((r['h'] if nn(r['h']) else .5)-.5) if h else 0)
def days12(pool):
  G=collections.defaultdict(list);[G[r['d']].append((s_,r)) for s_,r in pool];return G
OV=[('o',r) for r in X if r['o'] and r['n']>=3];UN=[('u',r) for r in X if r['u'] and r['n']>=3]
bad=lambda r:CD['anything, starters, spread 12+'](r) or 'mn' in r and r['m3']>=1.1*r['mn'] or r['mk']=='player_rebounds' and mt(r)==-1
VAR={'overs, price only':(OV,0,0,None),'overs, the app now':(OV,1,1,None),'overs, matchup only':(OV,1,0,None),'overs, form only':(OV,0,1,None),'overs now, nothing over 1.95x':(OV,1,1,lambda s_,r:r[s_]*1.87/1.86<=1.951),'overs price only, nothing over 1.95x':(OV,0,0,lambda s_,r:r[s_]*1.87/1.86<=1.951),'overs now, no blowouts, minutes jumps, tough reb':(OV,1,1,lambda s_,r:not bad(r)),'both sides, price only':(OV+UN,0,0,None),'both sides, now':(OV+UN,1,1,None),'both sides now, nothing over 1.95x':(OV+UN,1,1,lambda s_,r:r[s_]*1.87/1.86<=1.951),'unders, price only':(UN,0,0,None),'unders, matchup':(UN,1,0,None),'unders matchup, nothing over 1.95x':(UN,1,0,lambda s_,r:r[s_]*1.87/1.86<=1.951)}
for n,(pool,m,h,c) in VAR.items():
  G=days12([(s_,r) for s_,r in pool if (c is None or c(s_,r))]);TOP=[]
  for d,q in G.items():
    q=sorted(q,key=lambda z:-sc12(z[1],z[0],m,h));sn=set()
    for s_,r in q:
      if r['p'] in sn:continue
      sn.add(r['p']);TOP.append(dict(r,o=r[s_],y=r['y'] if s_=='o' else 1-r['y']))
      if len(sn)==8:break
  pay(f'legs, best 8 a day, {n}',TOP)
  for z in(3,4,5):
    T=[]
    for d,q in sorted(G.items()):
      q=sorted(q,key=lambda z_:-sc12(z_[1],z_[0],m,h));used_=collections.Counter()
      for t in range(7):
        w=sorted(q[:150],key=lambda z_:-(sc12(z_[1],z_[0],m,h)-.03*used_[z_[1]['p']]));L=[]
        for s_,r in w:
          if all(x['p']!=r['p'] and x['g']!=r['g'] for _,x in L) and sum(x['mk']==r['mk'] for _,x in L)<2:L.append((s_,r))
          if len(L)==z:break
        if len(L)<z:break
        for _,x in L:used_[x['p']]+=1
        T.append((d,t,[x['y'] if s_=='o' else 1-x['y'] for s_,x in L],math.prod(x[s_] for s_,x in L)*BP[z]*(1/BEV)**z))
    if not T:continue
    f=lambda q:f"legs {100*st.mean(y for t in q for y in t[2]):.1f} all hit {100*st.mean(all(t[2]) for t in q):.1f}% back {st.mean(all(t[2])*t[3] for t in q):.2f}" if q else '-'
    print(f"  {z} legs, {n:46} slips {len(T)} days {len({t[0] for t in T})} pays {st.median(t[3] for t in T):.1f}x {f(T)} | best slip only {f([t for t in T if t[1]==0])} | early {f([t for t in T if t[0]<CX])} | late {f([t for t in T if t[0]>=CX])}")
print('Looks in all',LOOKS[0])
