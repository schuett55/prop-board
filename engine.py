"""Prop board engine. python3 -I engine.py WORKDIR ODDS_JSON...  Reads WORKDIR/notes.json, log/*.csv. Writes data.js and log/*.csv."""
import sys,os,json,re,glob,time,collections,unicodedata,statistics as st,urllib.request
import pandas as pd
W=sys.argv[1];FILES=sys.argv[2:];C=os.path.join(W,'cache');os.makedirs(C,exist_ok=True);os.makedirs(W+'/log',exist_ok=True)
NOW=pd.Timestamp.now(tz='UTC');ET='America/New_York';TODAY=NOW.tz_convert(ET).strftime('%Y-%m-%d')
y,mo=map(int,TODAY.split('-')[:2]);NFLY=y if mo>=8 else y-1;NBAY=y+1 if mo>=9 else y
BE=.5373;BASE={2:3.5,3:6.5,4:12,5:20}
def rd(p,d):
  try:return json.load(open(os.path.join(W,p)))
  except FileNotFoundError:return d
notes=rd('notes.json',{})
def get(url,name):
  f=os.path.join(C,name)
  if not os.path.exists(f) or time.time()-os.path.getmtime(f)>6*3600:
    urllib.request.urlretrieve(url,f+'.t');os.replace(f+'.t',f)
  return pd.read_parquet(f)
def key(x):
  x=re.sub(r' \([A-Z]+\)$','',x or '');x=unicodedata.normalize('NFKD',x).encode('ascii','ignore').decode().lower()
  return re.sub('[^a-z]','',re.sub(r' (jr|sr|ii|iii|iv|v)\.?$','',x))
nm=lambda x:re.sub(r' \([A-Z]+\)$','',x or '');ip=lambda a:-a/(-a+100) if a<0 else 100/(a+100)
STAT=collections.defaultdict(dict)   # (sport,market,pid)->{date:value}
PLAY=collections.defaultdict(dict)   # (sport,pid)->{date:(opp,home,share)}
FULL={};DONE=set();RK={};WHO={}              # finished (sport,team,date); (sport,market,pos)->{team:rank}; (sport,namekey,team)->(pid,pos)
NF='https://github.com/nflverse/nflverse-data/releases/download/';SD='https://github.com/sportsdataverse/sportsdataverse-data/releases/download/'
NFLT=dict(Cardinals='ARI',Falcons='ATL',Ravens='BAL',Bills='BUF',Panthers='CAR',Bears='CHI',Bengals='CIN',Browns='CLE',Cowboys='DAL',Broncos='DEN',Lions='DET',Packers='GB',Texans='HOU',Colts='IND',Jaguars='JAX',Chiefs='KC',Rams='LA',Chargers='LAC',Raiders='LV',Dolphins='MIA',Vikings='MIN',Patriots='NE',Saints='NO',Giants='NYG',Jets='NYJ',Eagles='PHI',Steelers='PIT',Seahawks='SEA',**{'49ers':'SF'},Buccaneers='TB',Titans='TEN',Commanders='WAS')
LAB={'nfl':{'player_pass_attempts':'Pass attempts','player_pass_completions':'Completions','player_pass_yds':'Pass yards','player_pass_interceptions':'INTs thrown','player_pass_tds':'Pass TDs','player_longest_completion':'Longest completion','player_rush_attempts':'Rush attempts','player_rush_yds':'Rush yards','player_rush_longest':'Longest rush','player_rush_reception_yds':'Rush + rec yards','player_receptions':'Receptions','player_reception_targets':'Targets','player_reception_yds':'Receiving yards','player_reception_longest':'Longest reception','player_kicking_points':'Kicking points','player_field_goals_made':'Field goals made','player_extra_points_made':'Extra points made','player_tackles_assists':'Tackles + assists','player_solo_tackles':'Solo tackles','player_assists':'Assists'},
'nba':{'player_points':'Points','player_rebounds':'Rebounds','player_assists':'Assists','player_threes':'Threes made','player_steals':'Steals','player_blocks':'Blocks','player_turnovers':'Turnovers','player_points_rebounds_assists':'Pts + reb + ast','player_points_rebounds':'Pts + reb','player_points_assists':'Pts + ast','player_rebounds_assists':'Reb + ast','player_blocks_steals':'Blocks + steals'}}
DEFM={'player_tackles_assists','player_solo_tackles','player_assists'};KICK={'player_kicking_points','player_field_goals_made','player_extra_points_made'}
def ranks(sp,m,tab):  # tab: DataFrame pos,opp,date,v
  ng=collections.Counter(t for s,t,d in DONE if s==sp)
  for pos,x in tab.groupby('pos'):
    v=x.groupby('opp').v.sum();v=pd.Series({t:v.get(t,0)/n for t,n in ng.items()}).sort_values(ascending=False);RK[(sp,m,pos)]={t:i+1 for i,t in enumerate(v.index)}
