"""Prop board engine. python3 -I engine.py WORKDIR ODDS_JSON...  Reads WORKDIR/notes.json, log/*.csv. Writes data.js and log/*.csv."""
import sys,os,json,re,glob,time,math,collections,unicodedata,statistics as st,urllib.request
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import pandas as pd
# APP=pp prices the board for PrizePicks instead of Underdog: its own numbers, payouts, slips and record, in its own work folder (Dec 28, 2026). Everything the sportsbooks and box scores say is the same.
PP=os.environ.get('APP')=='pp';OWN='prizepicks' if PP else 'underdog'
W=sys.argv[1];FILES=sys.argv[2:];C=os.environ.get('CACHE') or os.path.join(W,'cache');os.makedirs(C,exist_ok=True);os.makedirs(W+'/log',exist_ok=True)
NOW=pd.Timestamp.now(tz='UTC');ET='America/New_York';TODAY=NOW.tz_convert(ET).strftime('%Y-%m-%d')
y,mo=map(int,TODAY.split('-')[:2]);NFLY=y if mo>=8 else y-1;NBAY=y+1 if mo>=9 else y
SWN={'nfl':'The Hail Mary','nba':'The Buzzer Beater'};BE=.5373;BASE={2:3.5,3:6.5,4:12,5:20}
if PP:BE=.55;BASE={2:3,3:6,4:10,5:20}  # its help center's standard payouts, checked Dec 28, 2026. BE: what a pick needs on 3 and 5 legs (4 needs 56.2)
def rd(p,d):
  try:return json.load(open(os.path.join(W,p)))
  except FileNotFoundError:return d
notes=rd('notes.json',{})
def get(url,name,columns=None):
  f=os.path.join(C,name)
  if not os.path.exists(f) or time.time()-os.path.getmtime(f)>6*3600:
    urllib.request.urlretrieve(url,f+'.t');os.replace(f+'.t',f)
  return pd.read_parquet(f,columns=columns)
def key(x):
  x=re.sub(r' \([A-Z]+\)$','',x or '');x=unicodedata.normalize('NFKD',x).encode('ascii','ignore').decode().lower()
  return re.sub('[^a-z]','',re.sub(r' (jr|sr|ii|iii|iv|v)\.?$','',x))
nm=lambda x:re.sub(r' \([A-Z]+\)$','',x or '');ip=lambda a:-a/(-a+100) if a<0 else 100/(a+100)
STAT=collections.defaultdict(dict)   # (sport,market,pid)->{date:value}
PLAY=collections.defaultdict(dict)   # (sport,pid)->{date:(opp,home,share)}
FULL={};DONE=set();RK={};WHO={}              # finished (sport,team,date); (sport,market,pos)->{team:rank}; (sport,namekey,team)->(pid,pos)
USE=collections.defaultdict(dict)  # (sport,kind,pid)->{date: shots, threes tried, kicks tried}, for the player card only
NUM={}  # jersey numbers, for the Prop of the day
def nums(sp,ids,v):
  for k,x in zip(ids,v):
    try:NUM[(sp,k)]=str(int(float(x)))
    except (TypeError,ValueError):pass
NF='https://github.com/nflverse/nflverse-data/releases/download/';SD='https://github.com/sportsdataverse/sportsdataverse-data/releases/download/'
NFLT=dict(Cardinals='ARI',Falcons='ATL',Ravens='BAL',Bills='BUF',Panthers='CAR',Bears='CHI',Bengals='CIN',Browns='CLE',Cowboys='DAL',Broncos='DEN',Lions='DET',Packers='GB',Texans='HOU',Colts='IND',Jaguars='JAX',Chiefs='KC',Rams='LA',Chargers='LAC',Raiders='LV',Dolphins='MIA',Vikings='MIN',Patriots='NE',Saints='NO',Giants='NYG',Jets='NYJ',Eagles='PHI',Steelers='PIT',Seahawks='SEA',**{'49ers':'SF'},Buccaneers='TB',Titans='TEN',Commanders='WAS')
LAB={'nfl':{'player_anytime_td':'Anytime TD','player_pass_attempts':'Pass attempts','player_pass_completions':'Completions','player_pass_yds':'Pass yards','player_pass_interceptions':'INTs thrown','player_pass_tds':'Pass TDs','player_longest_completion':'Longest completion','player_rush_attempts':'Rush attempts','player_rush_yds':'Rush yards','player_rush_longest':'Longest rush','player_rush_reception_yds':'Rush + rec yards','player_receptions':'Receptions','player_reception_targets':'Targets','player_reception_yds':'Receiving yards','player_reception_longest':'Longest reception','player_kicking_points':'Kicking points','player_field_goals_made':'Field goals made','player_extra_points_made':'Extra points made','player_tackles_assists':'Tackles + assists','player_solo_tackles':'Solo tackles','player_assists':'Assists','player_sacks':'Sacks','player_pass_rush_yds':'Pass + rush yards','player_1st_td':'First TD'},
'nba':{'player_points':'Points','player_rebounds':'Rebounds','player_assists':'Assists','player_threes':'Threes made','player_steals':'Steals','player_blocks':'Blocks','player_turnovers':'Turnovers','player_points_rebounds_assists':'Pts + reb + ast','player_points_rebounds':'Pts + reb','player_points_assists':'Pts + ast','player_rebounds_assists':'Reb + ast','player_blocks_steals':'Blocks + steals'}}
PNM={'q1':'1st quarter','h1':'1st half'};PSH={'q1':'1Q','h1':'1H'}  # period lines use the market key plus @q1 or @h1
PMK={'nfl':['player_pass_yds','player_pass_tds','player_pass_attempts','player_pass_completions','player_rush_yds','player_rush_attempts','player_rush_reception_yds','player_receptions','player_reception_yds'],'nba':['player_points','player_rebounds','player_assists','player_points_rebounds_assists']}
for sp_ in PMK:LAB[sp_].update({f'{m}@{q}':f'{PSH[q]} {LAB[sp_][m]}' for m in PMK[sp_] for q in PSH})
TEAM={'h2h':'Moneyline','spreads':'Spread','totals':'Game total','h2h@q1':'1Q winner','h2h@h1':'1H winner'}
for sp_ in LAB:LAB[sp_].update(TEAM)
ONEWAY=lambda b:.875 if b=='betmgm' else .92  # "2+ catches" prices have no under. Checked Dec 2026 on about 1,400 lines that had both: fair chance ran about 92% of the raw price, 87.5% at BetMGM.
TPAY=.49    # what a pick with no Underdog price is assumed to pay: .49 / fair chance, about what its player picks run
GPAY=.514   # moneyline, spread and total: .514 / fair chance (96 cents back per $1). From the owner's Underdog screen, Dec 25, 2026: 12 prices in 2 games came to 94 to 98 cents. PropLine does not send these.
GCUT=.953   # but a guessed price must not win a spot in a slip, so they are scored as if they paid .49. Same number in index.html
# "1+ sacks" prices have no under. Measured Dec 26, 2026 on 87 matched lines: a .25 line (half a sack is enough) runs 1.04 of that raw price, .5 (half a sack ties) .96, .75 (needs a full one) .885.
SKW={.25:1.04,.5:.96,.75:.885};SKA={};SHR=collections.defaultdict(dict)  # SHR: targets (t) and carries (c) per player, team and game, and the team's totals (tn, cn). SKA: team->(sacks it gives up a game, rank, 1 = most)
def fair1(v,T=.95):  # first touchdown: only one player wins, so shrink a book's whole list until it adds up. T: a listed player scores it first about 95% of the time (2016-26, 2,986 games)
  lo,hi=1,4
  for _ in range(40):
    k=(lo+hi)/2;lo,hi=(k,hi) if sum(x**k for x in v.values())>T else (lo,k)
  return {n:x**k for n,x in v.items()}
num=lambda v:int(v) if v==int(v) else v  # half sacks stay halves
# Books on a different number than Underdog, Dec 26, 2026. MVK: how fast the chance falls as the number rises (log odds per log of the number), fitted per bet type so a moved chance matches the books that are on that number, 56 games.
# Tested there on 1,550 lines: the moved chance was as good as the price of the books that were on that number (miss .2423 and .2439).
MVK={'player_rush_yds':1.5,'player_rush_attempts':2.25,'player_pass_attempts':3.75,'player_pass_completions':3,'player_pass_yds':4,'player_reception_yds':1,'player_receptions':2.75,'player_rush_reception_yds':.75,'player_reception_longest':.75,'player_points_rebounds':2.5,'player_points_rebounds_assists':3,'player_points_assists':2.5,'player_assists':2.25,'player_rebounds':2.25,'player_points':1.75,'player_threes':2.25,'player_rebounds_assists':3.25}
LOWS={a+b for a in('player_pass_yds','player_rush_yds','player_reception_yds','player_receptions') for b in('','@q1','@h1')}|{'player_pass_attempts','player_pass_completions','player_longest_completion','player_rush_attempts','player_rush_longest','player_rush_reception_yds','player_reception_longest','player_kicking_points','player_field_goals_made','player_solo_tackles','player_tackles_assists'}
def low(N,pt,early,t):  # N: each sportsbook's own main number. Graded at the moment Underdog fell out of step, 62 games Nov 26 to Dec 25, 2026 (offs.py): 1st quarter and half lines 30%+ under every book that has one hit 61.2% of 206 (needs 55.1). Full game 10%+ under 3 books: 53.7% of 218 at any time (needs 55.6), so only the last 3 hours count, 64.7% of 34
  if len(N)<(1 if early else 3) or min(N)<=pt:return None
  z=st.median(N)
  if z-pt<(.3 if early else .1)*max(1,z) or (not early and (pd.Timestamp(t)-NOW).total_seconds()>3*3600):return None
  return [num(z),len(N)]
def share(m,pos,pid,tm):  # his part of the team's targets or carries, in percent: last 10 games he played for this team, last 3, and what it is of. For looking only, see share.py
  b=m.partition('@')[0];z='t' if b in('player_receptions','player_reception_yds','player_reception_longest','player_reception_targets') or b=='player_rush_reception_yds' and pos!='RB' else 'c' if b in('player_rush_yds','player_rush_attempts','player_rush_longest','player_rush_reception_yds') else None
  if not z:return None
  P=PLAY[('nfl',pid)];D=[d for d in sorted(P) if P[d][3]==tm and SHR[z+'n'].get((tm,d))][-10:]
  if len(D)<4:return None
  v=[100*SHR[z].get((pid,tm,d),0)/SHR[z+'n'][tm,d] for d in D];return [round(st.mean(v)),round(st.mean(v[-3:])),z]
# How far football overs run from the books' chance by bet type, full game lines, 7,745 bets this season (overtax.py, Dec 28, 2026). Only the Overs only box ranks by it. Rerun it now and then and update these.
TAX={'player_pass_rush_yds':-.042,'player_reception_longest':-.04,'player_solo_tackles':-.036,'player_rush_yds':-.031,'player_rush_longest':-.03,'player_rush_attempts':-.03,'player_rush_reception_yds':-.02,'player_pass_interceptions':-.02,'player_pass_attempts':-.019,'player_extra_points_made':-.018,'player_pass_completions':-.017,'player_reception_yds':-.017,'player_tackles_assists':-.014,'player_longest_completion':-.008,'player_receptions':-.005,'player_assists':0,'player_field_goals_made':.008,'player_kicking_points':.014,'player_pass_yds':.014}
TAXE={'player_reception_yds@h1':-.043,'player_rush_yds@h1':-.043,'player_rush_yds@q1':-.044,'player_pass_yds@q1':-.04,'player_receptions@q1':0,'player_reception_yds@q1':0}  # early lines measured on their own, Dec 26, 2026 (study.py part 17, mostly 1 book). Any other early line: its full game number or -.0165 (all overs), whichever is lower
def tax(m):b,_,e=m.partition('@');return TAXE[m] if m in TAXE else min(-.0165,TAX.get(b,0)) if e else TAX.get(b,-.0165)
def fewrun(m,pid):  # rush yards for someone with under 3 carries a game in his last 4, mostly quarterbacks: overs hit 35.6%, needed 52.1 (99), and 38.6, 52.0 (70) on Underdog
  if m!='player_rush_yds':return 0
  D=known('nfl','player_rush_attempts',pid,PLAY[('nfl',pid)])[-4:];C=STAT.get(('nfl','player_rush_attempts',pid),{});return int(len(D)==4 and sum(C.get(z,0) for z in D)<12)
def trap(m,pid,tm,l):  # overs kept out of the slips because of his share of the offense (share.py, Dec 26, 2026; sportsbook closing lines this season, then Underdog's own the last month). Rush attempts line far under what his share says: overs hit 30.8% of 65 and 39.7% of 73, it is low for a reason. Catches line far over it: 43.4% of 196 and 32.3% of 133
  z={'player_rush_attempts':'c','player_receptions':'t'}.get(m)
  if not z or not l:return 0
  P=PLAY[('nfl',pid)];T_=SHR[z+'n'];D=[d for d in sorted(P) if P[d][3]==tm and T_.get((tm,d))]
  if len(D)<5:return 0
  v=[SHR[z].get((pid,tm,d),0)/T_[tm,d] for d in D];G_=sorted(d for t,d in T_ if t==tm)[-6:];x=st.mean(T_[tm,d] for d in G_)*(.5*st.mean(v[-3:])+.5*st.mean(v[-10:]))
  if z=='c':return int(x>=1.25*l)
  K_=known('nfl',m,pid,D[-10:]);n=sum(SHR[z].get((pid,tm,d),0) for d in K_);c=sum(STAT.get(('nfl',m,pid),{}).get(d,0) for d in K_);return int(x*(c+.66*25)/(n+25)<=.75*l)
def moved(sp,m,pt,N,have):  # N: number -> {book: chance}. Each book not in have gives its chance moved from its closest number; numbers too far off are skipped
  C={};lt=lambda x:math.log(x+.5);k=MVK.get(m,1.5) if sp=='nfl' else MVK.get(m,2.25)
  for l,v in N.items():
    d=abs(lt(l)-lt(pt)) if l>0 else 9
    if d<=.45:
      for b,q in v.items():
        if b not in have and .03<q<.97 and (b not in C or (d,abs(q-.5))<C[b][0]):C[b]=((d,abs(q-.5)),l,q)
  return {b:1/(1+math.exp(k*(lt(pt)-lt(l))-math.log(q/(1-q)))) for b,(_,l,q) in C.items()}
OPP={};RZ=collections.defaultdict(dict);TDCUT=.95  # RZ: touches and targets inside the 10. TDCUT: most books post only a yes price; beside Pinnacle and Novig's two-way prices (Dec 2026) the fair chance ran .95 to .98 of it
GS={};PER=set()  # (sport,team,date,'' or q1 or h1)->(points for,against); teams whose quarter-by-quarter stats are in
DEFM={'player_tackles_assists','player_solo_tackles','player_assists','player_sacks'};KICK={'player_kicking_points','player_field_goals_made','player_extra_points_made'}
def ranks(sp,m,tab):  # tab: DataFrame pos,opp,date,v
  ng=collections.Counter(t for s,t,d in DONE if s==sp);bad=set(zip(tab.opp[tab.v.isna()],tab.d[tab.v.isna()])) if 'd' in tab else set()
  if bad:tab=tab[[z not in bad for z in zip(tab.opp,tab.d)]];ng=ng-collections.Counter(t for t,d in bad)  # a team's game with a blank in this stat is left out, it is not a game with nothing allowed
  for pos,x in tab.groupby('pos'):
    v=x.groupby('opp').v.sum();v=pd.Series({t:v.get(t,0)/n for t,n in sorted(ng.items())}).sort_values(ascending=False,kind='stable');RK[(sp,m,pos)]={t:i+1 for i,t in enumerate(v.index)}
# --- results that are safe to grade (Dec 30, 2026, outside audit 20). Only grading reads these, so no pick, chart or average changes.
# FINAL: teams whose game is over and whose box score adds up. DID: who took part. GSTAT: what he did, only where the source really has a number. NOSTAT: he took part, but that number is missing or does not add up
FINAL=set();DID=collections.defaultdict(set);MAYBE=collections.defaultdict(set);GSTAT={};NOSTAT=set()
BLANK=set()  # (sport,stat,player,date): he played and that box score cell is empty or not a number
def real(v):  # a number we can use. Not empty (None), not NaN, not infinity. A 0 is real
  try:return v is not None and math.isfinite(v)
  except TypeError:return False
fin_=lambda x:x.where(x.abs()!=math.inf)  # a pandas column with infinity turned into a blank
TRK={}  # (sport,stat,team)->rank, 1 = gives up the most per game (pace: 1 = fastest). For the game script.
def trank(sp,m,v,least):  # v: one number per game, indexed team,date
  v=v[v.abs()!=math.inf];n=v.groupby(level=0).size();a=v.groupby(level=0).mean()[n>=least].sort_values(ascending=False);TRK.update({(sp,m,t):i+1 for i,t in enumerate(a.index)})
FORM={}  # (sport,team)->(points a game, rank, won of last 5)
VEN={}  # (sport,team,home)->[won?] oldest first
def form(sp,G,least):  # G: {(team,date):(for,against,home)}
  T=collections.defaultdict(list)
  for (t,d),(a,b,h) in sorted(G.items(),key=lambda z:z[0][1]):T[t].append((a,b));VEN.setdefault((sp,t,h),[]).append(a>b)
  P={t:st.mean(a for a,b in v) for t,v in T.items() if len(v)>=least};o=sorted(P,key=lambda t:-P[t]);FORM.update({(sp,t):(round(P[t],1),o.index(t)+1,sum(a>b for a,b in T[t][-5:]),round(st.mean(b for a,b in T[t]),1)) for t in P})
NSRC={}  # (team,day)->which copy of the box score is on file
def NBAB(M=[]):  # the NBA games on file, read once
  if not M:
    import gzip,nbabox
    with gzip.open(os.path.join(C,'nbabox.json.gz'),'rt') as f_:M.append(nbabox.frames(json.load(f_)))
  return M[0]
NBAC=dict(points=['points'],rebounds=['rebounds'],assists=['assists'],threes=['three_point_field_goals_made'],steals=['steals'],blocks=['blocks'],turnovers=['turnovers'],points_rebounds_assists=['points','rebounds','assists'],points_rebounds=['points','rebounds'],points_assists=['points','assists'],rebounds_assists=['rebounds','assists'],blocks_steals=['blocks','steals'])
NBAD={'three_point_field_goals_made':'threes'}
OPEN_=set()  # NBA only: (team,day) whose score two sources disagree on
WHERE={}  # NBA only: (player,day)->the team he played for, or was inactive for. A bet on him for another team that day is never graded
SAT=collections.defaultdict(set)  # NBA only: (sport,player)->days the final lineup lists him as inactive. Only that is a void. Dressed and not in the box score is not known, so it waits
def final_nba():  # NBA results from PropLine (nbabox.py), Dec 31, 2026. A game is only on file when its points make the score and its minutes make five men a side
  b,Q=NBAB();b=b.assign(k=b.athlete_display_name.map(key));fin,did,may,gst,nos,sat,whr=set(),collections.defaultdict(set),collections.defaultdict(set),{},set(),collections.defaultdict(set),{}
  T=collections.Counter((t,g['d']) for g in Q for t in(g['h'],g['a']));ids=collections.defaultdict(set)
  for i,k in zip(b.athlete_id,b.k):ids[k].add(i)
  dis_={g['game_id']:g.get('dis') or {} for g in Q};opn={(t,g['d']) for g in Q for t in(g['h'],g['a']) if (g.get('dis') or {}).get('team')}
  for g in Q:
    NSRC.update({(t,g['d']):g.get('src','') for t in(g['h'],g['a'])})
    for i,(n,t) in g['sat'].items():ids[key(n)].add(i)
  two={k for k,v in ids.items() if len(v)>1}  # one name, two men: nothing of theirs is graded
  if two or max(T.values(),default=0)>1:print('WARNING: NBA names shared by two men',len(two),'| teams with two games on a day',sum(n>1 for n in T.values()))
  for t,d in T:
    if T[t,d]==1:fin.add(('nba',t,d))
  for r in b.itertuples():
    if r.k in two:may[('nba',r.k)].add(r.game_date);continue
    whr[r.k,r.game_date]=r.team_abbreviation;did[('nba',r.k)].add(r.game_date)  # also a man with a few seconds, whose minutes show as 0
    x_=dis_.get(r.game_id,{}).get('full',{}).get(r.athlete_id,())  # not settled between two sources: no new grade, also not for a sum it is part of
    for m,cs in NBAC.items():
      if not set(x_)&{m,*(z for z in cs),*(NBAD.get(z,z) for z in cs)}:gst[('nba','player_'+m,r.k,r.game_date)]=sum(float(getattr(r,c)) for c in cs)
  qs={g['game_id']:g['q'] or {} for g in Q}  # quarter numbers that add up, man by man and stat by stat. None: not known
  for r in b.itertuples():
    v=qs.get(r.game_id,{}).get(r.athlete_id) or [None]*6;no=[m for m,x in zip(('points','rebounds','assists'),v) if x is None or m in dis_.get(r.game_id,{}).get('part',{}).get(r.athlete_id,())]
    for m in no+(['points_rebounds_assists'] if no else []):nos.add(('nba','player_'+m+'@',r.k,r.game_date))
  for g in Q:
    for i,(n,t) in g['sat'].items():
      if key(n) not in two:sat[('nba',key(n))].add(g['d']);whr[key(n),g['d']]=t
  FINAL.update(fin);GSTAT.update(gst);NOSTAT.update(nos);WHERE.update(whr);OPEN_.update(opn)
  for a,z in((DID,did),(MAYBE,may),(SAT,sat)):
    for k,v in z.items():a[k]|=v
