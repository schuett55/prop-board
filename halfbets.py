"""Halftime bets graded for real: Underdog's and the sportsbooks' numbers as they stood at the half, the last month. Totals only. python halfbets.py"""
import collections,statistics as st,random,math,json,re,unicodedata,pandas as pd,halfpull as HP,hist
from lastyear import NICK
rnd=random.Random(4);NV=HP.NV;ip=lambda a:100/(a+100) if a>0 else -a/(-a+100)
key=lambda n:re.sub(r'(jr|sr|ii|iii|iv)$','',re.sub('[^a-z ]','',unicodedata.normalize('NFKD',str(n)).encode('ascii','ignore').decode().lower()).strip()).replace(' ','')
S=HP.load();U=hist.load()['g'];UM={s:sorted((ip(int(k)),v) for k,v in m.items()) for s,m in json.load(open('udmap.json')).items()}
def slipx(o,u):
  q=ip(o)/(ip(o)+ip(u));return (1,1) if abs(q-.5)<=.0225 else tuple(min(UM[s],key=lambda z:abs(z[0]-ip(p)))[1] for s,p in(('o',o),('u',u)))
p=pd.read_parquet(NV+'pbp/play_by_play_2026.parquet');ro=pd.concat([pd.read_parquet(NV+'weekly_rosters/roster_weekly_2026.parquet',columns=['gsis_id','full_name','position','team'])]).drop_duplicates('gsis_id',keep='last');NM={r.gsis_id:(key(r.full_name),r.position) for r in ro.itertuples()}
BYN=collections.defaultdict(set);[BYN[k[0],r.team].add(r.gsis_id) for r in ro.itertuples() for k in [NM[r.gsis_id]]]
ids={g['id'] for g in S.values()};D={};SC={};HFN=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0]))
KS={'player_receptions':'rec','player_reception_yds':'recy','player_rush_yds':'ruy','player_rush_attempts':'ru','player_pass_yds':'pay','player_pass_attempts':'pa','player_pass_completions':'cm','player_pass_tds':'ptd'}
V=collections.defaultdict(float);TM={};GD={}
for r in p[p.play_type.isin(['pass','run','qb_kneel','qb_spike'])&(p.two_point_attempt!=1)].itertuples():
  h=0 if r.qtr<=2 else 1;g=r.game_id;q=r.qtr
  def add(i,k,v):
    if i is None or i!=i or v!=v:return
    V[g,i,k,h]+=v;V[g,i,k,'q%d'%q]+=v;TM[g,i]=r.posteam
  add(r.receiver_player_id,'tgt',1)
  if r.complete_pass==1:add(r.receiver_player_id,'rec',1);add(r.receiver_player_id,'recy',r.yards_gained if r.receiving_yards!=r.receiving_yards else r.receiving_yards);add(r.passer_player_id,'cm',1);add(r.passer_player_id,'pay',r.passing_yards)
  if r.pass_attempt==1 and r.sack!=1:add(r.passer_player_id,'pa',1)
  if r.pass_touchdown==1:add(r.passer_player_id,'ptd',1)
  if r.rush_attempt==1:add(r.rusher_player_id,'ru',1);add(r.rusher_player_id,'ruy',r.rushing_yards)
for g,x in p.groupby('game_id'):
  a=x[x.qtr<=2].tail(1).iloc[0];SC[g]=(x.away_team.iloc[0],x.home_team.iloc[0],a.total_away_score,a.total_home_score);GD[g]=x.game_date.iloc[0]
PRE={}
for i,g in U.items():
  for pl,mk,seg in g['r']:
    if seg:PRE[i,key(pl),mk]=seg[-1][1]