def load_nba():
  b=get(f'{SD}espn_nba_player_boxscores/player_box_{NBAY}.parquet',f'nba{NBAY}.parquet');b=b[(b.season_type.isin([2,3]))&(b.did_not_play!=True)].copy()
  b['min']=pd.to_numeric(b.minutes,errors='coerce');b=b[b['min']>0];b['d']=b.game_date.astype(str).str[:10];b['k']=b.athlete_display_name.map(key)
  b['pos']=b.athlete_position_abbreviation.map(lambda x:{'PG':'G','SG':'G','G':'G','C':'C'}.get(x,'F'))
  c=dict(points=['points'],rebounds=['rebounds'],assists=['assists'],threes=['three_point_field_goals_made'],steals=['steals'],blocks=['blocks'],turnovers=['turnovers'],points_rebounds_assists=['points','rebounds','assists'],points_rebounds=['points','rebounds'],points_assists=['points','assists'],rebounds_assists=['rebounds','assists'],blocks_steals=['blocks','steals'])
  b=b.sort_values('d')
  for r in b.itertuples():
    PLAY[('nba',r.k)][r.d]=(r.opponent_team_abbreviation,r.home_away=='home',int(r.min),r.team_abbreviation);DONE.add(('nba',r.team_abbreviation,r.d));FULL[('nba',r.k)]=r.athlete_display_name;WHO[('nba',r.k)]=(r.k,r.pos,r.team_abbreviation)
  for m,cs in c.items():
    v=b[cs].astype(float).sum(axis=1)
    for k,d,x in zip(b.k,b.d,v):STAT[('nba','player_'+m,k)][d]=x
    ranks('nba','player_'+m,pd.DataFrame(dict(pos=b.pos,opp=b.opponent_team_abbreviation,v=v)))
  return {t.split()[-1]:a for t,a in zip(b.team_display_name,b.team_abbreviation)}