# NFL zeros need two sources (Audit 21 review): being on the field is not enough. ZERO: (team, date, kind of stat) where the play by play adds up to the official weekly file, so nobody's catch or carry is missing. MORE: men the official file gives more than 0
ZERO=set();MORE=set()
ZK={'player_receptions':['rec'],'player_reception_yds':['rec'],'player_reception_longest':['rec'],'player_reception_targets':['tgt'],'player_rush_yds':['car'],'player_rush_attempts':['car'],'player_rush_longest':['car'],'player_rush_reception_yds':['rec','car'],'player_pass_attempts':['att'],'player_pass_completions':['cmp'],'player_pass_yds':['att','cmp'],'player_longest_completion':['cmp'],'player_pass_tds':['ptd'],'player_pass_interceptions':['int'],'player_pass_rush_yds':['att','cmp','car'],'player_anytime_td':['td'],'player_1st_td':['td'],'player_solo_tackles':['solo'],'player_assists':['ast'],'player_tackles_assists':['solo','ast'],'player_sacks':['sack']}
OFF={'rec':['receptions'],'tgt':['targets'],'car':['carries'],'att':['attempts'],'cmp':['completions'],'ptd':['passing_tds'],'int':['passing_interceptions'],'td':['rushing_tds','receiving_tds','special_teams_tds','def_tds','fumble_recovery_tds'],'solo':['def_tackles_solo','def_tackles_with_assist'],'ast':['def_tackle_assists'],'sack':['def_sacks']}
def final_nfl(p,s,ro,o):  # over = the play by play has END GAME and its running score is the official one. Snaps are matched by player id, not by name: Kenny and Kenneth Gainwell are one man. o: the official weekly file, or None. All or nothing, like the NBA
  T={};fin,did,may,zero,more=set(),collections.defaultdict(set),collections.defaultdict(set),set(),set();ids=ro.dropna(subset=['pfr_id']).drop_duplicates('pfr_id').set_index('pfr_id').gsis_id.to_dict()
  for gid,x in p.groupby('game_id'):
    h,a,d=x.home_team.iloc[0],x.away_team.iloc[0],str(x.game_date.iloc[0])[:10];z=s[s.game_id==gid]
    if not x.desc.fillna('').str.contains('END GAME').any() or x.total_home_score.max()!=x.home_score.iloc[0] or x.total_away_score.max()!=x.away_score.iloc[0] or set(z.team)!={h,a}:continue
    T[gid]=d;fin.update({('nfl',h,d),('nfl',a,d)})
  names=collections.defaultdict(set)
  for r in ro.itertuples():names[key(r.full_name)].add(r.gsis_id)
  for r in s[s.game_id.isin(T)].itertuples():
    d=T[r.game_id];i=ids.get(r.pfr_player_id)
    if i is None:
      for j in names.get(key(r.player),()):may[('nfl',j)].add(d)
      if key(r.player) not in names:may[('nfl?',r.team,key(r.player.split(' ',1)[-1]))].add(d)
      continue
    if r.offense_snaps>0:did[('nfl',i,0)].add(d)
    if r.defense_snaps>0:did[('nfl',i,1)].add(d)
    if r.offense_snaps>0 or r.defense_snaps>0 or r.st_snaps>0:did[('nfl',i,2)].add(d)
  if o is not None:
    q=p[p.game_id.isin(T)];r_=q[q.two_point_attempt!=1];C=collections.Counter()
    def cnt(k,x,team,v=None):
      for g,t,n in zip(x.game_id,x[team],x[v] if v else [1]*len(x)):C[k,g,t]+=n
    ps=r_[(r_.pass_attempt==1)&(r_.sack!=1)&r_.passer_player_id.notna()];cnt('rec',r_[(r_.complete_pass==1)&r_.receiver_player_id.notna()],'posteam');cnt('tgt',r_[(r_.pass_attempt==1)&r_.receiver_player_id.notna()],'posteam');cnt('car',r_[(r_.rush_attempt==1)&r_.rusher_player_id.notna()],'posteam');cnt('att',ps,'posteam');cnt('cmp',ps[ps.complete_pass==1],'posteam');cnt('ptd',ps[ps.pass_touchdown==1],'posteam');cnt('int',ps[ps.interception==1],'posteam');cnt('td',q[q.td_player_id.notna()],'td_team');cnt('sack',q[q.sack_player_id.notna()],'defteam')
    for c in q.columns:
      m=re.match(r'(solo_tackle|tackle_with_assist|assist_tackle|half_sack)_\d_player_id$',c)
      if not m:continue
      x=q[q[c].notna()]
      if m[1]=='half_sack':
        for g,t in zip(x.game_id,x.defteam):C['sack',g,t]+=.5
      else:cnt('ast' if m[1]=='assist_tackle' else 'solo',x,c.replace('_player_id','_team'))
    o=o[o.game_id.isin(T)];need_=[c for v in OFF.values() for c in v];o=o.dropna(subset=['player_id','team'])
    for k,cs in OFF.items():
      ok_=o[~o[cs].isna().any(axis=1)];bl=set(zip(o[o[cs].isna().any(axis=1)].game_id,o[o[cs].isna().any(axis=1)].team));v=ok_[cs].sum(axis=1)
      for (g,t),n in v.groupby([ok_.game_id,ok_.team]).sum().items():
        if (g,t) not in bl and abs(n-C[k,g,t])<1e-6:zero.add((t,T[g],k))
      more|={(i,T[g],k) for i,g in zip(ok_[v>0].player_id,ok_[v>0].game_id)}
  FINAL.update(fin);ZERO.update(zero);MORE.update(more)
  for a,z in((DID,did),(MAYBE,may)):
    for k,v in z.items():a[k]|=v
def load_nba():
  b=NBAB()[0].copy()
  b['min']=fin_(pd.to_numeric(b.minutes,errors='coerce').astype(float));b=b[b['min']>0];b['d']=b.game_date.astype(str).str[:10];b['k']=b.athlete_display_name.map(key)
  b['pos']=b.athlete_position_abbreviation.map(lambda x:{'PG':'G','SG':'G','G':'G','C':'C'}.get(x,'F'))
  try:final_nba()
  except Exception as e:print('WARNING: NBA results wait, not verified this run:',repr(e)[:150])
  c=dict(points=['points'],rebounds=['rebounds'],assists=['assists'],threes=['three_point_field_goals_made'],steals=['steals'],blocks=['blocks'],turnovers=['turnovers'],points_rebounds_assists=['points','rebounds','assists'],points_rebounds=['points','rebounds'],points_assists=['points','assists'],rebounds_assists=['rebounds','assists'],blocks_steals=['blocks','steals'])
  b=b.sort_values('d')
  if 'athlete_jersey' in b:nums('nba',b.k,b.athlete_jersey)
  for r in b.itertuples():
    PLAY[('nba',r.k)][r.d]=(r.opponent_team_abbreviation,r.home_away=='home',int(r.min),r.team_abbreviation);DONE.add(('nba',r.team_abbreviation,r.d));FULL[('nba',r.k)]=r.athlete_display_name;WHO[('nba',r.k)]=(r.k,r.pos,r.team_abbreviation)
  for m,cs in c.items():
    v=fin_(b[cs].astype(float)).sum(axis=1,min_count=len(cs))
    for k,d,x in zip(b.k,b.d,v):
      if x==x:STAT[('nba','player_'+m,k)][d]=x
      else:BLANK.add(('nba','player_'+m,k,d))
    ranks('nba','player_'+m,pd.DataFrame(dict(pos=b.pos,opp=b.opponent_team_abbreviation,d=b.d,v=v)))
  for k_,c_ in(('sh','field_goals_attempted'),('th','three_point_field_goals_attempted')):
    if c_ in b:
      for k,d,x in zip(b.k,b.d,b[c_].astype(float)):
        if real(x):USE[('nba',k_,k)][d]=x
  num=lambda c:fin_(b[c].astype(float));whole=lambda q,t,c:(lambda g:g.sum()[g.count()==g.size()])(q.groupby([t,'d'])[c]);u=b.assign(poss=num('field_goals_attempted')+.44*num('free_throws_attempted')-num('offensive_rebounds')+num('turnovers'))
  for m,col in(('pts','points'),('th','three_point_field_goals_made'),('ast','assists'),('reb','rebounds')):trank('nba',m,whole(u.assign(z=num(col)),'opponent_team_abbreviation','z'),10)
  x=whole(u,'team_abbreviation','poss');y_=whole(u,'opponent_team_abbreviation','poss');y_.index.names=x.index.names;trank('nba','pace',(x+y_)/2,10)
  form('nba',{(r.team_abbreviation,r.d):(int(r.team_score),int(r.opponent_team_score),int(r.home_away=='home')) for r in b.drop_duplicates(['team_abbreviation','d']).itertuples()},10)
  try:nba_periods(b)
  except Exception as e:print('WARNING: no NBA quarter stats this run:',repr(e)[:200])
  return {t.split()[-1]:a for t,a in zip(b.team_display_name,b.team_abbreviation)}
def nba_periods(b):  # b is not used: it leaves out men whose minutes show as 0, and their quarters count too. Points, rebounds and assists in the 1st quarter and 1st half, from nbabox.py. Only games where they add up
  B_=NBAB()[0];who={i:key(n) for i,n in zip(B_.athlete_id,B_.athlete_display_name)};V=collections.defaultdict(lambda:collections.defaultdict(float))
  for g in NBAB()[1]:
    h,a,d=g['h'],g['a'],g['d'];GS[('nba',h,d,'')]=(g['s'][0],g['s'][1]);GS[('nba',a,d,'')]=(g['s'][1],g['s'][0]);OPP[('nba',h,d)]=(a,1);OPP[('nba',a,d)]=(h,0)
    if not g['q']:continue
    PER.update({('nba',h,d),('nba',a,d)})
    for n,q in enumerate(('q1','h1')):
      x,y=g['per'][n];GS[('nba',h,d,q)]=(x,y);GS[('nba',a,d,q)]=(y,x)
      for i,v in g['q'].items():
        if i in who:
          x_=v[3*n:3*n+3]
          for m,z in zip(('points','rebounds','assists','points_rebounds_assists'),x_+[None if None in x_ else sum(x_)]):
            if z:V['player_'+m+'@'+q,who[i]][d]+=z
  for (m,k),v in V.items():STAT[('nba',m,k)]=dict(v)
def load_nfl():
  p=get(f'{NF}pbp/play_by_play_{NFLY}.parquet',f'pbp{NFLY}.parquet');p['d']=p.game_date.astype(str).str[:10]
  for q,hi in(('',99),('q1',1),('h1',2)):
    for g in p[p.qtr<=hi].groupby(['home_team','away_team','d'])[['total_home_score','total_away_score']].max().itertuples():
      h,a,d=g.Index;GS[('nfl',h,d,q)]=(int(g.total_home_score),int(g.total_away_score));GS[('nfl',a,d,q)]=(int(g.total_away_score),int(g.total_home_score));PER.update({('nfl',h,d),('nfl',a,d)});OPP[('nfl',h,d)]=(a,1);OPP[('nfl',a,d)]=(h,0)
  form('nfl',{(k[1],k[2]):(*v,OPP[('nfl',k[1],k[2])][1]) for k,v in GS.items() if k[0]=='nfl' and k[3]==''},4)
  p_all=p;p=p[(p.two_point_attempt!=1)].copy()
  s=get(f'{NF}snap_counts/snap_counts_{NFLY}.parquet',f'snap{NFLY}.parquet');ro=get(f'{NF}rosters/roster_{NFLY}.parquet',f'ros{NFLY}.parquet')
  gm=p.drop_duplicates('game_id').set_index('game_id')[['d','home_team','away_team']]
  try:o_=get(f'{NF}stats_player/stats_player_week_{NFLY}.parquet',f'off{NFLY}.parquet')
  except Exception as e:o_=None;print('WARNING: no official NFL weekly file, so zeros wait:',type(e).__name__)
  try:final_nfl(p_all,s,ro,o_)
  except Exception as e:print('WARNING: NFL results wait, not verified this run:',repr(e)[:150])
  for g in gm.itertuples():DONE.update({('nfl',g.home_team,g.d),('nfl',g.away_team,g.d)})
  posm=ro.drop_duplicates('gsis_id').set_index('gsis_id').position.to_dict();ro['k']=ro.full_name.map(key)
  if 'jersey_number' in ro:nums('nfl',ro.gsis_id,ro.jersey_number)
  for r in ro.itertuples():FULL[('nfl',r.gsis_id)]=r.full_name;WHO[('nfl',r.k,r.team)]=(r.gsis_id,r.position,r.team)
  s=s[s.game_id.isin(gm.index)]
  for r in s.itertuples():
    w=WHO.get(('nfl',key(r.player),r.team))
    if w:g=gm.loc[r.game_id];PLAY[('nfl',w[0])][g.d]=(r.opponent,g.home_team==r.team,(round(100*r.offense_pct),round(100*r.defense_pct)),r.team)
  t=p[(p.pass_attempt==1)&p.receiver_player_id.notna()].copy();t['receiving_yards']=t.receiving_yards.fillna(0)
  r=p[(p.rush_attempt==1)&p.rusher_player_id.notna()];q=p[(p.pass_attempt==1)&(p.sack!=1)&p.passer_player_id.notna()]
  for z_,x_,c_ in(('t',t,'receiver_player_id'),('c',r,'rusher_player_id')):
    N_=x_.groupby(['posteam','d']).size().to_dict()
    for (i_,tm_,d_),v_ in x_.groupby([c_,'posteam','d']).size().items():SHR[z_][i_,tm_,d_]=v_
    SHR[z_+'n'].update(N_)
  kk=p[p.kicker_player_id.notna()].copy();ko=kk.play_type=='kickoff';kk.loc[ko,'defteam']=kk.loc[ko,'posteam']  # on a kickoff the kicker's own team is listed as the defense, which split his game in two
  for m,x,c in(('opass',p[p.pass_attempt==1],'passing_yards'),('orun',p[p.rush_attempt==1],'rushing_yards')):trank('nfl',m,x.groupby(['posteam','d'])[c].sum(),4)
  trank('nfl','pass',p[p.pass_attempt==1].groupby(['defteam','d']).passing_yards.sum(),4);trank('nfl','run',p[p.rush_attempt==1].groupby(['defteam','d']).rushing_yards.sum(),4)
  def put(m,ser,rank=True):
    ser=ser.dropna().astype(float);inf_={z[:2] for z in ser[ser.abs()==math.inf].index};BLANK.update(('nfl',m,a,b) for a,b in inf_);ser=fin_(ser);i=[z[0] for z in ser.index];d=[z[1] for z in ser.index];o=[z[2] for z in ser.index]
    T_=collections.Counter()  # a player can have two entries in one game (tackles while his own team had the ball), so add them up
    for a,b,v in zip(i,d,ser):T_[(a,b)]+=float(v)
    for (a,b),v in T_.items():
      if (a,b) not in inf_:STAT[('nfl',m,a)][b]=v
    if rank:ranks('nfl',m,pd.DataFrame(dict(pos=[posm.get(a,'?') for a in i],opp=o,d=d,v=ser.values)))
  def G(df,c):return df.groupby([c,'d','defteam'])
  g=G(t,'receiver_player_id');h=G(r,'rusher_player_id');z=G(q,'passer_player_id');k=G(kk,'kicker_player_id')
  put('player_receptions',g.complete_pass.sum());put('player_reception_targets',g.size());a=g.receiving_yards.sum();put('player_reception_yds',a);put('player_reception_longest',g.receiving_yards.max())
  b=h.rushing_yards.sum();put('player_rush_yds',b);put('player_rush_attempts',h.size());put('player_rush_longest',h.rushing_yards.max());a.index.names=b.index.names=['i','d','o'];put('player_rush_reception_yds',a.add(b,fill_value=0))
  put('player_pass_yds',z.passing_yards.sum());a=z.passing_yards.sum();b=h.rushing_yards.sum();b=b[[posm.get(i[0])=='QB' for i in b.index]];a.index.names=b.index.names=['i','d','o'];put('player_pass_rush_yds',a.add(b,fill_value=0));put('player_pass_attempts',z.size());put('player_pass_completions',z.complete_pass.sum());put('player_pass_interceptions',z.interception.sum());put('player_pass_tds',z.pass_touchdown.sum());put('player_longest_completion',z.passing_yards.max())
  sc=p[p.td_player_id.notna()].copy();sc['def']=[a if t==h else h for a,h,t in zip(sc.away_team,sc.home_team,sc.td_team)];put('player_anytime_td',sc.groupby(['td_player_id','d','def']).size())
  a=p[p.touchdown==1].sort_values(['game_id','play_id']).groupby('game_id').head(1).play_id;put('player_1st_td',sc[sc.index.isin(a.index)].groupby(['td_player_id','d','def']).size(),0)
  for x,c in((t,'receiver_player_id'),(r,'rusher_player_id')):
    for (i,d),n in x[x.yardline_100<=10].groupby([c,'d']).size().items():RZ[i][d]=RZ[i].get(d,0)+int(n)
  f=k.field_goal_result.apply(lambda v:(v=='made').sum());x=k.extra_point_result.apply(lambda v:(v=='good').sum());put('player_field_goals_made',f);put('player_extra_points_made',x);put('player_kicking_points',3*f+x)
  for i,d,o in f.index:PLAY[('nfl',i)].setdefault(d,(o,None,(0,0),None))
  for (i,d),v in kk[kk.play_type=='field_goal'].groupby(['kicker_player_id','d']).size().items():USE[('nfl','fg',i)][d]=int(v)
  for n,hi in(('q1',1),('h1',2)):
    T,R_,Q=[x[x.qtr<=hi] for x in(t,r,q)];g=G(T,'receiver_player_id');h=G(R_,'rusher_player_id');z=G(Q,'passer_player_id');P=lambda m,v:put(f'{m}@{n}',v,0)
    P('player_receptions',g.complete_pass.sum());a=g.receiving_yards.sum();P('player_reception_yds',a);b=h.rushing_yards.sum();P('player_rush_yds',b);P('player_rush_attempts',h.size());a.index.names=b.index.names=['i','d','o'];P('player_rush_reception_yds',a.add(b,fill_value=0))
    P('player_pass_yds',z.passing_yards.sum());P('player_pass_attempts',z.size());P('player_pass_completions',z.complete_pass.sum());P('player_pass_tds',z.pass_touchdown.sum())
  def tk(pat):
    c=[x for x in p.columns if re.match(pat,x)];return pd.concat([p[['d','posteam',x]].rename(columns={x:'i'}).dropna() for x in c]).groupby(['i','d','posteam']).size()
  so=tk(r'(solo_tackle|tackle_with_assist)_\d_player_id');as_=tk(r'assist_tackle_\d_player_id');put('player_solo_tackles',so,0);put('player_assists',as_,0);put('player_tackles_assists',so.add(as_,fill_value=0),0)
  put('player_sacks',tk(r'sack_player_id$').add(tk(r'half_sack_\d_player_id')*.5,fill_value=0),0)
  a=p[p.posteam.notna()].groupby(['posteam','d']).sack.sum().groupby(level=0).mean().sort_values(ascending=False);SKA.update({t:(round(float(v),1),i+1) for i,(t,v) in enumerate(a.items())})
  return NFLT
# --- how much he gets the ball, for "What we like" and "What to watch" on the player card. Shown only, it never touches a pick: shots, targets and carries did not beat the books in any test.
UKIND={'nba':{'player_threes':'th',**{m:'sh' for m in('player_points','player_points_rebounds_assists','player_points_rebounds','player_points_assists')}},
'nfl':{**{m:'player_reception_targets' for m in('player_receptions','player_reception_yds','player_reception_longest')},**{m:'player_rush_attempts' for m in('player_rush_yds','player_rush_longest')},**{m:'player_pass_attempts' for m in('player_pass_yds','player_pass_completions','player_pass_tds','player_longest_completion','player_pass_interceptions')},'player_kicking_points':'fg','player_field_goals_made':'fg'}}
def usage(sp,m,pid,D):  # [kind, a game this season, a game in his last 5], games he played
  k=UKIND[sp].get(m);A=(STAT.get((sp,k,pid)) if k and k.startswith('player_') else USE.get((sp,k,pid))) if k else None
  D=known(sp,k,pid,D) if k and k.startswith('player_') else [d for d in D if real((A or {}).get(d))] if sp=='nba' else D  # his shots and targets have their own valid games
  if not A or len(D)<5:return None
  v=[A.get(d,0) for d in D];return [{'player_reception_targets':'t','player_rush_attempts':'c','player_pass_attempts':'p'}.get(k,k),round(st.mean(v),1),round(st.mean(v[-5:]),1)]