f=lambda g,i,k:(V[g,i,k,0],V[g,i,k,0]+V[g,i,k,1])
R=[];C=collections.Counter()
for i,g in S.items():
  gid=g['id'];aw,hm,sa,sh=SC[gid];B=collections.defaultdict(lambda:collections.defaultdict(dict));MV=collections.defaultdict(dict)
  for M,lab in((min(240,g['gap']-120),'early'),(g['gap']-90,'late')):
    N=collections.defaultdict(lambda:collections.defaultdict(dict));N2=collections.defaultdict(lambda:collections.defaultdict(dict))
    UD={}
    for b,mk,pl,pt,seg,alt in g['r']:
      z=None
      for s in seg:
        if s[0]<=M:z=s
        else:break
      if not z or pt is None or z[1] is None or z[2] is None:continue
      if b=='underdog':
        if z[0]>=-60 and (z[0]>UD.get((mk,key(pl)),(-999,))[0]):UD[mk,key(pl)]=(z[0],pt,z[1],z[2])
      elif z[0]>=(-60 if alt else -240):
        q=ip(z[1])/(ip(z[1])+ip(z[2]))
        if 1<=ip(z[1])+ip(z[2])<1.2:N[mk,key(pl)][pt][b]=q
    for (mk,k),(t_,pt,o,u) in UD.items():
      base,_,per=mk.partition('@');C[lab,'numbers']+=1
      if base not in KS:C[lab,'kind not graded']+=1;continue
      w=[j for t in(aw,hm) for j in BYN.get((k,t),())];w=[j for j in w if (gid,j) in TM] or w
      if len(w)!=1:C[lab,'name']+=1;continue
      j=w[0];K=KS[base];h1,full=f(gid,j,K)
      if per and per not in('q3','h2'):continue
      a=full if not per else V[gid,j,K,'q3'] if per=='q3' else full-h1
      if a==pt:continue
      if not per and h1>pt:C[lab,'already over']+=1;continue
      m=slipx(o,u);tm=TM.get((gid,j));lead=None if tm is None else (sh-sa if tm==hm else sa-sh);bk=N[mk,k].get(pt,{});pre=PRE.get((i,k,base))
      for s in 'ou':
        if not m[s=='u']:continue
        q=ip(o)/(ip(o)+ip(u));fair=st.median(bk.values()) if len(bk)>=2 else None
        R.append(dict(w=lab,g=gid,d=GD[gid],i=j,k=K,per=per or 'game',s=s,l=pt,h1=h1,need=pt-h1 if not per else pt,pre=pre,y=int((a>pt)==(s=='o')),x=1.866*m[s=='u'],q=q if s=='o' else 1-q,f=None if fair is None else fair if s=='o' else 1-fair,n=len(bk),lead=lead,pos=NM[j][1],tot=sa+sh,tgt=V[gid,j,'tgt',0]))