def load_nfl():
  p=get(f'{NF}pbp/play_by_play_{NFLY}.parquet',f'pbp{NFLY}.parquet');p=p[(p.two_point_attempt!=1)].copy();p['d']=p.game_date.astype(str).str[:10]
  s=get(f'{NF}snap_counts/snap_counts_{NFLY}.parquet',f'snap{NFLY}.parquet');ro=get(f'{NF}rosters/roster_{NFLY}.parquet',f'ros{NFLY}.parquet')
  gm=p.drop_duplicates('game_id').set_index('game_id')[['d','home_team','away_team']]
  for g in gm.itertuples():DONE.update({('nfl',g.home_team,g.d),('nfl',g.away_team,g.d)})
  posm=ro.drop_duplicates('gsis_id').set_index('gsis_id').position.to_dict();ro['k']=ro.full_name.map(key)
  for r in ro.itertuples():FULL[('nfl',r.gsis_id)]=r.full_name;WHO[('nfl',r.k,r.team)]=(r.gsis_id,r.position,r.team)
  s=s[s.game_id.isin(gm.index)]
  for r in s.itertuples():
    w=WHO.get(('nfl',key(r.player),r.team))
    if w:g=gm.loc[r.game_id];PLAY[('nfl',w[0])][g.d]=(r.opponent,g.home_team==r.team,(round(100*r.offense_pct),round(100*r.defense_pct)),r.team)
  t=p[(p.pass_attempt==1)&p.receiver_player_id.notna()].copy();t['receiving_yards']=t.receiving_yards.fillna(0)
  r=p[(p.rush_attempt==1)&p.rusher_player_id.notna()];q=p[(p.pass_attempt==1)&(p.sack!=1)&p.passer_player_id.notna()]
  kk=p[p.kicker_player_id.notna()]
  def put(m,ser,rank=True):
    ser=ser.dropna();i=[z[0] for z in ser.index];d=[z[1] for z in ser.index];o=[z[2] for z in ser.index]
    for a,b,v in zip(i,d,ser):STAT[('nfl',m,a)][b]=float(v)
    if rank:ranks('nfl',m,pd.DataFrame(dict(pos=[posm.get(a,'?') for a in i],opp=o,v=ser.values)))
  def G(df,c):return df.groupby([c,'d','defteam'])
  g=G(t,'receiver_player_id');h=G(r,'rusher_player_id');z=G(q,'passer_player_id');k=G(kk,'kicker_player_id')
  put('player_receptions',g.complete_pass.sum());put('player_reception_targets',g.size());a=g.receiving_yards.sum();put('player_reception_yds',a);put('player_reception_longest',g.receiving_yards.max())
  b=h.rushing_yards.sum();put('player_rush_yds',b);put('player_rush_attempts',h.size());put('player_rush_longest',h.rushing_yards.max());a.index.names=b.index.names=['i','d','o'];put('player_rush_reception_yds',a.add(b,fill_value=0))
  put('player_pass_yds',z.passing_yards.sum());put('player_pass_attempts',z.size());put('player_pass_completions',z.complete_pass.sum());put('player_pass_interceptions',z.interception.sum());put('player_pass_tds',z.pass_touchdown.sum());put('player_longest_completion',z.passing_yards.max())
  f=k.field_goal_result.apply(lambda v:(v=='made').sum());x=k.extra_point_result.apply(lambda v:(v=='good').sum());put('player_field_goals_made',f);put('player_extra_points_made',x);put('player_kicking_points',3*f+x)
  for i,d,o in f.index:PLAY[('nfl',i)].setdefault(d,(o,None,(0,0),None))
  def tk(pat):
    c=[x for x in p.columns if re.match(pat,x)];return pd.concat([p[['d','posteam',x]].rename(columns={x:'i'}).dropna() for x in c]).groupby(['i','d','posteam']).size()
  so=tk(r'(solo_tackle|tackle_with_assist)_\d_player_id');as_=tk(r'assist_tackle_\d_player_id');put('player_solo_tackles',so,0);put('player_assists',as_,0);put('player_tackles_assists',so.add(as_,fill_value=0),0)
  return NFLT
# --- what is needed
LOG=[]
for f in sorted(glob.glob(W+'/log/lines-*.csv')):LOG+=pd.read_csv(f,dtype=str,keep_default_na=False).to_dict('records')
SL=rd('log/slips.json',[]);OD=[json.load(open(f)) for f in FILES]
sp_of=lambda d:'nba' if 'nba' in d['sport_key'] else 'nfl'
need={sp_of(d) for d in OD}|{r['sport'] for r in LOG if r['res']==''}
TM={}
for sp_,fn in(('nba',load_nba),('nfl',load_nfl)):
  if sp_ in need:
    try:TM[sp_]=fn()
    except Exception as e:print('WARNING: no',sp_,'box scores this run:',repr(e)[:200])
OD=[d for d in OD if sp_of(d) in TM]
def played(sp,pid,m):
  P=PLAY.get((sp,pid),{});i=1 if m in DEFM else 0
  return {d:v for d,v in P.items() if sp=='nba' or m in KICK or v[2][i]>0 or d in STAT.get((sp,m,pid),{})}