# --- what is needed
# Good price before kickoff (buzz.py, his yes, Dec 28, 2026): full-game unders and pass yards overs, 3+ books, worth .97+, nothing over 1.95x. On the last board before kickoff, Nov 28 to Dec 27, 2026: 253 picks, 57.3% hit, needed about 54, both halves; 33 buzzes in 18 days, 3 on a Sunday. Only for the alert, its box and Record, never for slips. Unders on under 1 catch are bench players, left out.
GPM={'player_pass_yds','player_pass_attempts','player_pass_completions','player_longest_completion','player_rush_yds','player_rush_attempts','player_rush_longest','player_reception_yds','player_receptions','player_reception_longest','player_rush_reception_yds'}
def goodp(r):  # 'u', 'o' or ''
  if PP or r['mk'] not in GPM or r['n']<3 or r.get('q') or r.get('z') or r.get('tm'):return ''
  if r['um'] and r['um']*1.87<=1.951 and (1-r['f'])*r['um']/BE>=.97 and not(r['mk']=='player_receptions' and r['l']<1):return 'u'
  return 'o' if r['mk']=='player_pass_yds' and r['om'] and r['om']*1.87<=1.951 and not r.get('wx') and r['f']*r['om']/BE>=.97 else ''
def goodm(r):return r.get('gdp')=='u' and r['mk'].startswith(('player_rush','player_reception'))  # rushing and catching unders carry the lean, the rest are backups (kinds3.py). Sent to the page and news.py as gdm
LOG=[]
for f in sorted(glob.glob(W+'/log/lines-*.csv')):LOG+=pd.read_csv(f,dtype=str,keep_default_na=False).to_dict('records')
SL=rd('log/slips.json',[]);QL=rd('log/quiet.json',[]);OD=[json.load(open(f)) for f in FILES]
sp_of=lambda d:'nba' if 'nba' in d['sport_key'] else 'nfl'
EV=__import__('hashlib').sha256(open(os.path.abspath(__file__),'rb').read()).hexdigest()[:10]  # which engine made this board
OLDER=rd('log/older.json',{})  # what the second look at the older results found, kept so the box scores are only fetched for it once per engine
need={sp_of(d) for d in OD}|{r['sport'] for r in LOG if r['res']==''}|{s['sport'] for s in SL if s['res'] and not s.get('gv') and (OLDER.get(s['sport']) or {}).get('ev')!=EV}
TM={}
for sp_,fn in(('nba',load_nba),('nfl',load_nfl)):
  if sp_ in need:
    try:TM[sp_]=fn()
    except Exception as e:print('WARNING: no',sp_,'box scores this run:',repr(e)[:200])
OD=[d for d in OD if sp_of(d) in TM]
if BLANK:print('WARNING: blank box score cells, left out of that stat, not read as 0:',len(BLANK))
SEEN={(sp_,v[3],d) for (sp_,_),P in PLAY.items() for d,v in P.items() if v[3]}  # games whose player list is in, so a missing player really sat out
GL={'nfl':[],'nba':[]};GI={}  # game labels for the page, stored once per set of games: [month/day, opponent, home]
try:
  import gzip
  with gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'h2h.json.gz'),'rt') as f_:H2=json.load(f_)  # past seasons, built by h2h.py once a year
except Exception as e:H2={};print('WARNING: no past seasons for H2H:',repr(e)[:120])
def h2h(sp,pid,m,op,tm,D,V):  # every game against tonight's opponent, oldest first: [month/day, year, his team then if different, value]. Only for looking, never for picking
  J=H2.get(sp) or {};K=J.get('m',[]);o=[]
  for d,t,a,b,z in ((J.get('p') or {}).get(pid) or {}).get(op,[]):
    v={K[i]:x for i,x in z};use=v.get(m)
    if m in v and not real(use):continue
    if use is None and (sp=='nba' or m in KICK or (b if m in DEFM else a)>0) and not ('@' in m and sp=='nba' and d in J.get('nq',[])):use=0
    if use is not None and ('@' not in m or m.partition('@')[0] in PMK[sp]):o.append([d,t,use])
  o+=[[d,t,v] for d,t,v in D_(sp,pid,op,D,V)]
  return [[f'{int(d[5:7])}/{int(d[8:])}',d[2:4],'' if t in(tm,None) else t,num(v)] for d,t,v in o[-10:]]
def D_(sp,pid,op,D,V):
  P=PLAY.get((sp,pid),{});return [(d,P[d][3],v) for d,v in zip(D,V) if P[d][0]==op]
def glist(sp,G):
  k=(sp,tuple(G))
  if k not in GI:GI[k]=len(GL[sp]);GL[sp].append([[f'{int(d[5:7])}/{int(d[8:])}',o or '',1 if h is None else int(h)] for d,o,h in G])
  return GI[k]
def satout(pid,d,tm):return d in SAT.get(('nba',pid),()) and WHERE.get((pid,d))==tm
def gaps(sp,pid,tm,D,date):  # [team games missed since he last played, missed in the team's last 10, last game played]
  T=sorted(d for a,t,d in SEEN if a==sp and t==tm and d<date);P=PLAY.get((sp,pid),{})
  if sp=='nba':T=[d for d in T if d in P or satout(pid,d,tm)]  # missed only when the lineup has him inactive for this team. Dressed and not in the box score, no usable lineup, or a few seconds on the floor: nobody can say he missed it, so the game is not counted either way
  if not T or not D:return None
  mv=P[D[-1]][3] not in(tm,None);n10=T[-10:];return [0 if mv else sum(d>D[-1] for d in T),0 if any(P[d][3] not in(tm,None) for d in D[-10:]) else sum(d not in D for d in n10),f'{int(D[-1][5:7])}/{int(D[-1][8:])}',len(n10),int(mv)]
def played(sp,pid,m):
  P=PLAY.get((sp,pid),{});i=1 if m in DEFM else 0
  return {d:v for d,v in P.items() if ('@' not in m or (sp,v[3],d) in PER) and (sp=='nba' or m in KICK or v[2][i]>0 or d in STAT.get((sp,m,pid),{}))}
def tres(m,s):return s[0]+s[1] if m=='totals' else s[0]-s[1]  # total points, or this team's winning margin
def zero(sp,m,pid,d,team):  # he played and nothing usable is listed for this stat. 'real': a checked 0. 'likely': nothing says otherwise, it stays a 0 (dropping every unchecked 0 would hide bad games and flatter overs). 'missing': blank, or the sources contradict each other. Then the game is left out of this stat only
  b=m.partition('@')[0]
  if (sp,m,pid,d) in BLANK or (sp,b,pid,d) in BLANK:return 'missing'
  if not any(k[0]==sp for k in FINAL):return 'likely'  # nothing could be checked this run: as before
  a=actual(sp,pid,m,team,d)
  if a=='void':return 'missing'  # one source has him playing, the other says he did not
  if a!='':return 'real' if float(a)==0 else 'missing'
  if (sp,team,d) not in FINAL:return 'likely'
  if d in MAYBE.get((sp,pid),()) or sp=='nba':return 'missing'
  return 'missing' if any((pid,d,k) in MORE for k in ZK.get(b,())) and ('@' not in m or d not in STAT.get((sp,b,pid),{})) else 'likely'
KN={}
def known(sp,m,pid,D):  # the games of D with a number we can use for this stat, oldest first
  S=STAT.get((sp,m,pid),{});P=PLAY.get((sp,pid),{});b=m.partition('@')[0]+'@';o=[]
  for d in sorted(D):
    v=S.get(d)
    if d in S and not real(v):continue  # an empty, NaN or infinite entry is never a 0, also when nothing could be checked this run
    if v is not None and '@' in m and (sp,b,pid,d) in NOSTAT:continue  # his plays do not add up to his box score, so the quarter can't be trusted. Grading refuses it too
    if v is None:
      k=(sp,m,pid,d)
      if k not in KN:KN[k]=zero(sp,m,pid,d,P[d][3]) if d in P else 'likely'
      if KN[k]=='missing':continue
    o.append(d)
  return o
def actual(sp,pid,m,team,date):  # his final number, 'void' when he did not take part, '' when it is not known for sure. '' is never graded (Dec 30, 2026, outside audit 20)
  if (sp,team,date) not in FINAL:return ''
  if m in TEAM:
    s=None if sp=='nba' and (team,date) in OPEN_ else GS.get((sp,team,date,m.partition('@')[2]));return '' if s is None else str(float(tres(m,s)))
  if sp=='nba':
    if date in MAYBE.get(('nba',pid),()) or WHERE.get((pid,date))!=team:return ''  # nobody can say, or he was with another team that day
    if date not in DID.get(('nba',pid),()):return 'void' if date in SAT.get(('nba',pid),()) else ''  # inactive is inactive, whether or not the quarters are in
  if '@' in m and (sp,team,date) not in PER:return ''
  if sp=='nba':
    if '@' in m:return '' if ('nba',m.partition('@')[0]+'@',pid,date) in NOSTAT else (lambda v:str(v) if real(v) else '')(STAT.get((sp,m,pid),{}).get(date,0.0))
    v=GSTAT.get((sp,m,pid,date));return str(v) if real(v) else ''
  v=STAT.get((sp,m,pid),{}).get(date)
  if (sp,m,pid,date) in BLANK or date in STAT.get((sp,m,pid),{}) and not real(v):return ''
  if v is not None:return str(v)  # he has the stat, so he played, whatever the snap file calls him
  if m in KICK:return '' if date in DID.get(('nfl',pid,2),()) or date in MAYBE.get(('nfl',pid),()) else 'void'  # he was out there and no kick of any kind is listed: nobody can say
  if date in DID.get(('nfl',pid,1 if m in DEFM else 0),()):  # on the field, and nothing listed. A 0 only when the plays add up to the official file for his team and that file gives him nothing either
    b_=m.partition('@')[0];ks=ZK.get(b_);full='player_anytime_td' if b_=='player_1st_td' else b_ if '@' in m else None  # a quarter, a half or the first touchdown can be 0 while his whole game is not. Then we need his whole game too, so his plays are all there
    has=bool(full) and STAT.get((sp,full,pid),{}).get(date) is not None;return '0.0' if ks and all((team,date,k) in ZERO and (has or (pid,date,k) not in MORE) for k in ks) else ''
  ln=key((FULL.get(('nfl',pid),'') or '').split(' ',1)[-1])
  return '' if date in MAYBE.get(('nfl',pid),()) or date in MAYBE.get(('nfl?',team,ln),()) else 'void'
# --- grade
def fits(sp,date,team,g):  # NBA: the bet's own game has to be known and be the one on file: the same day and the same two teams (a team never plays twice on a day here, see final_nba). A bet that doesn't say its game, or a game we don't hold, waits
  o=OPP.get((sp,team,date));return sp!='nba' or bool(o) and '@' in str(g or '') and set(str(g).split('@'))=={team,o[0]}
SRC=lambda sp,team,date:NSRC.get((team,date),'') if sp=='nba' else ''  # which box score a new NBA grade came from
new=0;stale=lambda d:(pd.Timestamp(TODAY)-pd.Timestamp(d)).days>10
for r in LOG:
  if r['res']=='' and r['date']<=TODAY:
    r['res']=actual(r['sport'],r['pid'],r['market'],r['team'],r['date']) if fits(r['sport'],r['date'],r['team'],r['game']) else '';r['src']=SRC(r['sport'],r['team'],r['date']) if r['res']!='' else '';new+=r['res']!='';r['gv']='2' if r['res']!='' else ''  # no result found is not a void: it stays open
GKEY0={(r_['sport'],r_['date'],t_):r_['game'] for r_ in LOG for t_ in r_['game'].split('@')}
def leg(l,s):
  if not fits(s['sport'],s['date'],l['t'],l.get('g') or GKEY0.get((s['sport'],s['date'],l['t']))):return ''
  a=actual(s['sport'],l['pid'],l['mk'],l['t'],s['date'])
  if a!='' and s['sport']=='nba' and not l.get('r'):l['src']=SRC('nba',l['t'],s['date'])  # which copy of the box score this leg was graded from. Legs graded before stay as they are, without one
  if a in('','void'):return a
  a=float(a);return 'push' if a==l['l'] else 'won' if (a>l['l'])==(l['s']=='o') else 'lost'
for s in SL+QL:  # QL: the quiet test slips, see below
  if s['res']=='lost':  # already graded, that never changes. This only fills in the legs that finished later, so Flex can be counted
    for l in s['legs']:l['r']=l.get('r') or leg(l,s)
  if s['res']:continue
  for l in s['legs']:l['r']=l.get('r') or leg(l,s)
  R=[l['r'] for l in s['legs']];k=[l for l in s['legs'] if l['r']=='won']
  if 'lost' in R:s['res'],s['ret'],s['gv']='lost',0,2;s.pop('nv',None)  # gv 2: graded with the checked results. Slips without it were graded before Dec 30, 2026 and are never changed
  elif not all(R) and stale(s['date']):s['nv']=1  # over 10 days and still no result we trust: shown as Not verified, never counted
  elif all(R):
    s.pop('nv',None);s['gv']=2;b=BASE.get(len(k),1)
    if len(k)>1:
      for l in k:b*=l['x']
    s['res'],s['ret']=('won' if len(k)>1 else 'refund'),round(2*b*(s.get('cut',1) if len(k)>1 else 1),2)
FLEX={3:(3,1),4:(6,1.5),5:(10,2,.4)} if PP else {3:(3.25,1.09),4:(6,1.4),5:(10,2.5)}  # all hit, one miss, and on PrizePicks two misses. Same as FLEX in index.html
# A 4 leg basketball Flex at Underdog starts from 7.2 (60% of Standard at the checkout, twice on Jan 2, 2027).
# F4V is the one switch, for Record and for the page: the page only reads it from the board (flex4_board), so neither can start without the other.
# start: the first full day after the release, 'YYYY-MM-DD'. Empty = not released. stop: to roll back, set the first day without it. NEVER delete a version or put the older engine back: slips saved under it still need it here to be read.
# Each new slip is stamped with its payout and version (fb, fv). A slip without a stamp is read at 6 for good. Only slips built with 4 legs: what Underdog pays when a 5 leg Flex loses a leg to a void or a push has never been seen, so that stays at 6.
F4V={1:dict(pay=7.2,start='2027-01-03',stop='')}
isday=lambda x:isinstance(x,str) and bool(re.fullmatch(r'\d{4}-\d\d-\d\d',x))
def f4live(v,day):V=F4V.get(v) or {};return isday(V.get('start')) and isday(day) and day>=V['start'] and (not V['stop'] or day<V['stop'])
def f4fit(s):return not PP and s.get('sport')=='nba' and len(s.get('legs') or [])==4
def flex4_board():v=max(F4V);V=F4V[v];return dict(v=v,**V) if isday(V['start']) and not PP else None
def stamp4(Q):  # only new slips. A stamp that is there, good or odd, is never touched
  for s in Q:
    if f4fit(s) and not s['res'] and 'fb' not in s and 'fv' not in s:
      for v in F4V:
        if f4live(v,s['date']):s['fb'],s['fv']=F4V[v]['pay'],v
def odd4(s):  # '' when the stamp is fine or there is none, else what is wrong with it. An odd one stays in the file as it is, is left out of Flex against Standard, and is counted
  if 'fb' not in s and 'fv' not in s:return ''
  v,b=s.get('fv'),s.get('fb')
  if PP:return 'PrizePicks'
  if s.get('sport')!='nba':return 'not basketball'
  if len(s.get('legs') or [])!=4:return 'not 4 legs'
  if type(v) is not int or v not in F4V:return 'unknown version'
  if type(b) is not float or b!=F4V[v]['pay']:return 'not that version\'s payout'
  return '' if isday(F4V[v]['start']) and isday(s.get('date')) and s['date']>=F4V[v]['start'] else 'from before the start'  # a later stop never makes a saved stamp odd
def flex(s):  # (legs missed, $2 back on Flex), or None until every leg is graded. Voids and pushes drop out, and a 2 leg slip has no Flex
  R=[l.get('r') for l in s['legs']]
  if not all(R) or odd4(s):return None
  k=[l for l in s['legs'] if l['r']=='won'];x=R.count('lost');n=len(k)+x
  if not x:
    b=s.get('fb',FLEX[4][0]) if n==4==len(s['legs']) else FLEX[n][0] if n in FLEX else BASE.get(n,1)
    if n>1:
      for l in k:b*=l['x']
    return 0,2*b
  if n not in FLEX or x>=len(FLEX[n]):return x,0
  b=FLEX[n][x]
  for l in k:b*=min(1,l['x'])
  return x,2*b
# --- what a slip's money means (Dec 30, 2026, outside audit 20). None of these slips was ever placed, so all of it is simulated. s['ret'] is never changed.
# full: every pick from its own game at Underdog's listed prices, which matched the checkout five times out of five. shared: two picks in one game, Underdog cut those by 0 to 42% (payouts.csv), so a win is a range. guess: a game bet, or a pick with no listed price
CUTMAX=.425
GKEY={}
for r_ in LOG:
  for t_ in r_['game'].split('@'):GKEY[(r_['sport'],r_['date'],t_)]=r_['game']
def gof(s,l):return l.get('g') or GKEY.get((s['sport'],s['date'],l['t']),l['t'])
def shared(s):G=[gof(s,l) for l in s['legs']];return len(set(G))<len(G)
def basis(s):return 'shared' if shared(s) else 'guess' if any(l['mk'] in TEAM for l in s['legs']) or 9<=s['size']<100 else 'full'
def paid(s):return s['res']=='won' and shared(s)  # only a win can be cut. Money back after voids is the stake, never less
def low_(s,v):return round(v/s.get('cut',1)*(1-CUTMAX),2) if paid(s) else v  # an example, not a floor: what it pays with the biggest cut we've seen at a checkout
def high_(s,v):return round(v/s.get('cut',1),2) if paid(s) else v
def odds_(s):return s['shown'] if s.get('shown') is not None else s['prob']  # a saved 0 is a 0
def flexlow(s,v):return v[1]*(1-CUTMAX) if shared(s) and sum(l.get('r')=='won' for l in s['legs'])>1 else v[1]  # same for Flex: a refund is not cut
def srow(q,*k):  # slips, won, expected, bet, back at full price, left out of expected, back at the biggest cut, wins that share a game
  u=sum(s.get('how')=='hidden' for s in q);return [*k,len(q),sum(s['res']=='won' for s in q),round(sum(odds_(s) for s in q if s.get('how')!='hidden'),2),2*len(q),round(sum(high_(s,s['ret']) for s in q),2),u,round(sum(low_(s,s['ret']) for s in q),2),sum(s['res']=='won' and shared(s) for s in q)]
def flexes(Q):  # by legs: slips, missed by one, Standard back, Flex back, then both at the biggest cut, and how many share a game. Only slips with every leg graded, so both sides count the same ones
  O=[]
  for z in(3,4,5):
    q=[(s,v) for s in Q if s['res'] and len(s['legs'])==z for v in [flex(s)] if v]
    if q:O.append([z,len(q),sum(v[0]==1 for s,v in q),round(sum(high_(s,s['ret']) for s,v in q),2),round(sum(v[1] for s,v in q),2),round(sum(low_(s,s['ret']) for s,v in q),2),round(sum(flexlow(s,v) for s,v in q),2),sum(shared(s) for s,v in q)])
  return O