print('LK games',len(S),'halftime minutes middle',round(st.median(g['gap'] for g in S.values())/60,1),dict(C))
mid=sorted({r['d'] for r in R});mid=mid[len(mid)//2]
def row(n,q,mn=60):
  if len(q)<mn:return print('LK',n,'few',len(q))
  G=collections.defaultdict(list);[G[r['g']].append(r['y']*r['x']) for r in q];v=list(G.values());b=sorted((lambda c:sum(map(sum,c))/sum(map(len,c)))(rnd.choices(v,k=len(v))) for _ in range(300));h=[[r['y']*r['x'] for r in q if (r['d']>=mid)==z] for z in(False,True)];fs=[r for r in q if r['f'] is not None]
  print(f"LK {n:58} {len(q):5} bets {len({(r['g'],r['i']) for r in q}):4} players hit {100*st.mean(r['y'] for r in q):.1f} needed {100*st.mean(1/r['x'] for r in q):.1f} back {st.mean(r['y']*r['x'] for r in q):.2f} [{b[15]:.2f} {b[-16]:.2f}] halves {st.mean(h[0]) if h[0] else 0:.2f} {st.mean(h[1]) if h[1] else 0:.2f}"+(f" | books said {100*st.mean(r['f'] for r in fs):.1f} hit {100*st.mean(r['y'] for r in fs):.1f} ({len(fs)})" if len(fs)>30 else ''))
for w in('early','late'):
  for s in 'ou':row(f"{w} in the half, full game numbers, {'over' if s=='o' else 'under'}",[r for r in R if r['w']==w and r['per']=='game' and r['s']==s])
A=[r for r in R if r['w']=='late'];F_=[r for r in A if r['per']=='game'];SN={'o':'over','u':'under'}
for per in('q3','h2'):
  for s in 'ou':row(f'{per} numbers, {SN[s]}',[r for r in A if r['per']==per and r['s']==s])
for k in('rec','recy','ru','ruy','pa','cm','pay','ptd'):
  for s in 'ou':row(f'{k} {SN[s]}',[r for r in F_ if r['k']==k and r['s']==s],40)
print('LK == PRICE against the sportsbooks, 2+ books on the same number')
for s in 'ou':
  for a,b in((0,.88),(.88,.92),(.92,.96),(.96,1),(1,1.05),(1.05,9)):row(f'{SN[s]} worth {a} to {b}',[r for r in F_ if r['s']==s and r['f'] and a<=r['f']*r['x']<b],30)
print('LK == SCORE at the half')
for lo,hi,n in((-99,-13.5,'down 14+'),(-13.5,-6.5,'down 7 to 13'),(-6.5,-.5,'down 1 to 6'),(-.5,.5,'tied'),(.5,6.5,'up 1 to 6'),(6.5,13.5,'up 7 to 13'),(13.5,99,'up 14+')):
  for kn,ks in(('passing',('pa','cm','pay')),('catching',('rec','recy')),('rushing',('ru','ruy'))):
    for s in 'ou':row(f'{n}, {kn} {SN[s]}',[r for r in F_ if r['lead'] is not None and lo<r['lead']<=hi and r['k'] in ks and r['s']==s],40)
print('LK == HOW HIS FIRST HALF WENT against his line before the game')
def pace(r):return None if not r['pre'] else r['h1']/r['pre']
for lo,hi,n in((-9,.001,'nothing yet'),(.001,.3,'under 30% of his line'),(.3,.6,'30 to 60%'),(.6,1,'60 to 100%'),(1,99,'already past it')):
  for kn,ks in(('all',tuple(KS.values())),('catching',('rec','recy')),('rushing',('ru','ruy'))):
    for s in 'ou':row(f'{n}, {kn} {SN[s]}',[r for r in F_ if pace(r) is not None and lo<=pace(r)<hi and r['k'] in ks and r['s']==s],40)
print('LK == NEEDS LITTLE')
for s in 'ou':
  row(f'1 more catch needed, {SN[s]}',[r for r in F_ if r['k']=='rec' and r['need']==.5 and r['s']==s],40);row(f'2 more catches needed, {SN[s]}',[r for r in F_ if r['k']=='rec' and r['need']==1.5 and r['s']==s],40);row(f'under 10 more receiving yards, {SN[s]}',[r for r in F_ if r['k']=='recy' and r['need']<10 and r['s']==s],40)
  for a,b,n in((0,.4,'pays over 2.3x'),(.4,.48,'long side'),(.48,.52,'about even'),(.52,.6,'likely side'),(.6,1,'very likely')):row(f'Underdog itself says {n}, {SN[s]}',[r for r in F_ if a<=r['q']<b and r['s']==s],40)
print('LK == SCAN')
T=collections.defaultdict(list)
for n,r in enumerate(F_):
  c=['all',r['pos']];L=r['lead']
  if L is not None:c.append('down 7+' if L<=-7 else 'up 7+' if L>=7 else 'close')
  z=pace(r)
  if z is not None:c.append('cold half' if z<.3 else 'hot half' if z>=.7 else 'normal half')
  c.append('high scoring half' if r['tot']>=28 else 'low scoring half' if r['tot']<=17 else 'normal scoring')
  if r['pre']:c.append('live number over his line' if r['l']>r['pre'] else 'live number under his line' if r['l']<r['pre'] else 'same number')
  if r['f']:c.append('good price' if r['f']*r['x']>=.97 else 'poor price')
  for a in c:
    T[r['k'],r['s'],a].append(n)
    for b in c:
      if a<b and a!='all' and b!='all':T[r['k'],r['s'],a+' + '+b].append(n)
T={k:v for k,v in T.items() if len(v)>=60 and len({F_[n]['g'] for n in v})>=20}
def score(ys):
  o={}
  for k,v in T.items():
    G=collections.defaultdict(lambda:[0,0]);h=[[],[]]
    for n in v:e=ys[n]*F_[n]['x'];q=G[F_[n]['g']];q[0]+=e;q[1]+=1;h[F_[n]['d']>=mid].append(e)
    m=sum(q[0] for q in G.values())/len(v);se=math.sqrt(sum((q[0]-m*q[1])**2 for q in G.values()))/len(v) or 9;o[k]=(m,(m-1)/se,st.mean(h[0]) if len(h[0])>19 else 0,st.mean(h[1]) if len(h[1])>19 else 0)
  return o
good=lambda r:r[1]>=1.65 and min(r[2],r[3])>1.03;Z=score([r['y'] for r in F_]);nu=[]
for _ in range(60):
  u={};z=score([int(u.setdefault((r['g'],r['i'],r['k'][:2]),rnd.random())<r['q']) if r['s']=='o' else int(u.setdefault((r['g'],r['i'],r['k'][:2]),rnd.random())>=1-r['q']) for r in F_]);nu.append((sum(good(q) for q in z.values()),max(q[1] for q in z.values())))
print('LK SCAN looks',len(T),'stand out',sum(good(q) for q in Z.values()),'| by luck about',round(st.mean(a for a,_ in nu),1),'most',max(a for a,_ in nu),'| best strength by luck middle',round(st.median(b for _,b in nu),2),'top 5%',round(sorted(b for _,b in nu)[56],2))
for k,q in sorted(Z.items(),key=lambda z:-z[1][1])[:22]:v=T[k];print(f"LK TOP {k[0]:5} {SN[k[1]]:5} {k[2]:52} {len(v):4} hit {100*st.mean(F_[n]['y'] for n in v):.1f} needed {100*st.mean(1/F_[n]['x'] for n in v):.1f} back {q[0]:.2f} halves {q[2]:.2f} {q[3]:.2f} strength {q[1]:.1f}{' STANDS' if good(q) else ''}")