def actual(sp,pid,m,team,date):
  if (sp,team,date) not in DONE:return ''
  if date not in played(sp,pid,m):return 'void'
  return str(STAT.get((sp,m,pid),{}).get(date,0.0))
# --- grade
new=0
for r in LOG:
  if r['res']=='' and r['date']<=TODAY:
    r['res']='void' if (pd.Timestamp(TODAY)-pd.Timestamp(r['date'])).days>10 and (r['sport'],r['team'],r['date']) not in DONE else actual(r['sport'],r['pid'],r['market'],r['team'],r['date']);new+=r['res']!=''
def leg(l,s):
  a=actual(s['sport'],l['pid'],l['mk'],l['t'],s['date'])
  if a in('','void'):return a
  a=float(a);return 'push' if a==l['l'] else 'won' if (a>l['l'])==(l['s']=='o') else 'lost'
for s in SL:
  if s['res']:continue
  for l in s['legs']:l['r']=l.get('r') or leg(l,s)
  R=[l['r'] for l in s['legs']];k=[l for l in s['legs'] if l['r']=='won']
  if 'lost' in R:s['res'],s['ret']='lost',0
  elif all(R):
    b=BASE.get(len(k),1)
    if len(k)>1:
      for l in k:b*=l['x']
    s['res'],s['ret']=('won' if len(k)>1 else 'refund'),round(2*b,2)
# --- injury bump: who gains when a regular sits. Weights fitted on past seasons (NBA 2024-26, NFL 2023-25), checked on the current one.
# each weight list: same-position work left over, all work left over, what this player did in earlier games without the biggest absentee
BW={'nba': {'player_points': [0.1018, 0.4317, 0.3913], 'player_rebounds': [0.1186, 0.3784, 0.4301], 'player_assists': [0.1666, 0.3513, 0.4403], 'player_threes': [0.1021, 0.3149, 0.3276]}, 'nfl': {'player_reception_targets': [0.3345, 0.1174, 0.6412], 'player_receptions': [0.3053, 0.149, 0.4687], 'player_reception_yds': [0.3162, 0.0594, 0.3544], 'player_rush_attempts': [0.4663, 0.108, 1.2119], 'player_rush_yds': [0.4976, -0.0522, 1.3286]}}
JOB={'player_reception_targets':3,'player_receptions':2,'player_reception_yds':22.5,'player_rush_attempts':4.5,'player_rush_yds':18}  # NFL: the absentee must really do this job
PARTS={'player_points_rebounds_assists':['player_points','player_rebounds','player_assists'],'player_points_rebounds':['player_points','player_rebounds'],'player_points_assists':['player_points','player_assists'],'player_rebounds_assists':['player_rebounds','player_assists'],'player_rush_reception_yds':['player_rush_yds','player_reception_yds']}
avg=lambda v:sum(v)/len(v) if v else 0
def bumps(sp,tm,date,outs):
  WN,mg,sh=(15,10,12) if sp=='nba' else (6,4,15);MK=list(BW[sp]);prior=sorted(d for a,t,d in DONE if a==sp and t==tm and d<date);rec=set(prior[-WN:]);av={};has={}
  ps={v[0]:v[1] for z,v in WHO.items() if z[0]==sp and v[2]==tm and (sp=='nba' or v[1] in('QB','RB','WR','TE','FB'))}
  for p,pos in ps.items():
    h=[d for d in prior if d in PLAY.get((sp,p),{}) and PLAY[(sp,p)][d][3]==tm and (sp=='nba' or PLAY[(sp,p)][d][2][0]>0)];q=h[-WN:]
    if len(q)<mg-2 or not rec&set(h):continue
    use=lambda d,p=p:PLAY[(sp,p)][d][2] if sp=='nba' else PLAY[(sp,p)][d][2][0]
    av[p]=dict({m:avg([STAT.get((sp,m,p),{}).get(d,0) for d in q]) for m in MK},use=avg([use(d) for d in q]),pos=pos,q=q);has[p]=set(h)
  reg=lambda a:a['use']>=24 if sp=='nba' else a['player_reception_targets']>=3.5 or a['player_rush_attempts']>=6
  miss=[p for p in outs if p in av and reg(av[p])];info=[(p,sum(d not in has[p] for d in prior[-WN:]),len(prior[-WN:]),round(av[p]['player_points'] if sp=='nba' else max(av[p]['player_reception_targets'],av[p]['player_rush_attempts']),1)) for p in miss];res={}
  if not miss:return res,info
  for p,a in av.items():
    if p in outs or a['use']<sh:continue
    F={m:avg([d in has[m] for d in a['q']]) for m in miss};
    for m in MK:
      can=[z for z in miss if sp=='nba' or av[z][m]>=JOB[m]];big=max(can,key=lambda z:av[z]['use']*F[z],default=None)
      wo=[d for d in prior if d in has[p] and d not in has[big] and d>=min(has[big])] if big else []
      same=sum(av[z][m]*F[z] for z in miss if av[z]['pos']==a['pos']);al=sum(av[z][m]*F[z] for z in miss)
      tot=sum(v[m] for z,v in av.items() if z not in outs) or 1;ts=sum(v[m] for z,v in av.items() if z not in outs and v['pos']==a['pos']) or 1
      dr=len(wo)/(len(wo)+5)*(avg([STAT.get((sp,m,p),{}).get(d,0) for d in wo])-a[m]) if wo else 0
      w=BW[sp][m];res[(p,m)]=(a[m],w[0]*same*a[m]/ts+w[1]*al*a[m]/tot+w[2]*dr)
    for k,z in PARTS.items():
      if all((p,m) in res for m in z):res[(p,k)]=(sum(res[(p,m)][0] for m in z),sum(res[(p,m)][1] for m in z))
  return res,info