# --- injury bump: who gains when a regular sits. Weights fitted on past seasons (NBA 2024-26, NFL 2023-25), checked on the current one.
# each weight list: same-position work left over, all work left over, what this player did in earlier games without the biggest absentee
BW={'nba': {'player_points': [0.1018, 0.4317, 0.3913], 'player_rebounds': [0.1186, 0.3784, 0.4301], 'player_assists': [0.1666, 0.3513, 0.4403], 'player_threes': [0.1021, 0.3149, 0.3276]}, 'nfl': {'player_reception_targets': [0.3345, 0.1174, 0.6412], 'player_receptions': [0.3053, 0.149, 0.4687], 'player_reception_yds': [0.3162, 0.0594, 0.3544], 'player_rush_attempts': [0.4663, 0.108, 1.2119], 'player_rush_yds': [0.4976, -0.0522, 1.3286]}}
JOB={'player_reception_targets':3,'player_receptions':2,'player_reception_yds':22.5,'player_rush_attempts':4.5,'player_rush_yds':18}  # NFL: the absentee must really do this job
PARTS={'player_points_rebounds_assists':['player_points','player_rebounds','player_assists'],'player_points_rebounds':['player_points','player_rebounds'],'player_points_assists':['player_points','player_assists'],'player_rebounds_assists':['player_rebounds','player_assists'],'player_rush_reception_yds':['player_rush_yds','player_reception_yds']}
avg=lambda v:sum(v)/len(v) if v else 0
def bumps(sp,tm,date,outs):  # an average is None, not 0, when fewer than MINV of his games have the stat. A bump that needs a None is left out
  MINV=4 if sp=='nba' else 2
  def mean(m,p,D):K=known(sp,m,p,D);return (avg([STAT.get((sp,m,p),{}).get(d,0) for d in K]) if K else None,len(K))
  WN,mg,sh=(15,10,12) if sp=='nba' else (6,4,15);MK=list(BW[sp]);prior=sorted(d for a,t,d in DONE if a==sp and t==tm and d<date);rec=set(prior[-WN:]);av={};has={}
  ps={v[0]:v[1] for z,v in WHO.items() if z[0]==sp and v[2]==tm and (sp=='nba' or v[1] in('QB','RB','WR','TE','FB'))}
  for p,pos in ps.items():
    h=[d for d in prior if d in PLAY.get((sp,p),{}) and PLAY[(sp,p)][d][3]==tm and (sp=='nba' or PLAY[(sp,p)][d][2][0]>0)];q=h[-WN:]
    if len(q)<mg-2 or not rec&set(h):continue
    use=lambda d,p=p:PLAY[(sp,p)][d][2] if sp=='nba' else PLAY[(sp,p)][d][2][0]
    av[p]=dict({m:x if n>=MINV else None for m in MK for x,n in [mean(m,p,q)]},use=avg([use(d) for d in q]),pos=pos,q=q);has[p]=set(h)
  reg=lambda a:a['use']>=24 if sp=='nba' else (a['player_reception_targets'] or 0)>=3.5 or (a['player_rush_attempts'] or 0)>=6
  off=lambda p,d:d not in has[p] and (sp!='nba' or satout(p,d,tm))  # a game we can say he missed
  miss=[p for p in outs if p in av and reg(av[p])];info=[(p,sum(off(p,d) for d in prior[-WN:]),sum(d in has[p] or off(p,d) for d in prior[-WN:]),(lambda v:round(max(v),1) if v else None)([x for x in ([av[p]['player_points']] if sp=='nba' else [av[p]['player_reception_targets'],av[p]['player_rush_attempts']]) if x is not None])) for p in miss];res={}
  if not miss:return res,info
  for p,a in av.items():
    if p in outs or a['use']<sh:continue
    F={m:avg([d in has[m] for d in a['q'] if d in has[m] or off(m,d)]) for m in miss};
    for m in MK:
      if any(v[m] is None for z,v in av.items() if z in miss or z not in outs):continue
      can=[z for z in miss if sp=='nba' or av[z][m]>=JOB[m]];big=max(can,key=lambda z:av[z]['use']*F[z],default=None)
      wo=[d for d in prior if d in has[p] and off(big,d) and d>=min(has[big])] if big else []
      same=sum(av[z][m]*F[z] for z in miss if av[z]['pos']==a['pos']);al=sum(av[z][m]*F[z] for z in miss)
      tot=sum(v[m] for z,v in av.items() if z not in outs) or 1;ts=sum(v[m] for z,v in av.items() if z not in outs and v['pos']==a['pos']) or 1
      wa,wn=mean(m,p,wo);dr=wn/(wn+5)*(wa-a[m]) if wn else 0
      w=BW[sp][m];res[(p,m)]=(a[m],w[0]*same*a[m]/ts+w[1]*al*a[m]/tot+w[2]*dr)
    for k,z in PARTS.items():
      if all((p,m) in res for m in z):res[(p,k)]=(sum(res[(p,m)][0] for m in z),sum(res[(p,m)][1] for m in z))
  return res,info
# --- weather. Tested Dec 2026 on 2021-26 with stand-in lines that already knew the game total. Overs normally hit 50-52%.
# Pass yards: 32% in 15+ mph wind, 40% in rain, 29% in snow, 43% at 32 degrees or colder. Catches: 44%, 44%, 38%, 50%. Kicking points: 46%, 44%, 41%, 40%. At 85+ degrees pass and catch overs hit 44%.
# Wind and rain did not lift rushing overs. Snow did (62%, but only 14 games). Calm or indoor games were ordinary, so good weather is never a reason.
def weather(gn):
  t,c=gn.get('temp'),(gn.get('cond') or '').lower();wet=(gn.get('pp') or 0)>=50 or bool(re.search('rain|drizzle|shower|thunder|snow|sleet',c));F=[]
  if (gn.get('wind') or 0)>=15:F.append('wind')
  if wet:F.append('snow' if 'snow' in c or t is not None and t<=33 else 'rain')
  if t is not None and t<=32:F.append('cold')
  if t is not None and t>=85:F.append('heat')
  return F
def badwx(lab,line,F):  # why this over is a poor idea in this weather, or ''
  ps=re.search(r'pass (y|a|\+)|compl',lab,re.I);ct=re.search('recei|recepti',lab,re.I);kk=re.search('kicking|field goals',lab,re.I);W=dict(wind='Windy',rain='Rain likely',snow='Snow likely',cold='Very cold',heat='Very hot')
  for f in F:
    if (ps and line>7.5) or (ct and (line>7.5 or line>=2.5 and re.search('receptions|targets',lab,re.I)) and f!='cold') or (kk and f!='heat'):return W[f]
  return ''
# --- The Hail Mary and The Buzzer Beater: harder overs with reasons behind them
# Tested Dec 2026 on NFL 2021-26 and NBA 2022-27 box scores with harder stand-in lines: no reasons went over 38-39%, one 42-43%, two 46-48%, three 51-52%, alike in both halves.
# Real sportsbooks price some of this in already, so the page shows the books' chance, never a bonus for reasons. The Record tab tracks it.
# Early lines (1st quarter and half) can be legs too, two at most. They need an Underdog price, and two reasons when fewer than 3 books price them.
SMALL=lambda m,l:not re.search('pass|completion|tackle|anytime',m) and l<=(9.5 if 'yds' in m or 'longest' in m or m.startswith('player_points') else 1.5)
CY={'q1':(.89,.975),'h1':(.92,.98)}  # over .5 receiving yards = a catch that gained. Of players with a catch, this share had a yard or more by then (backs, everyone else). 2021-26, about 28,000 player games
PRICES=collections.defaultdict(dict)
SW={'nfl':[],'nba':[]};SWNO={'player_1st_td','player_pass_tds','player_pass_interceptions','player_extra_points_made','player_assists','player_solo_tackles','player_turnovers'}
# A soft football defense gets no credit since Dec 26, 2026: 2,158 overs over the full season hit 49.1% when the books said 49.8. Early rushing lost it too: the real lines did not back it up. A tough matchup still counts against all of them.
# RUNS: rushing bets against one of the 8 toughest run defenses. The under hit 63.5% of 422 this season (books said 50.6), both halves, quarterbacks and backs. So those overs are pushed down, kept out of the long shots and Price + Hot, and the unders can make Best slips.
RUNS=('player_rush_yds','player_rush_attempts','player_rush_longest');RUNW=.07;COLDW=.07  # RUNW was .11 until the bets were checked on Underdog's own numbers, Nov 26 to Dec 25, 2026: rushing unders 54.3% of 293 (needs 53.0), cold receiving 57.5% of 179 (needs 54.4).
# COLD: receiving yards when he went over in 3 or fewer of his last 10 (5+ games). The under hit 61.1% of 229 this season (books said 51.3), both halves. Same treatment, smaller push.
# .11 of value is 6 points of chance, half of what the season showed
# cu: 1 = cold and over in 1 or more of his last 3, the under may enter slips (63.6% of 154 at the sportsbooks, 62.7% of 134 on Underdog, needed 54.1). 2 = under in all of his last 3: no edge (52.3% of 65, 42.2% of 45), so the under gets nothing and stays out; the over is still pushed down. Dec 26, 2026, mix.py
def cold_(sp,mk,L,l):return sp=='nfl' and mk=='player_reception_yds' and len(L)>=5 and sum(v>l for v in L)<=.3*len(L)
LONGC=.425  # football overs Underdog itself gives less than this chance pay far too little on a slip: 39.4%, needed 48.6 (1,100 at 36 to 42.5%), 23.6 and 37.0 (1,178 under that), both halves of the month (twoprice.py, Dec 27, 2026). Touchdowns were not in that test and keep their own rules
def longc(x):  # x: Underdog's over and under on one number, with its own American price
  a,b=[((x or {}).get(z) or {}).get('price') for z in('Over','Under')];return bool(a and b and ip(a)/(ip(a)+ip(b))<LONGC)
def nosoft(sp,mk,pos):
  return sp=='nfl'
def swing(sp,A,H,g,date,ALT,U,TB,TMN,out,qs,gn,NEW,BU,inj):
  if sp=='nfl':SWX=SWNO|{'player_tackles_assists','player_sacks'}
  else:SWX=SWNO-{'player_assists'}
  main=lambda mk:max(TB[mk],key=lambda z:(TMN[mk][z],len(TB[mk][z])),default=None) if mk in TB else None
  hs,tot=main('spreads'),main('totals');fav=lambda t:0 if hs is None else -hs if t==H else hs;ud={(key(p),m):(pt,x) for (p,m,pt),x in U.items() if '@' not in m};N={(key(p),m,pt):x for (p,m,pt),x in U.items()};C=[]
  E_=[(key(r['p']),r['mk'],{r['l']:{i:r['f'] for i in range(r['n'])}}) for r in rows[sp] if r['g']==g and r.get('pd') and r['om'] and not r.get('q') and not r.get('z') and not r.get('wx')]
  for k,mk,v in [(k,mk,v) for (k,mk),v in ALT.items()]+E_:
    mb,_,ea=mk.partition('@')
    if mb in SWX or k in out or k in qs or (not ea and (k,mk) not in ud):continue
    w=WHO.get(('nba',k)) if sp=='nba' else WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
    if not w or w[2] not in(A,H):continue
    pid,pos,tm=w;op=H if tm==A else A;P=played(sp,pid,mk);S=STAT.get((sp,mk,pid),{});DA=sorted(P);D=known(sp,mk,pid,DA);gp=gaps(sp,pid,tm,DA,date)
    if len(D)<6 or not gp or gp[4] or gp[0]>=(2 if sp=='nba' else 1) or gp[1]>=3:continue  # needs a real, recent run of games
    lab=LAB[sp][mk]
    WX=weather(gn) if sp=='nfl' else []
    if not ea and badwx(lab,99,WX):continue
    V=[S.get(z,0) for z in D];L=V[-10:];use=[P[z][2] if sp=='nba' else P[z][2][0] for z in DA];best=None;mins=st.mean(use[-10:]);gap_=abs(fav(H))
    if sp=='nba' and gap_>=12 and mins>=28:continue  # likely blowout, starters may sit
    for pt,b in v.items():
      if len(b)<(1 if ea else 3) or PP and (k,mk,pt) not in N:continue  # PrizePicks: only numbers it really has up, demons included
      f=st.median(b.values())
      td=mk=='player_anytime_td'
      if not (.35<=f<=.55 if td else .4<=f<=.5):continue  # a stretch, but one that can hit. Real lines, Dec 2026: overs we had under 40% came in lower still
      if cold_(sp,mk,L,pt) or mk=='player_rush_yds@q1' and pt==.5 or sp=='nfl' and (trap(mk,pid,tm,pt) or fewrun(mk,pid)):continue
      h=sum(z>pt for z in L);why=[];x=N.get((k,mk,pt));om=(x.get('Over') or {}).get('payout_multiplier') if x else None
      if sp=='nfl' and not td and longc(x):continue  # early lines too, which the next rule leaves alone
      if sp=='nfl' and not td and not ea and om and f*om/BE<.9:continue  # pays too little for its chance: these did the worst of all (season.py, Dec 26, 2026)
      if td:
        z5=sum(RZ[pid].get(z,0) for z in DA[-5:]);imp=(tot+fav(tm))/2 if tot else 0
        if h>=4:why.append(f'Scored in {h} of his last {len(L)}')
        if z5>=5:why.append(f'{z5} chances inside the 10 in his last 5 games')
        if imp>=26:why.append(f'{tm} is expected to score about {imp:.0f}')
      elif h>=len(L)/2:why.append(f'Went over this in {h} of his last {len(L)}')
      rk=RK.get((sp,mb,pos),{}).get(op);ns=nosoft(sp,mk,pos)
      if sp=='nfl' and mk in RUNS and rk and rk>=25:continue
      if rk and rk<=8 and not ns:why.append(f"{op} allows the {'' if rk==1 else ['','2nd ','3rd ','4th ','5th ','6th ','7th ','8th '][rk-1]}most{' TDs' if td else ''} to his position")
      a,b10=st.mean(use[-3:]),st.mean(use[-10:])
      if b10 and a>=1.1*b10:why.append(f"Playing more lately: {round(a)}{' minutes' if sp=='nba' else '% of snaps'}, up from {round(b10)}")
      if sp=='nfl' and not ea and mk in('player_rush_attempts','player_rush_yds','player_anytime_td') and pos=='RB' and fav(tm)>=4:why.append(f'{tm} is favored by {fav(tm):g}, which usually means more runs')
      bu=BU.get((pid,mb));gone=[i['p'] for i in inj if i['t']==tm and i['s']=='out']
      if bu and gone and bu[0]>=.8 and bu[1]>=.08*bu[0] and sum(bu)>=.9*pt:why.append(f"More work with {' and '.join(gone[:2])} out: usually {bu[0]:.1f}, now about {sum(bu):.1f}{' for the game' if ea else ''}")
      own=len(why)-sum('favored by' in w or 'expected to score' in w for w in why)  # reasons about the player, not only the game
      if 'snow' in WX and pos=='RB' and mk in('player_rush_attempts','player_rush_yds'):why.append('Snow likely, and backs have gone over more often in it')
      if sp=='nfl' and tot and tot>=49.5 and mk in('player_pass_yds','player_pass_completions','player_pass_attempts','player_receptions','player_reception_yds','player_reception_targets'):why.append(f'High-scoring game expected, {tot:g} points')
      if sp=='nba' and hs is not None and gap_<=4.5 and mins>=28:why.append('Close game expected, so he should play his full minutes')
      if sp=='nba' and tot and tot>=236 and mk in('player_points','player_threes','player_points_rebounds_assists','player_points_rebounds','player_points_assists'):why.append(f'High-scoring game expected, {tot:g} points')
      if not own or ea and len(b)<3 and len(why)<2:continue  # always at least one real reason about the player; the more there are, the higher he ranks
      c=dict(p=FULL.get((sp,pid),k),pid=pid,t=tm,o=op,m=lab,mk=mk,l=pt,s='o',f=round(f,3),n=len(b),g=g,d=date,why=why,rk=rk,x=om or round(TPAY/f,2),ud=int(bool(om)),**({'say':'Anytime TD'} if td else {}),**({'ns':1} if ns else {}))
      form=h>=(4 if td else len(L)/2);n_=30 if sp=='nba' else 32
      tier=0 if rk and n_+1-rk<=8 else 1 if not rk or rk>8 or ns else 3 if form else 2  # tough matchup, average, good, good and he has hit it lately
      sc_=(tier,len(why),f*om/BE if om else .9,h/len(L))  # matchup first, then most reasons, then the better price. Tested Dec 25, 2026, see CLAUDE.md
      if best is None or sc_>best[0]:best=(sc_,c)
    if best:C.append(best)
  return C
# Game script. Every sentence is something that held in both halves of a Dec 2026 test: NFL 2021-26 with the real spreads and totals (2,530 team games), NBA 2022-26 (10,746).
# Against each team's own average: favored by 7+ ran 3-11% more; soft run defense (top 10) +7 to +10% rush yards, tough (last 10) -4 to -10%; the 5 or 6 toughest pass defenses -12% pass yards, the 5 softest only +2 to +5%; totals under 40 -5 to -9% pass yards.
# NBA: top 5 / top 10 / last 10 / last 5 against points +5/+3/-2/-4%, threes +7/+4/-3/-5%, assists +8/+5/-2/-5%, rebounds +4/+2/-3/-5%; two fast teams +2 to +3% points. Starters play about 27 minutes in games decided by 20+, 32 in close ones.
# "Underdogs throw more" did not hold: 2021-23 they threw less, so it is left out here.
SCM={'run':{'player_rush_yds','player_rush_attempts'},'pass':{'player_pass_yds','player_pass_completions','player_receptions','player_reception_yds'},'pts':{'player_points'},'th':{'player_threes'},'ast':{'player_assists'},'reb':{'player_rebounds'}}
nth=lambda k:f"{k}{'th' if 10<k%100<14 else {1:'st',2:'nd',3:'rd'}.get(k%10,'th')}"
most=lambda k,w:'the '+('' if k==1 else nth(k)+' ')+w
def script(sp,A,H,NA,TB,TMN,wx):  # the facts, and which kinds of overs they help
  main=lambda mk:max(TB[mk],key=lambda z:(TMN[mk][z],len(TB[mk][z])),default=None) if mk in TB else None
  hs,tot=main('spreads'),main('totals');lean={A:set(),H:set()};rk=lambda m,t:TRK.get((sp,m,t));S=dict(tot=tot,sp=None,F=None,D=None,top='',NA=NA)
  if hs is not None and tot:
    F,D=(H,A) if hs<=0 else (A,H);q=abs(hs);a,b=int((tot+q)/2+.5),int((tot-q)/2+.5);S.update(sp=q,F=F,D=D,a=a,b=b,top=f'About {NA[F]} {a}, {NA[D]} {b}' if a!=b else f'Close to even, about {a} each')
    if sp=='nfl' and q>=7:lean[F].add('run')
  for t,o in((A,H),(H,A)):
    if sp=='nfl':
      r,q=rk('run',o),rk('pass',o)
      if r and r<=10:lean[t].add('run')
      if r and r>22:lean[t].discard('run')
      if q and q<=5 and not wx and not(tot and tot<40):lean[t].add('pass')
    else:lean[t]|={m for m in('pts','th','ast','reb') if (rk(m,o) or 99)<=10}
  S['lean']=lean;return S
def table(sp,A,H):  # season ranks for the page, 1 = best
  n=30 if sp=='nba' else 32;rk=lambda m,t:TRK.get((sp,m,t));up=lambda m:[nth(v) if v else '-' for v in(rk(m,A),rk(m,H))];dn=lambda m:[nth(n+1-v) if v else '-' for v in(rk(m,A),rk(m,H))];F=[FORM.get((sp,t)) for t in(A,H)]
  if not all(F):return []
  T=[['Points a game']+[f'{f[0]:.1f}' for f in F],['Points allowed']+[f'{f[3]:.1f}' for f in F]]
  if sp=='nfl':T+=[['Passing offense']+up('opass'),['Rushing offense']+up('orun'),['Pass defense']+dn('pass'),['Run defense']+dn('run')]
  else:T+=[['Pace (1st = fastest)']+up('pace'),['Defending threes']+dn('th'),['Defending assists']+dn('ast'),['Defending rebounds']+dn('reb')]
  return T+[['Last 5 games']+[f'{f[2]}-{5-f[2]}' for f in F]]
