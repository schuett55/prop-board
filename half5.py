"""Five halftime rules written down before looking (outside request, Dec 28, 2026, 11:49 PM). Totals only. python half5.py"""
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
      m=slipx(o,u);tm=TM.get((gid,j)) or next((t for t in(aw,hm) if j in BYN.get((k,t),())),None);lead=None if tm is None else (sh-sa if tm==hm else sa-sh);bk=N[mk,k].get(pt,{});pre=PRE.get((i,k,base))
      for s in 'ou':
        if not m[s=='u']:continue
        q=ip(o)/(ip(o)+ip(u));fair=st.median(bk.values()) if len(bk)>=2 else None
        R.append(dict(w=lab,g=gid,d=GD[gid],i=j,k=K,per=per or 'game',s=s,l=pt,h1=h1,need=pt-h1 if not per else pt,pre=pre,y=int((a>pt)==(s=='o')),x=1.866*m[s=='u'],q=q if s=='o' else 1-q,f=None if fair is None else fair if s=='o' else 1-fair,n=len(bk),lead=lead,pos=NM[j][1],tm=tm,touched=(gid,j) in TM,tot=sa+sh,tgt=V[gid,j,'tgt',0]))
print('LK games',len(S),'halftime minutes middle',round(st.median(g['gap'] for g in S.values())/60,1),dict(C))
mid=sorted({r['d'] for r in R});mid=mid[len(mid)//2]

# --- the five rules, written down before anyone looked (Dec 28, 2026, 11:49 PM). Fixed first: the last number up about 90 seconds before the 3rd quarter, full-game numbers, "rec" = catches and receiving yards together, targets, carries and yards from the 1st half
CAR=lambda r:V[r['g'],r['i'],'ru',0];TGT=lambda r:r['tgt'];PY=lambda r:V[r['g'],r['i'],'pay',0]
RL=[('1 trailing back rush yards UNDER',lambda r:r['s']=='u' and r['k']=='ruy' and r['pos'] in('RB','FB','HB') and r['lead'] is not None and r['lead']<=-7 and CAR(r)>=6,55.5,53.0),
('2 leading WR rec UNDER',lambda r:r['s']=='u' and r['k'] in('rec','recy') and r['pos']=='WR' and r['lead'] is not None and r['lead']>=10 and TGT(r)>=3,56.0,53.5),
('3 blowout back rush yards UNDER',lambda r:r['s']=='u' and r['k']=='ruy' and r['pos'] in('RB','FB','HB') and r['lead'] is not None and abs(r['lead'])>=14 and CAR(r)>=8,54.5,52.5),
('4 close game quiet WR rec UNDER',lambda r:r['s']=='u' and r['k'] in('rec','recy') and r['pos']=='WR' and r['lead'] is not None and abs(r['lead'])<=3 and TGT(r)<=2,55.0,53.0),
('5 close game QB pass yards OVER',lambda r:r['s']=='o' and r['k']=='pay' and r['pos']=='QB' and r['lead'] is not None and abs(r['lead'])<=6 and PY(r)>=140,52.0,53.5)]
# grading check against the official box score
off=pd.read_parquet(NV+'stats_player/stats_player_week_2026.parquet');OF={(r.season,r.week,r.player_id):r for r in off.itertuples()};bad=tot=0
for (g,j),t in TM.items():
  if g not in ids:continue
  y,w=int(g[:4]),int(g[5:7]);o=OF.get((y,w,j))
  if o is None:continue
  for k,c in(('rec','receptions'),('recy','receiving_yards'),('ruy','rushing_yards'),('pay','passing_yards')):
    a=V[g,j,k,0]+V[g,j,k,1];b=getattr(o,c) or 0
    if a or b:tot+=1;bad+=abs(a-b)>.5
print('LKH grading check: totals compared',tot,'different',bad)
def out(n,q,pred=None,drop=None):
  if len(q)<8:return print(f'LKH {n},{len(q)} bets, too few')
  G=collections.defaultdict(list);[G[r['g']].append(r) for r in q];v=list(G.values());b=[(lambda c:(sum(r['y'] for x in c for r in x)/sum(map(len,c)),sum(r['y']*r['x'] for x in c for r in x)/sum(map(len,c))))(rnd.choices(v,k=len(v))) for _ in range(5000)];hh=sorted(x[0] for x in b);bb=sorted(x[1] for x in b);nd=st.mean(1/r['x'] for r in q);fs=[r for r in q if r['f'] is not None]
  print(f"LKH {n},bets {len(q)},players {len({(r['g'],r['i']) for r in q})},games {len(G)},hit {100*st.mean(r['y'] for r in q):.1f},ci {100*hh[125]:.1f} {100*hh[-126]:.1f},needed {100*nd:.1f},ud_chance {100*st.mean(r['q'] for r in q):.1f},books {100*st.mean(r['f'] for r in fs) if fs else 0:.1f} ({len(fs)}),back {st.mean(r['y']*r['x'] for r in q):.2f},ci {bb[125]:.2f} {bb[-126]:.2f},predicted {pred},drop_line {drop}")
L_=[r for r in R if r['w']=='late' and r['per']=='game'];E1=[r for r in R if r['w']=='early' and r['per']=='game']
print('LKH == THE FIVE, as written')
for n,c,p_,d_ in RL:
  out(n,[r for r in L_ if c(r)],p_,d_)
  for k,kn in(('rec','catches only'),('recy','receiving yards only')):
    if ' rec ' in n:out('    '+kn,[r for r in L_ if c(r) and r['k']==k])
  out('    same rule, number 4 minutes into the half',[r for r in E1 if c(r)])
print('LKH == YARDSTICKS, no rule')
for n,c in(('every back rush yards under',lambda r:r['s']=='u' and r['k']=='ruy' and r['pos'] in('RB','FB','HB')),('every WR rec under',lambda r:r['s']=='u' and r['k'] in('rec','recy') and r['pos']=='WR'),('every QB pass yards over',lambda r:r['s']=='o' and r['k']=='pay'),('every under',lambda r:r['s']=='u'),('every over',lambda r:r['s']=='o')):out(n,[r for r in L_ if c(r)])