# --- price today's lines
DFS={'prizepicks','underdog','sleeper','dabble','parlayplay','pick6','betr'};rows={'nfl':[],'nba':[]};games={'nfl':[],'nba':[]};miss=collections.Counter();IDX={(r['date'],r['sport'],r['pid'],r['market']):r for r in LOG}
ONE={'player_receptions','player_reception_yds','player_reception_longest'};out={key(x) for x in notes.get('out',[])};qs={key(x) for x in notes.get('q',[])};skip={key(x) for x in notes.get('skip',[])};asof=None
seen=set()
for d in sorted(OD,key=lambda d:d['commence_time']):
  if d['id'] in seen:continue
  seen.add(d['id']);sp=sp_of(d);T=pd.Timestamp(d['commence_time']);T=T if T.tzinfo else T.tz_localize('UTC');date=T.tz_convert(ET).strftime('%Y-%m-%d')
  A,H=[TM[sp].get(d[x].split()[-1]) for x in('away_team','home_team')];g=f'{A}@{H}';gn=notes.get('games',{}).get(g) or notes.get('games',{}).get(d['away_team']+'|'+d['home_team'],{});started=T<=NOW
  games[sp].append(dict(k=g,n=f"{d['away_team'].split()[-1]} at {d['home_team'].split()[-1]}",t=T.tz_convert('UTC').strftime('%Y-%m-%dT%H:%M:%SZ'),x=gn.get('x',''),w=gn.get('wind',0)))
  if started:continue
  NS=notes.get(sp,notes);out={key(x) for x in NS.get('out',[])};qs={key(x) for x in NS.get('q',[])}
  NM={v[0]:z[1] for z,v in WHO.items() if z[0]==sp and v[2] in(A,H)};disp={key(x):x for x in NS.get('out',[])+NS.get('q',[])};BU={};inj=[]
  for tm in(A,H):
    mem=[p for p,k in NM.items() if (WHO.get((sp,k)) if sp=='nba' else WHO.get((sp,k,tm))) and (WHO[(sp,k)][2] if sp=='nba' else tm)==tm]
    o=[p for p in mem if NM[p] in out];b_,i_=bumps(sp,tm,date,o);BU.update(b_);inj+=[dict(p=disp[NM[p]],t=tm,s='out',a=a,miss=k,of=n) for p,k,n,a in i_]
    for p in mem:
      if NM[p] in qs:
        b2,i2=bumps(sp,tm,date,o+[p]);me=[z for z in i2 if z[0]==p]
        if not me:continue
        g2=sorted(((v[1]-b_.get(z,(0,0))[1],z,v) for z,v in b2.items() if z[1] in ('player_points','player_reception_targets','player_rush_attempts') and v[0]>=2),key=lambda z:-z[0])[:3]
        inj.append(dict(p=disp[NM[p]],t=tm,s='q',a=me[0][3],miss=me[0][1],of=me[0][2],up=[[FULL.get((sp,z[0]),NM[z[0]]),LAB[sp][z[1]],round(v[0],1),round(v[0]+v[1],1)] for d_,z,v in g2 if d_>=.05*v[0]]))
  games[sp][-1]['inj']=inj
  B=collections.defaultdict(lambda:collections.defaultdict(dict));U={}
  for b in d['bookmakers']:
    if b['key']=='underdog':asof=max(asof or '',b['last_update'])
    for m in b['markets']:
      if m.get('suspended_at') or m.get('period') or m['key'] not in LAB[sp]:continue
      G=collections.defaultdict(dict)
      for o in m['outcomes']:
        if o['name'] in('Over','Under') and o.get('point') is not None:G[(o['description'],o['point'])][o['name']]=o
      for (pl,pt),x in G.items():
        if b['key']=='underdog':U[(nm(pl),m['key'],pt)]=x
        elif b['key'] not in DFS and len(x)==2:
          u,v=ip(x['Over']['price']),ip(x['Under']['price'])
          if 1<=u+v<1.2:B[(key(pl),m['key'])][pt][b['key']]=u/(u+v)
  # teammates with a real line today who missed half or more of the recent games: new, or just back
  FAM={'player_rush_attempts':('rush',5),'player_rush_yds':('rush',20),'player_reception_yds':('rec',20),'player_points':('all',8)};NEW=collections.defaultdict(set)
  for (pl,m,pt) in U:
    if m in FAM and pt>=FAM[m][1] and key(pl) not in out:
      w=WHO.get(('nba',key(pl))) if sp=='nba' else WHO.get(('nfl',key(pl),A)) or WHO.get(('nfl',key(pl),H))
      if w and w[2] in(A,H):
        pr=sorted(z for a,t,z in DONE if a==sp and t==w[2] and z<date)[-(10 if sp=='nba' else 6):]
        if sum(z in PLAY.get((sp,w[0]),{}) and PLAY[(sp,w[0])][z][3]==w[2] for z in pr)<=len(pr)/2:NEW[(w[2],FAM[m][0])].add(nm(pl))
  for (pl,m,pt),x in U.items():
    k=key(pl)
    if k in out:continue
    if sp=='nba':w=WHO.get(('nba',k))
    else:w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
    if not w or w[2] not in(A,H):  # nickname fallback: same team, same last name, same first letter
      ln=key(nm(pl).split(' ',1)[-1]);c=[v for z,v in WHO.items() if z[0]==sp and v[2] in(A,H) and z[1].endswith(ln) and z[1][:1]==k[:1] and ln]
      w=c[0] if len({v[0] for v in c})==1 else None
    if not w:miss[pl]+=1;continue
    pid,pos,tm=w;op=H if tm==A else A;bk=dict(B[(k,m)].get(pt,{}))
    if sp=='nfl' and pt==.5 and m in ONE:
      e=collections.defaultdict(list)
      for mm in ONE:
        for bb,v in B[(k,mm)].get(.5,{}).items():e[bb].append(v)
      bk={bb:st.mean(v) for bb,v in e.items()}
    if not bk:continue
    P=played(sp,pid,m);S=STAT.get((sp,m,pid),{});D=sorted(P);V=[S.get(z,0) for z in D];i=1 if m in DEFM else 0;L=[int(v) for v in V[-10:]]
    hv=[S.get(z,0) for z in D if P[z][1]==(tm==H)];vs=[int(S.get(z,0)) for z in D if P[z][0]==op]
    fr=st.median(bk.values());om,um=[(x.get(z) or {}).get('payout_multiplier') for z in('Over','Under')];lab=LAB[sp][m]
    r=dict(g=g,p=pl,t=tm,o=op,pos=pos,m=lab,l=pt,f=round(fr,3),n=len(bk),om=om,um=um,lg=L,sn=[P[z][2] if sp=='nba' else P[z][2][i] for z in D[-3:]],rk=RK.get((sp,m,pos),{}).get(op),av=round(st.mean(V),1) if V else None,se=[sum(v>pt for v in V),len(V)],ha=[sum(v>pt for v in hv),len(hv)],vs=vs[-4:],hm=int(tm==H),pid=pid,mk=m,d=date)
    bu=BU.get((pid,m))
    if bu and bu[0]>=.8 and bu[1]>=.08*bu[0]:
      r['bu']=[round(bu[0],1),round(sum(bu),1)];nc=NEW[(tm,'all' if sp=='nba' else 'rush' if 'rush' in m else 'rec')]-{pl}
      if nc:r['nc']=sorted(nc)[:2]
    if k in qs:r['q']=1
    if k in skip:r['z']=1
    rows[sp].append(r)