def tale(sp,A,H,S,RW,inj):  # the same facts as a short write-up. Forecasts stay inside what was tested above; the rest is plain season facts.
  NA=S['NA'];rk=lambda m,t:TRK.get((sp,m,t));T=[];F,D,q,tot=S['F'],S['D'],S['sp'],S['tot'];last=lambda n:nm(n).split(' ',1)[-1]
  def star(t,mk,pos=None,k=1):
    v={r['p']:r for r in sorted((r for r in RW if r['t']==t and r['mk']==mk and r['n']>=3 and not r.get('q') and (not pos or r['pos']==pos)),key=lambda r:r['l'])};return sorted(v.values(),key=lambda r:-r['l'])[:k]
  hot=lambda t:(lambda f:f"have won {f[2]} of their last 5" if f else '')(FORM.get((sp,t)))
  if F:
    x=f"The sportsbooks have the {NA[F]} winning about {S['a']} to {S['b']}." if S['a']!=S['b'] else f"The sportsbooks see this one as a coin flip, about {S['a']} apiece."
    if hot(F) and hot(D):x+=f" The {NA[F]} {hot(F)}, and the {NA[D]} {hot(D)}."
    if sp=='nfl':
      x+=' With a spread this small, about 6 in 10 games finish within 8 points, so it could come down to the 4th quarter.' if q<=3.5 else f' The {NA[F]} are {q:g}-point favorites, and teams in that spot win about 7 in 10.' if q<7 else f' The {NA[F]} are {q:g}-point favorites. Teams in that spot win about 8 in 10, and they usually run a little more than normal.'
      if tot<40:x+=f' Points could be hard to find. The total is only {tot:g}, and passing games usually come up short of normal when it is that low.'
      elif tot>=49.5:x+=f' The total is {tot:g}, so they expect plenty of points.'
    else:
      x+=f' With a {q:g}-point spread, it could get out of hand. Starters play about 27 minutes in games decided by 20 or more, against 32 in close ones, so the big names may sit late.' if q>=12 else ' It should stay close, so the starters should play their full minutes.' if q<=4.5 else f' It is a {q:g}-point spread, so there is some room for it to swing either way.'
    p=[rk('pace',t) for t in(A,H)] if sp=='nba' else []
    if p and all(p) and max(p)<=10:x+=' Both teams play fast, which means a few extra shots for everybody.'
    if p and all(p) and min(p)>20:x+=' Both teams play slow, so there are fewer shots to go around.'
    T.append(['How it could go',x]);said=set();once=lambda k,w:'' if k in said or said.add(k) else w
  if not F:said=set();once=lambda k,w:'' if k in said or said.add(k) else w
  for t,o in((A,H),(H,A)):
    f=FORM.get((sp,t));x=f"The {NA[t]} score {f[0]:g} a game, {nth(f[1])} in the league." if f else ''
    if sp=='nfl':
      r,p=rk('run',o),rk('pass',o);b=star(t,'player_rush_yds','RB');w=star(t,'player_reception_yds');qb=star(t,'player_pass_yds')
      bl=f"{nm(b[0]['p'])}, whose line is {b[0]['l']:g} rush yards" if b else '';B=last(b[0]['p']) if b else 'the backs'
      if r:
        if r<=10:x+=f" There should be room to run. The {NA[o]} give up {most(r,'most')} rush yards"+once('r+',', and teams usually run for 7 to 10% more than normal against defenses like that')+'.'+(f" That sets up well for {bl}." if b else '')
        elif r>22:x+=f" Running will be work. The {NA[o]} give up {most(33-r,'fewest')} rush yards"+once('r-',', and teams usually fall 4 to 10% short on the ground against defenses like that')+'.'+(f" Keep that in mind with {bl}." if b else '')
        else:x+=f" The {NA[o]} are middle of the pack against the run, so nothing there helps or hurts {B} much."
      if p:
        c=f"{nm(qb[0]['p'])} ({qb[0]['l']:g} pass yards)" if qb else '';c+=(' and ' if qb else '')+f"{nm(w[0]['p'])} ({w[0]['l']:g} receiving)" if w else ''
        if p<=5:x+=f" Through the air, the {NA[o]} give up {most(p,'most')} yards, which helps a little"+(f" for {c}." if c else '.')
        elif p>27:x+=f" Through the air it is tougher. The {NA[o]} give up {most(33-p,'fewest')} pass yards"+once('p-',', and offenses usually land about 12% short of normal against a pass defense that good')+'.'+(f" That is the matchup for {c}." if c else '')
        else:x+=f" Their pass defense is closer to average"+(f", so {c} should get a fair look." if c else '.')
    else:
      W_=dict(pts='points',th='threes',ast='assists',reb='rebounds');K=[(rk(m,o),m) for m in W_ if rk(m,o)];lo=sorted(z for z in K if z[0]<=10);hi=sorted((z for z in K if z[0]>20),reverse=True);J=lambda v:v[0] if len(v)<2 else ', '.join(v[:-1])+' and '+v[-1]
      if lo:x+=f" The {NA[o]} are a good matchup for them. They give up "+J([f"{most(z,'most')} {W_[m]}" for z,m in lo])+'.'
      if hi:x+=(' But they' if lo else f' The {NA[o]}')+f" are tough on {J([W_[m] for z,m in hi])}, "+(f"with {most(31-hi[0][0],'fewest')} allowed" if len(hi)==1 else f"among the {'10' if hi[-1][0]<26 else '5'} stingiest teams in each")+'.'
      if K and not lo and not hi:x+=f" The {NA[o]} are about average on defense across the board, so there is no big edge or problem in the matchup."
      c=star(t,'player_points',k=2)
      if c:x+=' The scoring runs through '+J([f"{nm(r['p'])} ({r['l']:g} points)" for r in c])+'.'
    g=[i['p'] for i in inj if i['t']==t and i['s']=='out'][:4];u=[i['p'] for i in inj if i['t']==t and i['s']=='q'][:4];J=lambda v:v[0] if len(v)<2 else ', '.join(v[:-1])+' and '+v[-1]
    if g:x+=f" They are without {J(g)}, so other players pick up that work."
    if u:x+=f" {J(u)} {'is' if len(u)==1 else 'are'} questionable, so check before you play anyone here."
    if x.strip():T.append([f'{NA[t]} on offense',x.strip()])
  if F and q>0:
    run=lambda t,h:(lambda v:next((i for i,w in enumerate(v[::-1]) if w!=v[-1]),len(v))*(1 if v and v[-1] else -1))(VEN.get((sp,t,h),[]));fh=int(F==H);a,b=run(F,fh),run(D,1-fh);pl=lambda h:'home' if h else 'road';w=[]
    if a<=-2:w.append(f"the {NA[F]} have lost {-a} straight {pl(fh)} games")
    if b>=2:w.append(f"the {NA[D]} have won {b} straight {pl(1-fh)} games")
    x=' and '.join(w);x=x[:1].upper()+x[1:]+'.' if x else ''
    if sp=='nfl':x=(x+' ' if x else '')+f"Teams in the {NA[D]}' spot win about {4 if q<=3.5 else 3 if q<7 else 2} in 10."
    if x:T.append(['Upset watch',x])
  return T
# --- price today's lines
DFS={'prizepicks','underdog','sleeper','dabble','parlayplay','pick6','betr'};rows={'nfl':[],'nba':[]};games={'nfl':[],'nba':[]};miss=collections.Counter();IDX={(r['date'],r['sport'],r['pid'],r['market']):r for r in LOG}
ONE={'player_receptions','player_reception_yds','player_reception_longest'};out={key(x) for x in notes.get('out',[])};qs={key(x) for x in notes.get('q',[])};skip={key(x) for x in notes.get('skip',[])};asof=None
def standard(d):  # {(name, bet, number)} of its demons and goblins, taken out of the board
  Z=set()
  for b in d['bookmakers']:
    if b['key']!=OWN:continue
    for m in b['markets']:
      mk=m['key']+('@'+m['period'] if m.get('period') else '');K=[]
      for o in m['outcomes']:
        if o.get('dfs_odds_type')=='standard':K.append(dict(o,payout_multiplier=1))
        elif o['name']=='Over' and o.get('point') is not None and not m.get('suspended_at'):Z.add((nm(o['description']),mk,o['point']))
      m['outcomes']=K
  return Z