best={}
for sp in rows:
  for r in rows[sp]:
    c=(r['d'],sp,r['pid'],r['mk'])
    if c not in best or abs(r['f']-.5)<abs(best[c]['f']-.5):best[c]=r
for c,r in best.items():
  o=IDX.get(c);h=round(sum(v>r['l'] for v in r['lg'])/len(r['lg']),2) if r['lg'] else ''
  if o is None:o=IDX[c]=dict(date=c[0],sport=c[1],game=r['g'],team=r['t'],opp=r['o'],player=r['p'],pid=c[2],market=c[3],line0=r['l'],res='');LOG.append(o)
  if o['res']!='':continue
  o.update(line=r['l'],fair=r['f'],books=r['n'],om=r['om'] or '',um=r['um'] or '',hit10=h,rank=r['rk'] or '',bump=round(r['bu'][1]/r['bu'][0]-1,2) if r.get('bu') else '')
  if float(o['line0'])!=r['l']:r['mv']=float(o['line0'])
# --- pick slips (same rules as the page)
f=lambda r,s:r['f'] if s=='o' else 1-r['f'];mu=lambda r,s:(r['om'] if s=='o' else r['um']) or 0
def sc(r):
  h=sum(v>r['l'] for v in r['lg'])/len(r['lg']) if r['lg'] else .5;return f(r,'o')*mu(r,'o')/BE+.04*(h-.5)
def windy(r,G):return G[r['g']]['w']>=15 and r['l']>7.5 and bool(re.search('Pass|Compl|completion|Receiv|reception',r['m']))
for sp in rows:
  G={g['k']:g for g in games[sp]};day=min((r['d'] for r in rows[sp]),default=None)
  pool=sorted((r for r in rows[sp] if r['d']==day and r['n']>=3 and r['om'] and not r.get('q') and not r.get('z') and not windy(r,G)),key=lambda r:-sc(r));ng=len({r['g'] for r in rows[sp] if r['d']==day}) or 1
  for z in(3,4,5):
    cap=max(2 if z>3 else 1,-(-z//ng));L=[]
    for r in pool:
      if len(L)<z and all(q['p']!=r['p'] for q in L) and sum(q['g']==r['g'] for q in L)<cap and sum(q['m']==r['m'] for q in L)<2:L.append(r)
    if len(L)<z:continue
    pr=1;pay=BASE[z]
    for r in L:pr*=r['f'];pay*=r['om']
    n=dict(date=day,sport=sp,size=z,prob=round(pr,4),pay=round(pay,2),t0=min(G[r['g']]['t'] for r in L),legs=[dict(p=r['p'],pid=r['pid'],t=r['t'],m=r['m'],mk=r['mk'],l=r['l'],s='o',x=r['om'],f=r['f']) for r in L],res='',ret=0)
    o=next((i for i,s in enumerate(SL) if (s['date'],s['sport'],s['size'])==(day,sp,z)),None)
    if o is None:SL.append(n)
    elif not SL[o]['res'] and pd.Timestamp(SL[o]['t0'])>NOW:SL[o]=n
# --- record
def rec(R):
  R=list(R);return [len(R),round(100*sum(a for a,b in R)/len(R)),round(100*sum(b for a,b in R)/len(R))] if R else [0,0,0]
def record(sp):
  X=[(r,float(r['res'])>float(r['line']),float(r['fair'])) for r in LOG if r['sport']==sp and r['res'] not in('','void') and float(r['res'])!=float(r['line'])]
  bm=collections.defaultdict(list)
  for r,w,q in X:bm[LAB[sp][r['market']]].append((w,q))
  hh=lambda lo,hi:rec((w,q) for r,w,q in X if r['hit10']!='' and lo<=float(r['hit10'])<=hi);rk=lambda c:rec((w,q) for r,w,q in X if r['rank']!='' and c(int(float(r['rank']))))
  mv=lambda s:rec((w,q) for r,w,q in X if (float(r['line'])-float(r['line0']))*s>0);top=30 if sp=='nba' else 32
  S=[s for s in SL if s['sport']==sp];D=[s for s in S if s['res']]
  return dict(n=len(X),types=sorted([[k]+rec(v) for k,v in bm.items()],key=lambda z:-z[1]),edges=[['Bigger role from an injury']+rec((w,q) for r,w,q in X if r.get('bump')),['Hot: over in 8+ of last 10']+hh(.8,1),['Cold: over in 2 or fewer of 10']+hh(0,.2),['Easiest 5 matchups']+rk(lambda x:x<=5),['Toughest 5 matchups']+rk(lambda x:x>top-5),['Line moved up']+mv(1),['Line moved down']+mv(-1)],
   sizes=[[z,len(q),sum(s['res']=='won' for s in q),round(sum(s['prob'] for s in q),1),2*len(q),round(sum(s['ret'] for s in q),2)] for z in(3,4,5) for q in [[s for s in D if s['size']==z]]],
   slips=[dict(d=s['date'],z=s['size'],pay=s['pay'],res=s['res'],legs=[[l['p'],l['s'],l['l'],l['m'],l.get('r','')] for l in s['legs']]) for s in sorted(S,key=lambda s:(s['date'],s['size']),reverse=True)[:12]])
DATA=dict(asof=asof or '',sports={sp:dict(rows=[{k:v for k,v in r.items() if k not in('pid','mk')} for r in rows[sp]],games=games[sp],rec=record(sp)) for sp in rows})
open(W+'/data.js','w').write('window.BOARD='+json.dumps(DATA,separators=(',',':')).replace('</','<\\/')+';')
json.dump(SL,open(W+'/log/slips.json','w'),separators=(',',':'))
cols=['date','sport','game','team','opp','player','pid','market','line0','line','fair','books','om','um','hit10','rank','bump','res'];by=collections.defaultdict(list)
for r in LOG:by[r['date'][:7]].append(r)
for m,R in by.items():pd.DataFrame(R).reindex(columns=cols).fillna('').to_csv(f'{W}/log/lines-{m}.csv',index=False)
print('as of',asof,'| rows',{k:len(v) for k,v in rows.items()},'| graded now',new,'| waiting',sum(r['res']=='' for r in LOG),'| names not matched',len(miss))