seen=set()
for d in sorted(OD,key=lambda d:d['commence_time']):
  if d['id'] in seen:continue
  seen.add(d['id']);sp=sp_of(d);T=pd.Timestamp(d['commence_time']);T=T if T.tzinfo else T.tz_localize('UTC');date=T.tz_convert(ET).strftime('%Y-%m-%d')
  A,H=[TM[sp].get(d[x].split()[-1]) for x in('away_team','home_team')];g=f'{A}@{H}';gn=notes.get('games',{}).get(g) or notes.get('games',{}).get(d['away_team']+'|'+d['home_team'],{});started=T<=NOW
  games[sp].append(dict(k=g,n=f"{d['away_team'].split()[-1]} at {d['home_team'].split()[-1]}",t=T.tz_convert('UTC').strftime('%Y-%m-%dT%H:%M:%SZ'),x=gn.get('x',''),w=gn.get('wind',0),wx=weather(gn) if sp=='nfl' else []))
  if started:continue
  bt=sorted(pd.Timestamp(b['last_update']) for b in d['bookmakers'] if b['key'] not in DFS and b.get('last_update'));ut=[pd.Timestamp(b['last_update']) for b in d['bookmakers'] if b['key']==OWN and b.get('last_update')]
  if bt and ut:games[sp][-1]['pa']=min(max(ut),bt[(len(bt)-1)//2]).tz_convert('UTC').strftime('%Y-%m-%dT%H:%M:%SZ')  # when these prices were last seen: Underdog or the middle sportsbook, whichever is older. A new board can hold old prices (Audit 21 review)
  POST=standard(d) if PP else set()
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
  TW=collections.defaultdict(lambda:collections.defaultdict(list));B=collections.defaultdict(lambda:collections.defaultdict(dict));U={};DN={};OW=[];ALT=collections.defaultdict(lambda:collections.defaultdict(dict));TB=collections.defaultdict(lambda:collections.defaultdict(dict));TMN=collections.defaultdict(collections.Counter);FT_=collections.defaultdict(dict)
  for b in d['bookmakers']:
    if b['key']==OWN:asof=max(asof or '',b['last_update'])
    for m in b['markets']:
      mk=m['key']+('@'+m['period'] if m.get('period') else '')
      if m.get('suspended_at') or mk not in LAB[sp]:continue
      if mk in TEAM:
        if b['key'] in DFS or m.get('team'):continue
        x={o['name'] if m['key']=='totals' else o.get('side'):o for o in m['outcomes']};h,a=[x.get(z) for z in(('Over','Under') if m['key']=='totals' else ('home','away'))]
        if len(m['outcomes'])!=2 or not h or not a or (m['key']!='h2h' and h.get('point') is None):continue
        u,v=ip(h['price']),ip(a['price']);pt=0 if m['key']=='h2h' else h['point']
        if 1<=u+v<1.2:
          TB[mk][pt][b['key']]=u/(u+v)
          if m.get('line_type')=='main':TMN[mk][pt]+=1
        continue
      if mk=='player_1st_td':
        for o in m['outcomes']:
          if o['name'] in('No','Under'):continue
          pl=o.get('description') or o['name']
          if b['key']==OWN:U[(nm(pl),mk,.5)]={'Over':o}
          elif b['key'] not in DFS:FT_[b['key']][key(pl)]=ip(o['price']);DN[key(pl)]=pl
        continue
      if mk=='player_anytime_td' and b['key'] not in DFS:
        for o in m['outcomes']:
          if o['name'] not in('Over','Under','No'):
            nk=key(o['description'] or o['name']);OW.append((nk,mk,.5,b['key'],ip(o['price'])*TDCUT));DN[nk]=o['description'];ALT[(nk,mk)][.5].setdefault(b['key'],ip(o['price'])*TDCUT)
      if '@' not in mk and b['key'] not in DFS:
        A_=collections.defaultdict(dict)
        for o in m['outcomes']:
          n1=re.match(r'(\d+)\+',o['name'])
          if o['name'] in('Over','Under') and o.get('point') is not None:A_[(key(o['description']),o['point'])][o['name']]=ip(o['price'])
          elif n1:ALT[(key(o['description']),mk)][int(n1[1])-.5].setdefault(b['key'],ip(o['price'])*ONEWAY(b['key']))
        for (k_,pt_),x_ in A_.items():
          if len(x_)==2 and 1<=sum(x_.values())<1.2:ALT[(k_,mk)][pt_][b['key']]=x_['Over']/sum(x_.values())
      G=collections.defaultdict(dict)
      for o in m['outcomes']:
        n1=re.match(r'(\d+)\+',o['name']) if '@' in mk and b['key'] not in DFS else None
        if mk=='player_sacks' and b['key'] not in DFS and o['name'].startswith('1+'):OW+=[(key(o['description']),mk,z,b['key'],min(.95,ip(o['price'])*w_)) for z,w_ in SKW.items()]
        if n1:OW.append((key(o['description']),mk,int(n1[1])-.5,b['key'],ip(o['price'])*ONEWAY(b['key'])));DN[key(o['description'])]=o['description']
        if o['name'] in('Over','Under') and o.get('point') is not None:G[(o['description'],o['point'])][o['name']]=o
      for (pl,pt),x in G.items():
        if b['key']==OWN:U[(nm(pl),mk,pt)]=x
        elif b['key'] not in DFS and len(x)==2:
          u,v=ip(x['Over']['price']),ip(x['Under']['price'])
          if 1<=u+v<1.2:B[(key(pl),mk)][pt][b['key']]=u/(u+v);DN[key(pl)]=pl;TW[(key(pl),mk)][b['key']].append((abs(u/(u+v)-.5),pt))
  for bb,v in FT_.items():
    if len(v)>=15:
      for k,q in fair1(v).items():B[(k,'player_1st_td')][.5][bb]=q
  for k,mk,pt,bb,q in OW:B[(k,mk)][pt].setdefault(bb,q)
  on={(key(pl),mk) for pl,mk,pt in U} if not PP else set(B)  # quarter and half lines Underdog has not posted: show the number most books use, no payout
  for (k,mk),v in B.items():
    if '@' in mk and (k,mk) not in on:
      pt=min(v,key=lambda z:(-len(v[z]),abs(st.median(v[z].values())-.5)))
      if len(v[pt])>1:U[(nm(DN[k]),mk,pt)]={}
  # team bets
  for mk,v in ({} if PP else TB).items():  # no game lines from PrizePicks in the feed
    kind,_,q=mk.partition('@');pt=max(v,key=lambda z:(TMN[mk][z],len(v[z])));fh=st.median(v[pt].values());n=len(v[pt]);wh=' the '+PNM[q] if q else ''
    for me,op,F,hm in([(H,A,fh,1)] if kind=='totals' else [(H,A,fh,1),(A,H,1-fh,0)]):
      if not me:continue
      l=pt if kind=='totals' else 0 if kind=='h2h' else -pt if hm else pt;TD=sorted(d_ for s_,t_,d_ in PER if (s_,t_)==(sp,me));V=[tres(kind,GS[(sp,me,z,q)]) for z in TD]
      if kind=='totals':say=dict(o=f'Over {pt} total points',u=f'Under {pt} total points')
      else:say=dict(o='To win'+wh if kind=='h2h' else f'{-l:+g} spread' if l else 'Pick, even spread')
      full=d['home_team' if hm else 'away_team'].split()[-1]
      rows[sp].append(dict(**({'tx':-.0165} if sp=='nfl' else {}),g=g,p=games[sp][-1]['n'] if kind=='totals' else full,t=me,o=op,pos='',m=TEAM[mk],l=l,f=round(F,3),n=n,om=round(GPAY/F,3),um=round(GPAY/(1-F),3) if kind=='totals' else None,lg=[int(z) for z in V[-10:]],sn=[],rk=None,av=round(st.mean(V),1) if V else None,se=[sum(z>l for z in V),len(V)],ha=[0,0],vs=[],hm=hm,pid=me,mk=mk,d=date,tm=1,say=say,v=[int(z) for z in V],gi=glist(sp,[(z,*OPP[(sp,me,z)]) for z in TD])))
  SCR=script(sp,A,H,{A:d['away_team'].split()[-1],H:d['home_team'].split()[-1]},TB,TMN,games[sp][-1]['wx'])
  if sp=='nfl' and SCR['F'] and SCR['sp']:games[sp][-1]['fv']=[SCR['F'],SCR['sp'],SCR['tot']]  # the favorite, by how much, and the total, for Game story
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
      if not w and sp=='nfl':  # Drew for Andrew: the feed names his team, so take the one man there with that last name
        t_=TM[sp].get(((x.get('Over') or x.get('Under') or {}).get('player_team') or '?').split()[-1]);c=[v for z,v in WHO.items() if z[0]==sp and v[2]==t_ and t_ in(A,H) and z[1].endswith(ln) and len(ln)>4];w=c[0] if len({v[0] for v in c})==1 else None
    if not w:miss[pl]+=1;continue
    pid,pos,tm=w;op=H if tm==A else A;bk=dict(B[(k,m)].get(pt,{}))
    if sp=='nfl' and pt==.5 and m in ONE:
      e=collections.defaultdict(list)
      for mm in ONE:
        for bb,v in B[(k,mm)].get(.5,{}).items():e[bb].append(v)
      bk={bb:st.mean(v) for bb,v in e.items()}
    cy=0
    if sp=='nfl' and pt==.5 and m.startswith('player_reception_yds@'):
      z=m.partition('@')[2]
      for bb,v in B[(k,'player_receptions@'+z)].get(.5,{}).items():
        if bb not in bk:bk[bb]=v*CY[z][pos!='RB'];cy=1
    own=None;mv=0
    if '@' not in m and m not in TEAM and m not in('player_sacks','player_1st_td','player_anytime_td'):
      C_=moved(sp,m,pt,B[(k,m)],bk)
      if len(bk)+len(C_)>=3:bk.update(C_);mv=len(C_)
    if not bk and m not in('player_1st_td','player_anytime_td'):  # no sportsbook on this number: work the chance out of Underdog's own prices, so he can still be looked up
      o_,u_=[(x.get(z) or {}).get('payout_multiplier') for z in('Over','Under')];own=u_/(o_+u_) if o_ and u_ else (.5 if o_<1.5 else .4)/o_ if o_ else None
      if PP and own:own=.5  # no price of its own to read, so this is only a guess
    if not bk and not own:continue
    P=played(sp,pid,m);S=STAT.get((sp,m,pid),{});DA=sorted(P);D=known(sp,m,pid,DA);V=[S.get(z,0) for z in D];i=1 if m in DEFM else 0;L=[num(v) for v in V[-10:]]
    hv=[S.get(z,0) for z in D if P[z][1]==(tm==H)];vs=[num(S.get(z,0)) for z in D if P[z][0]==op]
    fr=own or st.median(bk.values());om,um=[(x.get(z) or {}).get('payout_multiplier') for z in('Over','Under')];lab=LAB[sp][m]
    r=dict(g=g,p=pl,t=tm,o=op,pos=pos,m=lab,l=pt,f=round(fr,3),n=len(bk),om=om,um=um,lg=L,sn=[P[z][2] if sp=='nba' else P[z][2][i] for z in DA[-3:]],rk=RK.get((sp,m,pos),{}).get(op),av=round(st.mean(V),1) if V else None,se=[sum(v>pt for v in V),len(V)],ha=[sum(v>pt for v in hv),len(hv)],vs=vs[-4:],hm=int(tm==H),pid=pid,mk=m,d=date)
    if nosoft(sp,m,pos):r['ns']=1
    if sp=='nfl' and m in RUNS and r['rk'] and r['rk']>=25:r['ru']=1
    if cold_(sp,m,r['lg'],pt):r['cu']=1 if any(v>pt for v in r['lg'][-3:]) else 2
    if sp=='nfl':
      if trap(m,pid,tm,pt):r['tp']=1
      elif fewrun(m,pid):r['tp']=2
      if 'yds' in m and '@' not in m and pt<20:r['sy']=1
      if tax(m):r['tx']=tax(m)
      sh_=share(m,pos,pid,tm)
      if sh_ and sh_[0]+sh_[1]>0:r['sh']=sh_
    if m=='player_sacks':
      r['sk']=list(SKA.get(op,()))
    us_=usage(sp,m,pid,DA) if '@' not in m else None
    if us_:r['us']=us_
    if own and (PP or not um):r['rg']=1
    if mv:r['mb']=mv  # not mv, that is the opening line
    if '@' in m:r['pd']=m.partition('@')[2]
    if cy:r['cy']=1
    wb=badwx(lab,pt,games[sp][-1]['wx'])
    if wb:r['wx']=wb
    if m=='player_anytime_td':r.update(td=1,say=dict(o='Anytime TD',u='No TD'))
    if m=='player_1st_td':r.update(td=1,say=dict(o='First TD',u='No first TD'))
    bu=BU.get((pid,m))
    if bu and bu[0]>=.8 and bu[1]>=.08*bu[0]:
      r['bu']=[round(bu[0],1),round(sum(bu),1)];nc=NEW[(tm,'all' if sp=='nba' else 'rush' if 'rush' in m else 'rec')]-{pl}
      if nc:r['nc']=sorted(nc)[:2]
    if k in qs:r['q']=1
    r['v']=[num(v) for v in V];r['gi']=glist(sp,[(z,P[z][0],P[z][1]) for z in D]);r['gp']=gaps(sp,pid,tm,DA,date)
    if sp=='nba' and '@' in m:
      n_=len([z for z in PLAY.get((sp,pid),{}) if z<date])
      if len(V)<n_:r['qc']=[len(V),n_]  # his quarter numbers are not in for every game he played. The others are unknown, never 0
    if H2:r['vh']=h2h(sp,pid,m,op,tm,D,V)
    if k in skip:r['z']=1
    if SCR and any(m in SCM[c] and (c!='run' or pos=='RB') for c in SCR['lean'].get(tm,[])):r['gs']=1
    if sp=='nfl' and m=='player_receptions@q1' and pt==.5 and len(L)>=6 and st.median(L)>=1 and (om or 0)*1.87>=1.695:r['uc']=1  # he usually has a 1st quarter catch, and it pays 1.7x or more. On Underdog's own numbers: 63.6% of 118, needs 48.0; under 1.7x 57.6% of 85, needs 64.8 (mixes.py, Dec 26, 2026)
    if sp=='nfl' and not r.get('td') and not r.get('uc') and longc(x):r['lc']=1  # long and poorly paid, see LONGC. Left out like high()
    if sp=='nfl' and m in LOWS and om and not wb and k not in qs and k not in skip and not r.get('ru') and not r.get('cu'):  # Underdog looks low, see low()
      z_=low([min(v)[1] for v in TW[(k,m)].values() if min(v)[0]<=.1],pt,'@' in m,games[sp][-1]['t'])
      if z_ and (not PP or '@' not in m and r['f']>=.55):r['lo']=z_  # on PrizePicks a low number alone only broke even (55.6, needed 55, 144), but plain picks the books give 55%+ hit 60.7 of 191 (pplow.py)
    # Football since Dec 28, 2026 (smearly.py to smearly3.py): 1st quarter only. 1st half lines lost before Nov 26 (back .87, 356) and on Underdog's own prices (.94, 1,211). Also out: 1st quarter catches that are not `uc`, quarterbacks' 1st quarter runs, over .5 rushing yards. sm is 2 for this list, 1 was the old one
    if '@' in m and not own and om and SMALL(m,pt) and (sp!='nfl' or m.endswith('@q1') and (r.get('uc') or 'receptions' not in m) and not (m=='player_rush_yds@q1' and (pt==.5 or pos=='QB'))) and len(V)>=4 and not r.get('wx') and k not in qs and k not in skip and fr>=.45 and fr*om/BE>=.9:r['sm']=2
    rows[sp].append(r)
  T_=tale(sp,A,H,SCR,[r for r in rows[sp] if r['g']==g and not r.get('tm') and not r.get('pd')],inj)
  if T_:games[sp][-1]['sc']=dict(top=SCR['top'],say=T_,tb=table(sp,A,H),nm=[SCR['NA'][A],SCR['NA'][H]],ex=[SCR['a'],SCR['b']] if SCR['F']==A else [SCR['b'],SCR['a']] if SCR['F'] else [])
  for src in(ALT,B):
    for (k,m),v in src.items():
      for pt,b in v.items():PRICES[(sp,k,m)].setdefault(pt,{}).update(b)
  SW[sp]+=swing(sp,A,H,g,date,ALT,{**{k:{} for k in POST},**U},TB,TMN,out,qs|skip,gn,NEW,BU,inj)
for r in rows.get('nfl',[]):
  if goodp(r):r['gdp']=goodp(r);r.update({'gdm':1} if goodm(r) else {})
# held: a good price 62 to 110 minutes before kickoff that is still good at the same number closer to it. Last month those hit 59.5 (163), the ones that faded 50.6 (89) (base4.py, Dec 28, 2026). Order and a note only
GH=rd('log/goodheld.json',{});GT={g['k']:pd.Timestamp(g['t']).timestamp() for g in games.get('nfl',[])};GH={k:t for k,t in GH.items() if t>NOW.timestamp()-86400}
for r in rows.get('nfl',[]):
  if r.get('gdp') and r['g'] in GT:
    k=f"{r['pid']}|{r['mk']}|{r['l']}|{r['gdp']}|{r['g']}";m_=(GT[r['g']]-NOW.timestamp())/60
    if 62<=m_<=110:GH[k]=NOW.timestamp()
    elif 0<m_<62 and k in GH:r['gds']=1
json.dump(GH,open(W+'/log/goodheld.json','w'),separators=(',',':'))
best={}
for sp in rows:
  for r in rows[sp]:
    c=(r['d'],sp,r['pid'],r['mk'])
    if r.get('tm') and r['mk']!='totals':  # one side per game goes in the record: the favorite when first seen
      z=(r['d'],sp,r['o'],r['mk'])
      if z in IDX or (c not in IDX and (r['f']<.5 or (r['f']==.5 and not r['hm']))):continue
    if c not in best or abs(r['f']-.5)<abs(best[c]['f']-.5):best[c]=r
for c,r in best.items():
  o=IDX.get(c);h=round(sum(v>r['l'] for v in r['lg'])/len(r['lg']),2) if r['lg'] else ''
  if o is None:o=IDX[c]=dict(date=c[0],sport=c[1],game=r['g'],team=r['t'],opp=r['o'],player=r['p'],pid=c[2],market=c[3],line0=r['l'],res='');LOG.append(o)
  if o['res']!='':continue
  o.update(pos=r['pos'],line=r['l'],fair=r['f'],books=r['n'],om=r['om'] or '',um=r['um'] or '',hit10=h,rank=r['rk'] or '',bump=round(r['bu'][1]/r['bu'][0]-1,2) if r.get('bu') else '',sm=r.get('sm',''),gs=r.get('gs',''),lo=1 if r.get('lo') else '',tp=r.get('tp',''),cu=r.get('cu',''),gdp=r.get('gdp',''))
  if float(o['line0'])!=r['l']:r['mv']=float(o['line0'])
# --- pick slips (same rules as the page)
f=lambda r,s:r['f'] if s=='o' else 1-r['f'];mu=lambda r,s:(r['om'] if s=='o' else r['um']) or 0
# Matchup nudge, Dec 25, 2026: +1 softest defense for this bet and position, -1 toughest. Worth 2 points of chance at most (.037 of value), a third of what 51 games of closing lines showed. Same number in score() in index.html.
def ease(r,sp):
  n=30 if sp=='nba' else 32;e=0 if not r['rk'] or r.get('tm') else (n+1-2*r['rk'])/(n-1);return min(0,e) if r.get('ns') else e
def scv(r,sp,s,ov):return sc(r,sp,s)+(r.get('tx',0)*mu(r,'o')/BE if ov and s=='o' else 0)  # Overs only ranks by this. Same as pscore() in index.html
def sc(r,sp,s='o'):  # recent form counts in the NBA only: over the full 2026 season it made football picks a bit worse (58.9 against 60.1 without)
  h=sum(v>r['l'] for v in r['lg'])/len(r['lg']) if r['lg'] else .5;k=1 if s=='o' else -1;return f(r,s)*mu(r,s)/BE*(GCUT if r.get('tm') else 1)+(.04*k*(h-.5) if sp=='nba' else 0)+.037*k*ease(r,sp)-(RUNW*k if r.get('ru') else COLDW*k if r.get('cu')==1 or r.get('cu') and s=='o' else 0)
HICAP=1.951/1.87  # full-game football player overs paying more than 1.95x stay out of the slips the app builds, unless a slip would come up short (season.py, ours.py, deep.py, Dec 26, 2026). Same as high() in index.html
def noc(r):return r['mk']=='player_receptions@q1' and not r.get('uc')  # 1st quarter catch overs outside the `uc` rule: 39.9%, needed 44.4 (213 at .93+, check1q.py, Dec 27, 2026). Left out the same way. Same as noc() in index.html
def high(r,sp,s='o'):return sp=='nfl' and s=='o' and not r.get('tm') and (noc(r) or bool(r.get('lc')) or '@' not in r['mk'] and mu(r,'o')>HICAP)
def nosy(P,ov,z):return P if ov and z==5 else [r for r in P if not(r.get('sy') and r['s']=='o')]  # full game yards overs with a line under 20 stay out of Best and Shuffle unless a slip would come up short (combos2.py, Dec 28, 2026). Not the 5 leg Overs only box, it did worse there. Same as pool() in index.html
def lows1(P,sp,s=lambda r:'o'):  # the pool without them, and the pool with them at the end
  a=[r for r in P if not high(r,sp,s(r))];return a,a+[r for r in P if high(r,sp,s(r))]
def windy(r,G):return bool(r.get('wx'))
def tied(a,b):  # a passer with his own team's catcher: Underdog cut this by 30% in the owner's Dec 25, 2026 test
  P,C=re.compile(r'pass (y|a|t|\+)|completion',re.I),re.compile('recepti|receiving|targets|anytime|first td',re.I);return a['t']==b['t'] and a['g']==b['g'] and bool(P.search(a['m']) and C.search(b['m']) or P.search(b['m']) and C.search(a['m']))
szs=lambda sp,ng:(3,4,5)  # 2 legs came off Dec 29, 2026, old ones stay graded in Record. Same as szs() in index.html
for sp in rows:
  G={g['k']:g for g in games[sp]};day=min((r['d'] for r in rows[sp]),default=None)
  pool=sorted((dict(r,s=s) for r in rows[sp] if r['d']==day and r['n']>=3 and not r.get('q') and not r.get('z') and not r.get('td') for s in('o','u') if mu(r,s) and (not windy(r,G) and not r.get('tp') if s=='o' else r.get('ru') or r.get('cu')==1)),key=lambda r:-sc(r,sp,r['s']));ng=len({r['g'] for r in rows[sp] if r['d']==day}) or 1
  for z in szs(sp,ng):
   L=[]
   for pool_ in lows1(nosy(pool,0,z),sp,lambda r:r['s'])+lows1(pool,sp,lambda r:r['s']):
    if len(L)==z:break
    for cap in range(-(-z//ng),2 if z==2 else z+1):  # one pick per game when there are enough games: Underdog cuts slips with two from one game. A 2 is always from two games
      L=[]
      for r in pool_:
        if len(L)<z and all(q['p']!=r['p'] for q in L) and not (r.get('tm') and any(q.get('tm') and q['g']==r['g'] for q in L)) and not any(tied(q,r) for q in L) and not (len(L)==z-1 and len({q['t'] for q in L+[r]})<2) and sum(q['g']==r['g'] for q in L)<cap and sum(q['m']==r['m'] for q in L)<2:L.append(r)
      if len(L)==z:break
    if len(L)<z:continue
    pr=1;pay=BASE[z]
    for r in L:pr*=f(r,r['s']);pay*=mu(r,r['s'])
    n=dict(date=day,sport=sp,size=z,prob=round(pr,4),pay=round(pay,2),t0=min(G[r['g']]['t'] for r in L),legs=[dict(p=r['p'],pid=r['pid'],t=r['t'],m=r['m'],mk=r['mk'],l=r['l'],s=r['s'],x=mu(r,r['s']),f=round(f(r,r['s']),3),**({'say':r['say']['o']} if r.get('tm') else {})) for r in L],res='',ret=0)
    o=next((i for i,s in enumerate(SL) if (s['date'],s['sport'],s['size'])==(day,sp,z)),None)
    if o is None:SL.append(n)
    elif not SL[o]['res'] and pd.Timestamp(SL[o]['t0'])>NOW:SL[o]=n
# --- Shuffle button: up to 6 more slips after the best one, mixing the top 24 players. Someone already used drops .03 of value each time, and no two slips share more than all but two of their players. Same as shuf() in index.html.
# Every one is graded, tapped or not. Sizes 302 to 305 in slips.json, k = which one, ov = 1 for the Overs only box (there k 0 is its best slip).
SHN,SHP,SHF,SHC=6,.03,.88,24
def shuf(P,z,ng,sp,ov=0,val=None,most=SHN):  # val: another score, for the quiet test
  def fill(P,ok):
    for cap in range(-(-z//ng),2 if z==2 else z+1):
      L=[]
      for r in P:
        if len(L)<z and all(q['p']!=r['p'] for q in L) and not (r.get('tm') and any(q.get('tm') and q['g']==r['g'] for q in L)) and not any(tied(q,r) for q in L) and not (len(L)==z-1 and len({q['t'] for q in L+[r]})<2) and sum(q['g']==r['g'] for q in L)<cap and sum(q['m']==r['m'] for q in L)<2 and ok(L,r):L.append(r)
      if len(L)==z:return L
  P,more=lows1(P,sp,lambda r:r['s']);A=[fill(P,lambda L,r:True)]
  if not A[0]:P=more;A=[fill(P,lambda L,r:True)]
  if not A[0]:return []
  V=[(val(r) if val else scv(r,sp,r['s'],ov),r) for r in P];top=list(dict.fromkeys(r['p'] for v,r in V if v>=SHF))[:SHC];V=[(v,r) for v,r in V if v>=SHF and r['p'] in top]
  while len(A)<=most:
    use=collections.Counter(q['p'] for L in A for q in L);old=[{q['p'] for q in L} for L in A]
    L=fill([r for v,r in sorted(V,key=lambda x:-round(x[0]-SHP*use[x[1]['p']],8))],lambda L,r:all(r['p'] not in o or sum(q['p'] in o for q in L)<z-2 for o in old))
    if not L:break
    A.append(L)
  return A
for sp in rows:
  G={g['k']:g for g in games[sp]};day=min((r['d'] for r in rows[sp]),default=None);ng=len({r['g'] for r in rows[sp] if r['d']==day}) or 1
  P=sorted((dict(r,s=s) for r in rows[sp] if r['d']==day and r['n']>=3 and not r.get('q') and not r.get('z') and not r.get('td') for s in('o','u') if mu(r,s) and (not windy(r,G) and not r.get('tp') if s=='o' else r.get('ru') or r.get('cu')==1)),key=lambda r:-sc(r,sp,r['s']))
  for ov in(0,1):
    Q=[r for r in P if not r.get('ru') and not r.get('cu')] if ov else P
    if ov and len(Q)==len(P) and not any(r.get('tx') for r in Q):continue  # nothing to leave out, so it would be the same slips
    if ov:Q=sorted(Q,key=lambda r:-scv(r,sp,r['s'],1))
    for z in szs(sp,ng):
      for k,L in enumerate(shuf(nosy(Q,ov,z),z,ng,sp,ov) or shuf(Q,z,ng,sp,ov)):
        if not k and not ov:continue  # that one is the Best slip
        pr=1;pay=BASE[z]
        for r in L:pr*=f(r,r['s']);pay*=mu(r,r['s'])
        n=dict(date=day,sport=sp,size=300+z,k=k,ov=ov,prob=round(pr,4),pay=round(pay,2),t0=min(G[r['g']]['t'] for r in L),legs=[dict(p=r['p'],pid=r['pid'],t=r['t'],m=r['m'],mk=r['mk'],l=r['l'],s=r['s'],x=mu(r,r['s']),f=round(f(r,r['s']),3),**({'say':r['say']['o']} if r.get('tm') else {})) for r in L],res='',ret=0)
        o=next((i for i,s in enumerate(SL) if (s['date'],s['sport'],s['size'],s.get('k'),s.get('ov'))==(day,sp,300+z,k,ov)),None)
        if o is None:SL.append(n)
        elif not SL[o]['res'] and pd.Timestamp(SL[o]['t0'])>NOW:SL[o]=n
# --- NBA Overs + unders (his yes, Dec 29, 2026): the slip the page shows with that switch on, any under allowed, main one and its shuffles. Sizes 603 to 605, k 0 is the main one. Its own table in Record, never in the others. Same pool as pool() in index.html with S.ov and S.oo off
for sp in ('nba',) if 'nba' in rows else ():
  G={g['k']:g for g in games[sp]};day=min((r['d'] for r in rows[sp]),default=None);ng=len({r['g'] for r in rows[sp] if r['d']==day}) or 1
  P=sorted((dict(r,s=s) for r in rows[sp] if r['d']==day and r['n']>=3 and not r.get('q') and not r.get('z') and not r.get('td') for s in('o','u') if mu(r,s) and not(s=='o' and (windy(r,G) or r.get('tp')))),key=lambda r:-sc(r,sp,r['s']))
  for z in szs(sp,ng):
    for k,L in enumerate(shuf(P,z,ng,sp)):
      pr=1;pay=BASE[z]
      for r in L:pr*=f(r,r['s']);pay*=mu(r,r['s'])
      n=dict(date=day,sport=sp,size=600+z,k=k,prob=round(pr,4),pay=round(pay,2),t0=min(G[r['g']]['t'] for r in L),legs=[dict(p=r['p'],pid=r['pid'],t=r['t'],m=r['m'],mk=r['mk'],l=r['l'],s=r['s'],x=mu(r,r['s']),f=round(f(r,r['s']),3),**({'say':r['say'][r['s']]} if r.get('tm') else {})) for r in L],res='',ret=0)
      o=next((i for i,s in enumerate(SL) if (s['date'],s['sport'],s['size'],s.get('k'))==(day,sp,600+z,k)),None)
      if o is None:SL.append(n)
      elif not SL[o]['res'] and pd.Timestamp(SL[o]['t0'])>NOW:SL[o]=n
# --- Quiet test, Dec 28, 2026: slips for football that nobody sees, saved in log/quiet.json and graded like the others. Full-game player picks only, like the past games. They also let in any under worth .97+ and lean to the safer legs (1 x the chance over 50%).
# On past games (winmore.py) 5 legs all hit went from 5.5% to 8.5% and 4 legs from 12.1% to 13.1%. The two slips here (k 0 and 1) go against the Best slip and the first Shuffle of the same size. python quietlog.py shows the score.
QUN,QLEAN=.97,1
try:
  for sp in ('nfl',) if 'nfl' in rows and not PP else ():
    G={g['k']:g for g in games[sp]};day=min((r['d'] for r in rows[sp]),default=None);ng=len({r['g'] for r in rows[sp] if r['d']==day}) or 1
    val=lambda r:sc(r,sp,r['s'])+QLEAN*(f(r,r['s'])-.5)
    P=sorted((dict(r,s=s) for r in rows[sp] if r['d']==day and r['n']>=3 and not r.get('q') and not r.get('z') and not r.get('td') and not r.get('tm') and '@' not in r['mk'] for s in('o','u') if mu(r,s) and (not windy(r,G) and not r.get('tp') if s=='o' else r.get('ru') or r.get('cu')==1 or f(r,s)*mu(r,s)/BE>=QUN)),key=lambda r:-val(r))
    for z in(3,4,5):
      for k,L in enumerate(shuf(nosy(P,0,z),z,ng,sp,0,val,1) or shuf(P,z,ng,sp,0,val,1)):
        pr=1;pay=BASE[z]
        for r in L:pr*=f(r,r['s']);pay*=mu(r,r['s'])
        n=dict(date=day,sport=sp,size=z,k=k,prob=round(pr,4),pay=round(pay,2),t0=min(G[r['g']]['t'] for r in L),legs=[dict(p=r['p'],pid=r['pid'],t=r['t'],m=r['m'],mk=r['mk'],l=r['l'],s=r['s'],x=mu(r,r['s']),f=round(f(r,r['s']),3)) for r in L],res='',ret=0)
        o=next((i for i,s in enumerate(QL) if (s['date'],s['sport'],s['size'],s['k'])==(day,sp,z,k)),None)
        if o is None:QL.append(n)
        elif not QL[o]['res'] and pd.Timestamp(QL[o]['t0'])>NOW:QL[o]=n
except Exception as e:print('WARNING: quiet test skipped:',type(e).__name__)  # never stops the board
def tdleg(c):return c['mk']=='player_anytime_td' and c['ud'] and 1.995<=c['x']*1.87<=2.605 and any(w.startswith('Scored in') for w in c['why'])
def pickswing(C,z):
  C=sorted(C,key=lambda x:x[0],reverse=True);ng=len({c['g'] for _,c in C}) or 1;cap=max(1,-(-z//ng));L=[]
  eb=next((c for k_,c in C if '@' in c['mk'] and len(c['why'])>1 and k_[3]>=.6 and k_[0]),None) if z>3 else None  # 4 and 5 legs save one spot for the best early line: it cannot earn game script reasons, so a full-game line would always push it out
  # Football saves spots for touchdowns paying 2x to 2.6x by someone who scored in 4+ of his last 10, one on the 3 leg slip and two on the others, so it pays like a long shot (tds.py, Dec 26, 2026)
  T=[c for k_,c in C if tdleg(c)];nt=1 if z==3 else 2
  for most in(1,cap):  # different games first
    for c in T:
      if len(L)<nt and all(q['p']!=c['p'] for q in L) and sum(q['g']==c['g'] for q in L)<most:L.append(c)
  if eb and (z>4 or not L) and all(q['p']!=eb['p'] for q in L) and sum(q['g']==eb['g'] for q in L)<cap:L.append(eb)
  for _,c in C:
    if len(L)==z:break
    if any(q['p']==c['p'] or tied(q,c) for q in L) or sum(q['m']==c['m'] for q in L)>=(1 if z==3 and ng>1 else 2) or sum(q['g']==c['g'] for q in L)>=cap or '@' in c['mk'] and sum('@' in q['mk'] for q in L)>1 or len(L)==z-1 and len({q['t'] for q in L+[c]})<2:continue
    L.append(c)
  if len(L)<z:return None
  L.sort(key=lambda c:next(i for i,(_,x) in enumerate(C) if x is c))
  pr=1;pay=BASE[z]
  for c in L:pr*=c['f'];pay*=c['x']
  return dict(prob=round(pr,5),pay=round(pay,1),legs=L)
def swlist(C):  # best leg per player, strongest research first, for swapping on the page
  O=[]
  for _,c in sorted(C,key=lambda x:x[0],reverse=True):
    if all(q['p']!=c['p'] or ('@' in q['mk'])!=('@' in c['mk']) for q in O):O.append(c)
  O+=[c for c in {c['p']:c for _,c in sorted(C,key=lambda x:x[0]) if tdleg(c)}.values() if not any(c is q for q in O)]  # touchdowns that can fill the saved spots, also when he has a better leg
  n=collections.Counter();return [c for c in O if tdleg(c) or not n.update([(c['g'],'@' in c['mk'])]) and n[(c['g'],'@' in c['mk'])]<=(6 if '@' in c['mk'] else 12)]
SWING={};SWSZ={3:9,4:94,5:95}  # how the 3, 4 and 5 leg long shots are marked in slips.json
for sp in rows:
  G={g['k']:g for g in games[sp]};day=min((r['d'] for r in rows[sp]),default=None);SWING[sp]={}
  for k in ['']+sorted({c['g'] for _,c in SW[sp]}):
    C=[x for x in SW[sp] if (x[1]['g']==k if k else x[1]['d']==day)];v={z:b for z in(3,4,5) for b in [pickswing(C,z)] if b}
    if v:SWING[sp][k]=v
  for z,b in SWING[sp].get('',{}).items():
    n=dict(date=day,sport=sp,size=SWSZ[z],prob=b['prob'],pay=round(1/b['prob'],1),up=b['pay'] if not PP or all(c['ud'] for c in b['legs']) else 0,t0=min(G[c['g']]['t'] for c in b['legs']),legs=[{k:c[k] for k in('p','pid','t','m','mk','l','s','x','f','say') if k in c} for c in b['legs']],res='',ret=0)
    o=next((i for i,s in enumerate(SL) if (s['date'],s['sport'],s['size'])==(day,sp,SWSZ[z])),None)
    if o is None:SL.append(n)
    elif not SL[o]['res'] and pd.Timestamp(SL[o]['t0'])>NOW:SL[o]=n
# --- Price + Hot: near a fair price AND over in 6+ of his last 10. The owner's idea after his son's Dec 25, 2026 ticket. A test: Record decides if it beats Best slips.
HOT={};HOTP=lambda r:sum(v>r['l'] for v in r['lg'])/len(r['lg']) if len(r['lg'])>=8 else 0
def hotslip(P,z):
  ng=len({r['g'] for r in P}) or 1
  for cap in range(-(-z//ng),z+1):
    L=[]
    for r in P:
      if len(L)<z and all(q['p']!=r['p'] for q in L) and not any(tied(q,r) for q in L) and not (len(L)==z-1 and len({q['t'] for q in L+[r]})<2) and sum(q['g']==r['g'] for q in L)<cap and sum(q['m']==r['m'] for q in L)<2:L.append(r)
    if len(L)==z:return L
for sp in rows:
  G={g['k']:g for g in games[sp]};day=min((r['d'] for r in rows[sp]),default=None);HOT[sp]={}
  HQ=lambda a,b,hi=False:sorted((r for r in rows[sp] if high(r,sp)==hi and r['n']>=3 and r['om'] and not r.get('q') and not r.get('z') and not r.get('td') and not r.get('tm') and not windy(r,G) and not r.get('ru') and not r.get('tp') and HOTP(r)>=a and f(r,'o')*r['om']/BE>=b),key=lambda r:-(f(r,'o')*r['om']/BE+.15*HOTP(r)))
  Q=HQ(.6,.93)
  Q2=[r for a,b,hi in((.5,.9,False),(.4,.88,False),(.4,.88,True)) for r in HQ(a,b,hi)]  # only fills one-game slips that come up short. The all-games ones are graded, so they keep the strict rule
  for k in ['']+sorted({r['g'] for r in Q}):
    P=[r for r in Q if (r['g']==k if k else r['d']==day)];v={z:L for z in(3,4,5) for L in [hotslip(P,z)] if L}
    if k:v.update({z:L for z in(3,4,5) if z not in v for L in [hotslip(P+[r for r in Q2 if r['g']==k and not any(r is q for q in P)],z)] if L})
    if v:HOT[sp][k]={z:[[r['p'],r['m'],r['l'],r['d']] for r in L] for z,L in v.items()}
    for z,L in (v.items() if not k else ()):
      pr=1;pay=BASE[z]
      for r in L:pr*=r['f'];pay*=r['om']
      n=dict(date=day,sport=sp,size=100+z,prob=round(pr,4),pay=round(pay,2),t0=min(G[r['g']]['t'] for r in L),legs=[dict(p=r['p'],pid=r['pid'],t=r['t'],m=r['m'],mk=r['mk'],l=r['l'],s='o',x=r['om'],f=r['f']) for r in L],res='',ret=0)
      o=next((i for i,s in enumerate(SL) if (s['date'],s['sport'],s['size'])==(day,sp,100+z)),None)
      if o is None:SL.append(n)
      elif not SL[o]['res'] and pd.Timestamp(SL[o]['t0'])>NOW:SL[o]=n
# --- Game + Players: one spread or total plus the best priced players, from two teams or more (Underdog's rule for mixed slips). Sizes 203, 204 and 205 in slips.json.
MIX={}
for sp in rows:
  G={g['k']:g for g in games[sp]};day=min((r['d'] for r in rows[sp]),default=None);MIX[sp]={}
  Q=sorted((r for r in rows[sp] if r['n']>=3 and r['om'] and not r.get('q') and not r.get('z') and not r.get('td') and not r.get('tm') and not windy(r,G) and not r.get('tp')),key=lambda r:-sc(r,sp));T=[r for r in rows[sp] if r.get('tm') and r['mk'] in('spreads','totals') and r['n']>=3]
  for k in ['']+sorted({r['g'] for r in T}):
    P=[r for r in Q if (r['g']==k if k else r['d']==day)];B=[r for r in T if (r['g']==k if k else r['d']==day)];v={}
    for z in (3,4,5) if B else ():
      L=next((L for q in lows1(P,sp) for L in [hotslip(q,z-1)] if L),None)
      if L:v[z]=[min(B,key=lambda b:(sum(r['g']==b['g'] for r in L),-b['n'],abs(b['f']-.5)))]+L  # a game the players are not in, when there is one
    if v:MIX[sp][k]={z:[[r['p'],r['m'],r['l'],r['d']] for r in L] for z,L in v.items()}
    for z,L in (v.items() if not k else ()):
      pr=1;pay=BASE[z]
      for r in L:pr*=r['f'];pay*=r['om']
      n=dict(date=day,sport=sp,size=200+z,prob=round(pr,4),pay=round(pay,2),t0=min(G[r['g']]['t'] for r in L),legs=[dict(p=r['p'],pid=r['pid'],t=r['t'],m=r['m'],mk=r['mk'],l=r['l'],s='o',x=r['om'],f=r['f'],**({'say':r['say']['o']} if r.get('tm') else {})) for r in L],res='',ret=0)
      o=next((i for i,s in enumerate(SL) if (s['date'],s['sport'],s['size'])==(day,sp,200+z)),None)
      if o is None:SL.append(n)
      elif not SL[o]['res'] and pd.Timestamp(SL[o]['t0'])>NOW:SL[o]=n
# --- Game story, football on Underdog only: a favorite of 3 to 7 gets ahead and runs, the other team has to throw. His lead back's carries, his kicker's points and the other quarterback's attempts, all overs.
# The owner's yes, Dec 28, 2026. 21 seasons on stand-in lines: 3 legs hit 17 to 22%. Sizes 403 (one a game, g = which), 404 and 405 (two games) in slips.json. STP, STC and the order are read by the page too: change STP and STC there as well.
STORY={sp:[] for sp in rows};STP={3:.17,4:.1,5:.06};STC=.67  # how often each size has hit, a bit under the best seasons. STC: what is left after Underdog's one-game cut. The slip the owner placed paid 4.12x, an earlier quote on the same legs 6.41x
if not PP and 'nfl' in rows:
  for g in games['nfl']:
    if not g.get('fv') or not 3<=g['fv'][1]<=7 or pd.Timestamp(g['t'])<=NOW:continue
    F_=g['fv'][0];O_=next(t for t in g['k'].split('@') if t!=F_)
    top_=lambda t,mk,pos:max((r for r in rows['nfl'] if r['g']==g['k'] and r['t']==t and r['mk']==mk and r['om'] and (not pos or r['pos']==pos)),key=lambda r:(r['l'],r['p']),default=None)
    L=[top_(F_,'player_rush_attempts','RB'),top_(F_,'player_kicking_points',None),top_(O_,'player_pass_attempts','QB')]
    if all(L):STORY['nfl'].append(dict(k=g['k'],d=L[0]['d'],fv=g['fv'],R=L))
  STORY['nfl'].sort(key=lambda x:(x['d'],x['fv'][2]>47,x['R'][2]['l']>=34,abs(x['fv'][2]-44.5),x['k']))  # best kind of game first: 4 and 5 legs start from it
  G={g['k']:g for g in games['nfl']};TWO=[x for x in STORY['nfl'] if x['d']==STORY['nfl'][0]['d']][:2]
  for z,g_,d_,L in [(3,x['k'],x['d'],x['R']) for x in STORY['nfl']]+([(z,'',TWO[0]['d'],(TWO[0]['R'] if z==5 else TWO[0]['R'][::2])+TWO[1]['R'][::2]) for z in(4,5)] if len(TWO)==2 else []):
    pay=BASE[z]*STC
    for r in L:pay*=r['om']
    n=dict(date=d_,sport='nfl',size=400+z,g=g_,prob=STP[z],pay=round(pay,2),cut=STC,t0=min(G[r['g']]['t'] for r in L),legs=[dict(p=r['p'],pid=r['pid'],t=r['t'],m=r['m'],mk=r['mk'],l=r['l'],s='o',x=r['om'],f=r['f']) for r in L],res='',ret=0)
    o=next((i for i,s in enumerate(SL) if (s['date'],s['sport'],s['size'],s.get('g'))==(d_,'nfl',400+z,g_)),None)
    if o is None:SL.append(n)
    elif not SL[o]['res'] and pd.Timestamp(SL[o]['t0'])>NOW:SL[o]=n
  for x in STORY['nfl']:x['L']=[[r['p'],r['m'],r['l'],r['d']] for r in x.pop('R')]
# --- did we beat the line: the sportsbooks' chance when a pick first showed up, next to the last check before its game, at the same number
# Wins take months to mean much. Prices moving our way show sooner whether the picks are good. 'all' is every line with 3+ books, to compare with.
CLV=rd('log/clv.json',[]);NW=NOW.timestamp();ROW={};START={};MAIN={}
for sp in rows:
  T_={g['k']:pd.Timestamp(g['t']).timestamp() for g in games[sp]}
  for r in rows[sp]:ROW[(sp,r['pid'],r['mk'],r['l'])]=r['f'];START[(sp,r['pid'])]=T_[r['g']];MAIN[(sp,r['pid'],r['mk'])]=r['l']
def nowat(sp,pid,n,mk,l,b):  # the chance at this number right now, read the same way every time
  f_=ROW.get((sp,pid,mk,l));B_=PRICES.get((sp,n,mk),{}).get(l,{});return f_ if f_ is not None else round(st.median(B_.values()),3) if len(B_)>=min(3,b) else None
for e in CLV:
  if e['t']<=NW:continue
  e['t']=START.get((e['s'],e['pid']),e['t'])
  c=(e['s'],e['pid'],e['mk'],e['l']);f_=nowat(e['s'],e['pid'],e['n'],e['mk'],e['l'],e['b'])
  if f_ is not None:e.update(f1=f_,mv=0,c=e['c']+1)
  elif e['mk'] not in TEAM and c[:3] in MAIN:d_=MAIN[c[:3]]-e['l'];e.update(f1=None,mv=(d_>0)-(d_<0),c=e['c']+1)  # number gone everywhere: go by which way the main line went
SEEN_={(e['d'],e['s'],e['k'],e['pid'],e['mk'],e['l']) for e in CLV}
def track(sp,d,kind,p,pid,mk,l,f0,x,b,sd='o'):
  c=(d,sp,kind,pid,mk,l);t=START.get((sp,pid))
  if c in SEEN_ or not t or t<=NW:return
  f_=nowat(sp,pid,key(p),mk,l,b);f0=f0 if f_ is None else f_;SEEN_.add(c);CLV.append(dict(d=d,s=sp,k=kind,n=key(p),pid=pid,mk=mk,l=l,f0=f0,f1=f0,x=x,b=b,t=t,c=1,mv=0,**({'sd':'u'} if sd=='u' else {})))  # f0 and f1 are always the over's chance; sd u = the pick is the under
for s in SL:
  if not s['res'] and pd.Timestamp(s['t0'])>NOW:
    for l in [l for l in s['legs'] if l['s']=='o'] if s['size']<200 else ():track(s['sport'],s['date'],'hot' if s['size']>100 else 'long' if s['size']>=9 else 'best',l['p'],l['pid'],l['mk'],l['l'],l['f'],l['x'],3)
for sp in rows:
  for r in rows[sp]:
    if r.get('gdp'):track(sp,r['d'],'good' if goodm(r) else 'goodb',r['p'],r['pid'],r['mk'],r['l'],r['f'],r['um'] if r['gdp']=='u' else r['om'],r['n'],r['gdp'])  # good prices before kickoff, unders too (Dec 28, 2026)
    if r.get('sm'):track(sp,r['d'],'early',r['p'],r['pid'],r['mk'],r['l'],r['f'],r['om'],r['n'])
    if r['n']>=3 and r['om'] and not r.get('tm') and not r.get('q') and r['mk']!='player_1st_td':track(sp,r['d'],'all',r['p'],r['pid'],r['mk'],r['l'],r['f'],r['om'],r['n'])
def beat(sp):  # [kind, picks, moved our way, moved against, average change in points]. Needs at least two checks before the game.
  O=[]
  for k in('best','hot','long','early','good','goodb','all'):
    E=[e for e in CLV if e['s']==sp and e['k']==k and e['t']<=NW and e['c']>1]
    if not E:continue
    sg=[-1 if e.get('sd')=='u' else 1 for e in E];ch=[(e['f1']-e['f0'])*g if e['f1'] is not None else None for e,g in zip(E,sg)];up=sum(e['mv']*g>0 if c is None else c>=.0095 for e,c,g in zip(E,ch,sg));dn=sum(e['mv']*g<0 if c is None else c<=-.0095 for e,c,g in zip(E,ch,sg));C=[c for c in ch if c is not None]
    O.append([k,len(E),round(100*up/len(E)),round(100*dn/len(E)),round(100*sum(C)/len(C),1) if C else 0])
  return O
# --- legs that fit: pairs on one team that hit together more than their separate chances say
# Tested Dec 2026 on NFL 2021-26 and NBA 2022-27 box scores with stand-in lines, two halves checked apart. Each strength is the lower half's result.
FIT={'nfl':[('player_pass_yds',{'QB'},'player_reception_yds',{'WR','TE'},1,.22),('player_pass_yds',{'QB'},'player_reception_yds',{'WR','TE'},3,.18),('player_pass_completions',{'QB'},'player_receptions',{'WR','TE'},1,.21),('player_rush_attempts',{'RB'},'player_kicking_points',{'K'},1,.09),('player_pass_yds',{'QB'},'player_receptions',{'RB'},9,.08),('player_pass_yds',{'QB'},'player_kicking_points',{'K'},1,.07),('player_pass_yds',{'QB'},'player_rush_yds',{'RB'},1,-.08)],
'nba':[('player_assists',None,'player_points',None,2,.067),('player_assists',None,'player_threes',None,3,.051)]}  # below 0 = hit together less. market, positions, partner market, positions, partner's rank on the team by line, strength
def fit(sp,R):  # yields (row, partner, strength)
  by=collections.defaultdict(dict)
  for r in R:by[(r['g'],r['t'],r['mk'])].setdefault(r['pid'],r)
  for (g,t,mk),A in list(by.items()):
    for a,pa,b,pb,top,k in FIT[sp]:
      if mk!=a:continue
      X=sorted((r for r in A.values() if pa is None or r['pos'] in pa),key=lambda r:-r['l'])[:1];Y=sorted((r for r in by.get((g,t,b),{}).values() if pb is None or r['pos'] in pb),key=lambda r:-r['l'])[:top]
      if (b,top)==('player_reception_yds',3):Y=Y[1:]
      for x in X:
        for y in Y:
          if x['pid']!=y['pid']:yield x,y,k
both=lambda a,b,k:a*b+k*(a*(1-a)*b*(1-b))**.5
FITS={}
for sp in rows:
  G={g['k']:g for g in games[sp]};day=min((r['d'] for r in rows[sp]),default=None);main={}
  for r in rows[sp]:
    if r['d']==day and not r.get('tm') and not r.get('pd') and r['n']>=3 and r['om'] and not r.get('q') and not r.get('z') and not windy(r,G):
      c=(r['pid'],r['mk'])
      if c not in main or sc(r)>sc(main[c]):main[c]=r
  FITS[sp]=[[[r['p'],r['m'],r['l'],r['d']] for r in(x,y)]+[k] for x,y,k in fit(sp,main.values())]
# --- Prop of the day (his yes, Dec 29, 2026): one pick per sport on days it plays. His words: more of a lock type pick, regardless of price but price does help, one to sprinkle in, like Granderson over 2.5 tackles + assists at 1.55x.
# So: an over the books give 60%+, worth .90+ (about what a normal over is worth there; .93 left too many days empty), 1.25x to 1.95x, 3+ books, full game, likeliest first. Not a regular in an NBA game with a 12+ spread. Tested first (nbalock.py, nflstar.py): NBA hit 60.3, needed 63.5 at sportsbooks, 67.9 and 65.4 on Underdog (28). Football at 65%+ 67.4 and 70.0. With the price ignored it does worse (.88 football), so the price floor stays.
# It may change until 2 PM Central, or 75 minutes before the first game when that is sooner. Then it is locked, price and all, and only changes if he is ruled out before his game. Every one is graded. Underdog only, saved in log/star.json.
STR=[] if PP else rd('log/star.json',[]);STAR={}
def starpick(sp):
  far={r['g'] for r in rows[sp] if r['mk']=='spreads' and abs(r['l'])>=12} if sp=='nba' else set()
  blow=lambda r:r['g'] in far and bool(r.get('sn')) and st.mean(r['sn'])>=26  # minutes in his last 3
  Z=[r for r in rows[sp] if r['d']==TODAY and r['n']>=3 and r['om'] and r['f']>=.6 and 1.25<=r['om']*1.87<=1.951 and r['f']*r['om']/BE>=.90 and not any(r.get(k) for k in('q','z','td','tm','pd','sk','wx','tp','ru','cu')) and not blow(r)]
  z=max(Z,key=lambda r:(r['f'],r['om'],r['p'],r['mk']),default=None);return z and (z,'o')
def stars(sp):
  for e in STR:
    if e['sport']==sp and not e['res']:
      e['res']=leg(e,e)
      if e['res'] not in('','void'):e['a']=float(actual(sp,e['pid'],e['mk'],e['t'],e['date']))
  T_={g['k']:pd.Timestamp(g['t']) for g in games[sp]};up=[T_[r['g']] for r in rows[sp] if r['d']==TODAY];ns=notes.get(sp,notes);gone={key(x) for x in ns.get('out',[])}
  lk=min([pd.Timestamp(TODAY+' 14:00',tz='America/Chicago').tz_convert('UTC')]+([min(up)-pd.Timedelta(minutes=75)] if up else []))
  e=next((x for x in STR if x['sport']==sp and x['date']==TODAY),None);was=''
  if e:
    if e['g'] in T_ and not e['res']:e['t0']=T_[e['g']].strftime('%Y-%m-%dT%H:%M:%SZ')
    if e['res'] or pd.Timestamp(e['t0'])<=NOW:e['lock']=1
    elif NOW>=min(lk,pd.Timestamp(e.get('lk') or lk)) and key(e['p']) not in gone:e['lock']=1  # past the cutoff the pick he saw stays, also on the first board after it (Dec 30, 2026, outside audit 20). Before this that board could pick somebody else
    elif not e.get('lock') or key(e['p']) in gone:was=e['p'] if key(e['p']) in gone and e.get('lock') else e.get('was','');STR.remove(e);e=None
  if not e:
    z=starpick(sp)
    if z:
      r,s=z;e=dict(date=TODAY,sport=sp,g=r['g'],t=r['t'],o=r['o'],hm=r['hm'],p=r['p'],pid=r['pid'],num=NUM.get((sp,r['pid']),''),m=r['m'],mk=r['mk'],l=r['l'],s=s,x=mu(r,s),f=round(f(r,s),3),n=r['n'],lg=r['lg'],t0=T_[r['g']].strftime('%Y-%m-%dT%H:%M:%SZ'),lock=0,was=was,res='');STR.append(e)
  if e and not e.get('lock'):e['lk']=lk.strftime('%Y-%m-%dT%H:%M:%SZ')
  if e and NOW>=lk:e['lock']=1
  D=[x for x in STR if x['sport']==sp and x['res'] in('won','lost')];W_=[x for x in D if x['res']=='won'];show=lambda x:{k:v for k,v in x.items() if k not in('pid','mk','sport')}
  old=[x for x in STR if x['sport']==sp and x['date']<TODAY]
  return dict(d=TODAY,on=bool(up),lk=lk.strftime('%Y-%m-%dT%H:%M:%SZ'),cur=show(e) if e else None,last=show(old[-1]) if old else None,w=len(W_),k=len(D)-len(W_),said=round(100*sum(x['f'] for x in D)/len(D),1) if D else 0,need=round(100*sum(1/(1.87*x['x']) for x in D)/len(D),1) if D else 0,back=round(sum(1.87*x['x'] for x in W_)/len(D),2) if D else 0,past=[show(x) for x in old[-10:]][::-1])
if not PP:
  for sp in rows:
    try:STAR[sp]=stars(sp)
    except Exception as e:print('WARNING: no Prop of the day for',sp,type(e).__name__)  # never stops the board
# Everything graded before the checked results (no gv) stays exactly as it was saved. Here it is only looked at again, so Record can say what we can and can't stand behind. Nothing is written back
def again(s):  # same, different, or unsure when a result can't be confirmed
  R=[leg(l,s) for l in s['legs']];was=s['res']
  if 'lost' in R:now='lost'
  elif not all(R):return 'unsure'
  else:now='won' if sum(x=='won' for x in R)>1 else 'refund'
  return 'same' if now==was and (now=='lost' or R==[l.get('r') for l in s['legs']]) else 'different'
def older(sp):
  if sp=='nba' and (OLDER.get(sp) or {}).get('ev'):return OLDER[sp]  # looked at once already, with the box scores of that time. A new source does not reopen it
  if (OLDER.get(sp) or {}).get('ev')==EV and sp not in TM:return OLDER[sp]
  S=[s for s in SL if s['sport']==sp and s['res'] and not s.get('gv')];C=collections.Counter();K=collections.Counter();M={}
  if sp not in TM:return dict(OLDER.get(sp) or dict(n=len(S),won=sum(s['res']=='won' for s in S),sg=sum(s['res']=='won' and shared(s) for s in S)),stale=1) if S else None
  for s in S:M[sid(s)]=x=again(s);C[x]+=1
  for r in LOG:
    if r['sport']!=sp or r['res']=='' or r.get('gv'):continue
    v=actual(sp,r['pid'],r['market'],r['team'],r['date']);a=r['res'];K['unsure' if v=='' else 'same' if v==a or 'void' not in(v,a) and float(v)==float(a) else 'played' if a=='void' else 'sat' if v=='void' else 'fixed']+=1
  if not S and not K:return None
  OLDER[sp]=dict(ev=EV,n=len(S),won=sum(s['res']=='won' for s in S),sg=sum(s['res']=='won' and shared(s) for s in S),same=C['same'],diff=C['different'],unsure=C['unsure'],lines=[sum(K.values()),K['same'],K['played'],K['sat'],K['fixed'],K['unsure']],m={k:v for k,v in M.items() if v!='same'});return OLDER[sp]
def sid(s):return '|'.join(str(s.get(k,'')) for k in('date','sport','size','k','ov','g'))
def oldmark(s):  # same, different or unsure, for one slip on the list
  if not s['res'] or s.get('gv'):return {}
  o=OLDER.get(s['sport']) or {};return {'old':(o.get('m') or {}).get(sid(s),'same') if o.get('ev') else 'unsure'}
# --- the chance each open slip shows on the page, saved with the slip (Dec 30, 2026, outside audit 20). prob stays the plain product, as always.
# shown: the number on the screen. how: linked (tested pairs counted, odds() on the page), multiplied (the long shots), tested (Game story), hidden (a game bet with a player from that game: no chance is shown). at and ev: the board and the engine that made it
def onpage(s):
  D=[(l['p'],l['m'],l['l']) for l in s['legs']];z=s['size'];tm={gof(s,l) for l in s['legs'] if l['mk'] in TEAM}
  if any(l['mk'] not in TEAM and gof(s,l) in tm for l in s['legs']):return None,'hidden'
  if 400<z<500:return s['prob'],'tested'
  if 9<=z<100:return s['prob'],'multiplied'
  p=1;u=set()
  for l in s['legs']:p*=l['f']
  for a,b,k in sorted(FITS.get(s['sport'],[]),key=lambda q:-q[2]):
    if a[3]!=s['date'] or tuple(a[:3]) not in D or tuple(b[:3]) not in D:continue
    i,j=D.index(tuple(a[:3])),D.index(tuple(b[:3]))
    if i in u or j in u:continue
    x,y=s['legs'][i],s['legs'][j];c=k if x['s']==y['s'] else -k;q=both(x['f'],y['f'],c);p*=min(x['f'],y['f'],max(0,x['f']+y['f']-1,q))/(x['f']*y['f']);u|={i,j}
  return round(p,4),'linked'
for s_ in SL+QL:
  if not s_['res'] and s_['date']>=TODAY and s_['sport'] in games and pd.Timestamp(s_['t0'])>NOW:
    Gd={t:g['k'] for g in games[s_['sport']] for t in g['k'].split('@')}
    for l in s_['legs']:l['g']=Gd.get(l['t'],l['t'])
    s_['shown'],s_['how']=onpage(s_);s_['basis']=basis(s_);s_['at']=NOW.strftime('%Y-%m-%dT%H:%M:%SZ');s_['ev']=EV
# --- record
def rec(R):
  R=list(R);return [len(R),round(100*sum(a for a,b in R)/len(R)),round(100*sum(b for a,b in R)/len(R))] if R else [0,0,0]
def record(sp):
  Z=[(r,float(r['res'])>float(r['line']),float(r['fair'])) for r in LOG if r['sport']==sp and r['res'] not in('','void') and float(r['res'])!=float(r['line']) and float(r['books'] or 1)>0]  # with no sportsbook there was no real price to beat
  # touchdowns hit far less than half, so they stay out of the angles
  X=[z for z in Z if '@' not in z[0]['market'] and z[0]['market'] not in TEAM and z[0]['market'] not in('player_anytime_td','player_1st_td')];TDS,TD1=[[(w,q) for r,w,q in Z if r['market']==m_] for m_ in('player_anytime_td','player_1st_td')];bm=collections.defaultdict(list);xm=collections.defaultdict(list)
  for r,w,q in X:bm[LAB[sp][r['market']]].append((w,q))
  for r,w,q in Z:
    if r['market'] in TEAM or '@' in r['market']:xm[(r['market'] in TEAM,LAB[sp][r['market']])].append((w,q))
  ex=lambda t:sorted([[k]+rec(v) for (a,k),v in xm.items() if a==t],key=lambda z:-z[1])
  FR=[]
  for dt in {r['date'] for r,w,q in X}:
    Q=[dict(g=r['game'],t=r['team'],mk=r['market'],pid=r['pid'],pos=r.get('pos') or '',l=float(r['line']),w=w,f=q) for r,w,q in X if r['date']==dt and float(r['books'] or 0)>=3]
    FR+=[(x['w'] and y['w'],both(x['f'],y['f'],k),x['f']*y['f']) for x,y,k in fit(sp,Q) if k>0]
  fr=[len(FR)]+[round(100*sum(z[i] for z in FR)/len(FR)) for i in(0,1,2)] if FR else [0,0,0,0]
  hh=lambda lo,hi:rec((w,q) for r,w,q in X if r['hit10']!='' and lo<=float(r['hit10'])<=hi);rk=lambda c:rec((w,q) for r,w,q in X if r['rank']!='' and c(int(float(r['rank']))))
  pv=lambda c:rec((w,q) for r,w,q in X if r['om']!='' and r['hit10']!='' and float(r['books'] or 0)>=3 and c(q*float(r['om'])/BE,float(r['hit10'])))
  mv=lambda s:rec((w,q) for r,w,q in X if (float(r['line'])-float(r['line0']))*s>0);top=30 if sp=='nba' else 32
  S=[s for s in SL if s['sport']==sp and s['size']<300];D=[s for s in S if s['res']]
  ST=[s for s in SL if s['sport']==sp and 400<s['size']<500]  # Game story, only in its own table
  OU=[s for s in SL if s['sport']==sp and s['size']>600];OM=[s for s in OU if not s['k']]  # NBA Overs + unders, only in its own tables. OM: the main ones
  SH=[s for s in SL if s['sport']==sp and 300<s['size']<400];SD=[s for s in SH if s['res']]  # shuffles stay out of every other table
  OL=older(sp)  # before the lists below, they show it slip by slip
  shl=lambda c:rec({(s['date'],l['pid'],l['mk'],l['l'],l['s']):(l['r']=='won',l['f']) for s in SH for l in s['legs'] if l.get('r') in('won','lost') and c(s,l)}.values())
  shr=dict(sizes=[srow(q,z) for z in(2,3,4,5) for q in [[s for s in SD if s['size']==300+z]] if q],
   legs=[[n]+shl(c) for n,c in(('First two shuffles',lambda s,l:s['k'] in(1,2) and not s['ov']),('Third and fourth',lambda s,l:s['k'] in(3,4) and not s['ov']),('Fifth and sixth',lambda s,l:s['k']>4 and not s['ov']),('Overs only box',lambda s,l:s['ov']),('Overs',lambda s,l:l['s']=='o'),('Unders',lambda s,l:l['s']=='u'))],
   slips=[dict(d=s['date'],z=s['size'],k=s['k'],ov=s['ov'],pay=s['pay'],res=s['res'],**({'sg':1} if shared(s) else {}),**oldmark(s),legs=[[l['p'],l['s'],l['l'],l['m'],l.get('r',''),l.get('say','')] for l in s['legs']]) for s in sorted(SH,key=lambda s:(s['size'],s['ov'],s['k'])) if s['date'] in sorted({q['date'] for q in SH})[-4:]])
  SW9=[s for s in D if 9<=s['size']<100];H9=[s for s in D if 100<s['size']<200];M9=[s for s in D if s['size']>200];hl=list({(s['date'],l['pid'],l['mk'],l['l']):(l['r']=='won',l['f']) for s in H9 for l in s['legs'] if l.get('r') in('won','lost')}.values());sl=list({(s['date'],l['pid'],l['mk'],l['l']):(l['r']=='won',l['f']) for s in SW9 for l in s['legs'] if l.get('r') in('won','lost')}.values())  # a leg counts once even when it is in all three
  UQ=list({(s['date'],l['pid'],l['mk'],l['l'],l['s']):(l['r']=='won',l['f']) for s in S for l in s['legs'] if l.get('r') in('won','lost')}.values());MY=[s for s in D if not 9<=s['size']<100]  # every app slip leg once; money leaves out the long shots, their payout is only a fair-price guess
  sme=rec((w,q) for r,w,q in Z if str(r.get('sm',''))[:1]=='1');sme2=rec((w,q) for r,w,q in Z if str(r.get('sm',''))[:1]=='2')
  return dict(n=len(X),older={k:v for k,v in OL.items() if k not in('m','ev')} if OL else None,shuf=shr,top=[len(UQ),sum(a for a,_ in UQ),round(sum(b for _,b in UQ),1),len(MY),sum(s['res']=='won' for s in MY),2*len(MY),round(sum(high_(s,s['ret']) for s in MY),2),round(sum(low_(s,s['ret']) for s in MY),2),sum(s['res']=='won' and shared(s) for s in MY),sum(not s.get('how') for s in MY),sum(bool(s.get('nv')) for s in SL if s['sport']==sp)],sme=sme,sme2=sme2,fx=[flexes([s for s in D if s['size']<9]),flexes([s for s in D if s['size']>=9])],**({'fodd':sum(bool(odd4(s)) for s in D)} if any(odd4(s) for s in D) else {}),clv=beat(sp),hot=dict(legs=rec(hl),sizes=[srow(q,z) for z in(3,4,5) for q in [[s for s in H9 if s['size']==100+z]] if q]),mix=[srow(q,z) for z in(3,4,5) for q in [[s for s in M9 if s['size']==200+z]] if q],swing=dict(legs=rec(sl),sizes=[[z,len(q),sum(s['res']=='won' for s in q),round(sum(odds_(s) for s in q),2)] for z,c in SWSZ.items() for q in [[s for s in SW9 if s['size']==c]] if q]),fit=fr,teams=ex(True),early=ex(False),types=sorted([[k]+rec(v) for k,v in bm.items()],key=lambda z:-z[1])+([['Anytime TD']+rec(TDS)] if TDS else [])+([['First TD']+rec(TD1)] if TD1 else []),edges=[['Price + Hot']+pv(lambda v,h:v>=.93 and h>=.6),['Best price']+pv(lambda v,h:v>=.96),['Hot but pricey']+pv(lambda v,h:v<.9 and h>=.6),['Fits the game script']+rec((w,q) for r,w,q in X if str(r.get('gs',''))[:1]=='1' and float(r['books'] or 0)>=3),['Rushing under, tough defense']+rec((not w,1-q) for r,w,q in X if sp=='nfl' and r['market'] in RUNS and r['rank']!='' and int(float(r['rank']))>=25 and float(r['books'] or 0)>=3),['Good price before kickoff']+rec((not w,1-q) if r['gdp']=='u' else (w,q) for r,w,q in X if sp=='nfl' and str(r.get('gdp','')) in('u','o')),['Receiving yards under, cold']+rec((not w,1-q) for r,w,q in X if sp=='nfl' and r['market']=='player_reception_yds' and r['hit10']!='' and float(r['hit10'])<=.3 and float(r['books'] or 0)>=3),['Cold, but over in his last 3, under']+rec((not w,1-q) for r,w,q in X if str(r.get('cu',''))[:1]=='1' and float(r['books'] or 0)>=3),['Skipped for his share, over']+rec((w,q) for r,w,q in X if str(r.get('tp',''))[:1]=='1'),['Skipped, hardly runs it, rush yards over']+rec((w,q) for r,w,q in X if str(r.get('tp',''))[:1]=='2'),['Yards overs, line under 20']+rec((w,q) for r,w,q in X if sp=='nfl' and 'yds' in r['market'] and '@' not in r['market'] and float(r['line'])<20 and float(r['books'] or 0)>=3),['Early line far under a sportsbook']+rec((float(r['res'])>float(r['line']),float(r['fair'])) for r in LOG if r['sport']==sp and '@' in r['market'] and str(r.get('lo',''))[:1]=='1' and r['res'] not in('','void') and float(r['res'])!=float(r['line'])),['Looks low, last 3 hours']+rec((w,q) for r,w,q in X if str(r.get('lo',''))[:1]=='1'),['1Q over .5 catches, usually has one']+rec((w,q) for r,w,q in Z if sp=='nfl' and r['market']=='player_receptions@q1' and float(r['line'])==.5 and r['hit10']!='' and float(r['hit10'])>.5),['1Q over .5 catches, usually has one, 1.7x+']+rec((w,q) for r,w,q in Z if sp=='nfl' and r['market']=='player_receptions@q1' and float(r['line'])==.5 and r['hit10']!='' and float(r['hit10'])>.5 and r['om']!='' and float(r['om'])*1.87>=1.695),['1Q catches, left out of slips']+rec((w,q) for r,w,q in Z if sp=='nfl' and r['market']=='player_receptions@q1' and r['om']!='' and r['hit10']!='' and q*float(r['om'])/BE>=.93 and not(float(r['hit10'])>.5 and float(r['om'])*1.87>=1.695)),['Overs past 1.95x, left out']+rec((w,q) for r,w,q in X if sp=='nfl' and r['om']!='' and float(r['om'])>HICAP and float(r['books'] or 0)>=3),['Touchdown, 2 to 2.6x, scored in 4+ of 10']+rec((w,q) for r,w,q in Z if r['market']=='player_anytime_td' and r['om']!='' and 1.995<=float(r['om'])*1.87<=2.605 and r['hit10']!='' and float(r['hit10'])>=.395),['1H receiving yards under, tough']+rec((not w,1-q) for r,w,q in Z if sp=='nfl' and r['market']=='player_reception_yds@h1' and r['rank']!='' and int(float(r['rank']))>=25),['Bigger role from an injury']+rec((w,q) for r,w,q in X if r.get('bump')),['Hot: over in 8+ of last 10']+hh(.8,1),['Cold: over in 2 or fewer of 10']+hh(0,.2),['Easiest 5 matchups']+rk(lambda x:x<=5),['Toughest 5 matchups']+rk(lambda x:x>top-5),['Line moved up']+mv(1),['Line moved down']+mv(-1)],
   sizes=[srow(q,z) for z in(2,3,4,5) for q in [[s for s in D if s['size']==z]] if q or z>2],
   slips=[dict(d=s['date'],z=s['size'],pay=s['pay'],up=s.get('up',0),res=s['res'] or ('not verified' if s.get('nv') else ''),**({'sg':1} if shared(s) else {}),**oldmark(s),legs=[[l['p'],l['s'],l['l'],l['m'],l.get('r',''),l.get('say','')] for l in s['legs']],**({'g':s['g']} if s.get('g') else {})) for s in sorted(S+ST+OM,key=lambda s:(s['date'],s['size']),reverse=True)[:120]],
   ou=dict(sizes=[srow(q,z,sh) for sh in(0,1) for z in(3,4,5) for q in [[s for s in OU if s['res'] and s['size']==600+z and bool(s['k'])==bool(sh)]] if q],
    legs=[[n]+rec({(s['date'],l['pid'],l['mk'],l['l'],l['s']):(l['r']=='won',l['f']) for s in OU for l in s['legs'] if l.get('r') in('won','lost') and l['s']==c}.values()) for n,c in(('Overs','o'),('Unders','u'))],
    slips=[dict(d=s['date'],z=s['size'],k=s['k'],pay=s['pay'],res=s['res'],**({'sg':1} if shared(s) else {}),**oldmark(s),legs=[[l['p'],l['s'],l['l'],l['m'],l.get('r',''),l.get('say','')] for l in s['legs']]) for s in sorted(OU,key=lambda s:(s['size'],s['k'])) if s['k'] and s['date'] in sorted({q['date'] for q in OU})[-4:]]) if OU else None,
   story=[srow(q,z) for z in(3,4,5) for q in [[s for s in ST if s['res'] and s['size']==400+z]] if q])
# For Live now, once a game is on and off the board: the last line before the game, what he usually adds after halftime (last 10), and whether a tested under applied.
LVM={'nfl':('pass_attempts','pass_completions','pass_yds','pass_tds','rush_attempts','rush_yds','rush_reception_yds','receptions','reception_yds'),'nba':('points','rebounds','assists','points_rebounds_assists')}
pk_=lambda x:re.sub('[^a-z]','',re.sub(r' (jr|sr|ii|iii|iv|v)\.?$','',unicodedata.normalize('NFKD',re.sub(r' \([A-Z]+\)$','',x)).encode('ascii','ignore').decode().lower()))  # same as pk() on the page
LIVE={'nfl':{},'nba':{}};LVG={'nfl':{},'nba':{}}  # LVG: the total and the home team's spread before the game
for r in LOG:
  sp,m=r['sport'],r['market']
  if r['date']==TODAY and m in('totals','spreads') and (m=='totals' or r['team']==r['game'].split('@')[-1]):
    try:LVG[sp].setdefault(r['game'],{})[m[0]]=float(r['line'])
    except ValueError:pass
  if r['date']!=TODAY or m not in ['player_'+x for x in LVM[sp]]:continue
  try:
    A_,B_=STAT.get((sp,m,r['pid']),{}),STAT.get((sp,m+'@h1',r['pid']),{});G_=[z for z in known(sp,m,r['pid'],played(sp,r['pid'],m)) if z<TODAY];D_=[z for z in known(sp,m+'@h1',r['pid'],played(sp,r['pid'],m+'@h1')) if z in G_ and ('yds' in m or A_.get(z,0)>=B_.get(z,0))][-10:] if B_ else []  # yards can go down after halftime, nothing else can
    G_=G_[-10:]
    LIVE[sp][pk_(r['player'])+'|'+m]=dict(g=[round(A_.get(z,0)) for z in G_],o=r['opp'],k=int(float(r['rank'])) if r['rank']!='' else None,s=r.get('pos',''),p=r['player'],t=r['team'],l=float(r['line']),v=[round(A_.get(z,0)-B_.get(z,0)) for z in D_],w='ru' if sp=='nfl' and m in RUNS and r['rank']!='' and float(r['rank'])>=25 else 'cu' if str(r.get('cu',''))[:1]=='1' else '')
  except Exception as e:print('WARNING: live notes skipped one line:',type(e).__name__)
DATA=dict(lv=LIVE,lg=LVG,asof=asof or '',**({'flex4':flex4_board()} if flex4_board() else {}),sports={sp:dict(rows=[{k:v for k,v in r.items() if k not in('pid','mk')} for r in rows[sp]],games=games[sp],gl=GL[sp],swing=SWING[sp],swc=[{k:v for k,v in c.items() if k not in('pid','mk')} for c in swlist(SW[sp])],fits=FITS[sp],hot=HOT[sp],mix=MIX[sp],story=STORY[sp],rec=record(sp),**({'star':STAR[sp]} if sp in STAR else {})) for sp in rows})
open(W+'/data.js','w').write('window.BOARD='+json.dumps(DATA,separators=(',',':')).replace('</','<\\/')+';')
stamp4(SL);ODD4=collections.Counter(x for s in SL for x in [odd4(s)] if x);print('flex stamps',sum('fb' in s for s in SL),'odd',dict(ODD4));json.dump(SL,open(W+'/log/slips.json','w'),separators=(',',':'));PP or json.dump(STR,open(W+'/log/star.json','w'),separators=(',',':'));json.dump(QL,open(W+'/log/quiet.json','w'),separators=(',',':'));json.dump(OLDER,open(W+'/log/older.json','w'),separators=(',',':'));json.dump(CLV,open(W+'/log/clv.json','w'),separators=(',',':'))
cols=['date','sport','game','team','opp','player','pid','market','line0','line','fair','books','om','um','hit10','rank','bump','sm','gs','lo','tp','cu','gdp','pos','res','gv','src'];by=collections.defaultdict(list)
for r in LOG:by[r['date'][:7]].append(r)
for m,R in by.items():pd.DataFrame(R).reindex(columns=cols).fillna('').to_csv(f'{W}/log/lines-{m}.csv',index=False)
print('long shots',{k:list(v.get('',{})) for k,v in SWING.items()});print('touchdown legs in them',[sum(tdleg(c) for c in b['legs']) for b in SWING.get('nfl',{}).get('',{}).values()],'| slip overs past the cutoff',sum(high(r,'nfl') for v in HOT.get('nfl',{}).values() for q in v.values() for r in rows['nfl'] if [r['p'],r['m'],r['l'],r['d']] in q));print('quiet test slips',len(QL),'graded',sum(bool(s['res']) for s in QL));print('as of',asof,'| rows',{k:len(v) for k,v in rows.items()},'| graded now',new,'| waiting',sum(r['res']=='' for r in LOG),'| names not matched',len(miss))
