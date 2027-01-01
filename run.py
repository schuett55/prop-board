"""Refreshes the prop board. No AI involved. Needs two secrets: PROPLINE_KEY and BOARD_PASS."""
import gzip,os,sys,json,time,io,zipfile,shutil,subprocess,hashlib
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
from common import BOOKS as BK,SP,LEFT,api,lock,unlock
import nbabox,nbastatus,sched
BOOKS=BK+',prizepicks'  # PrizePicks comes in the same request
HERE=os.path.dirname(os.path.abspath(__file__));STATE=os.path.join(HERE,'history','history.json')
MK={'basketball_nba':'player_points,player_rebounds,player_assists,player_threes,player_steals,player_blocks,player_turnovers,player_points_rebounds_assists,player_points_rebounds,player_points_assists,player_rebounds_assists,player_blocks_steals',
'football_nfl':'player_anytime_td,player_pass_attempts,player_pass_completions,player_pass_yds,player_pass_interceptions,player_pass_tds,player_longest_completion,player_rush_attempts,player_rush_yds,player_rush_longest,player_rush_reception_yds,player_receptions,player_reception_targets,player_reception_yds,player_reception_longest,player_kicking_points,player_field_goals_made,player_extra_points_made,player_tackles_assists,player_solo_tackles,player_assists,player_sacks,player_pass_rush_yds,player_1st_td'}
PERIODS=('q1','h1')  # 1st quarter and 1st half
MK={k:v+',h2h,spreads,totals' for k,v in MK.items()}
W=os.path.join(HERE,'work');shutil.rmtree(W,ignore_errors=True);os.makedirs(W+'/log')
if os.path.exists(STATE):
  try:z=zipfile.ZipFile(io.BytesIO(unlock(json.load(open(STATE)))))
  except Exception:sys.exit('The saved history will not open with this BOARD_PASS. Put the old passcode back, or delete the "history" branch to start over.')
  z.extractall(W)
WXF=W+'/log/wx.json';WX=json.load(open(WXF)) if os.path.exists(WXF) else {}  # weather is kept for 3 hours, 1 hour close to kickoff, to save requests
ET=ZoneInfo('America/New_York');now=datetime.now(timezone.utc);today=now.astimezone(ET).date();files=[];early=0;down=0;games=0;notes={'games':{}};NBAEV=[];EVL={}
for sport,sp in SP.items():
  ev=api(f'/sports/{sport}/events')
  if ev is None:down+=1;continue
  if sp=='nba':NBAEV=ev
  EVL[sp]=ev
  use=[]
  for e in ev:
    t=datetime.fromisoformat(e['commence_time'].replace('Z','+00:00'));t=t if t.tzinfo else t.replace(tzinfo=timezone.utc);d=t.astimezone(ET).date()
    if t>now and not e.get('is_outright') and today<=d<=today+timedelta(days=1 if sp=='nfl' else 0):use.append(e)
  print(sp,'games:',len(use));games+=len(use)
  if not use:continue
  teams={x for e in use for x in(e['home_team'],e['away_team'])};P=(api(f'/sports/{sport}/injuries') or {}).get('players',[]);o,q=[],[]
  if sp=='nba':  # one shared answer for the board and the alerts, see nbastatus.py
    tm_=nbastatus.team;TIP={tm_(x):datetime.fromisoformat(e['commence_time'].replace('Z','+00:00')).timestamp() for e in use for x in(e['home_team'],e['away_team'])};A=nbastatus.read([p for p in P if isinstance(p,dict) and tm_(p.get('team')) in TIP],lambda p:TIP[tm_(p['team'])],now.timestamp());o=[n for n,a in A.items() if a['c']=='out'];q=[n for n,a in A.items() if a['c']=='q']
    new=max((a['pub'] for a in A.values() if a['by']=='league'),default=0);print('NBA status: from the league',sum(a['by']=='league' for a in A.values()),'from ESPN',sum(a['by']=='espn' for a in A.values()),'nothing usable',sum(not a['by'] for a in A.values()),'| newest league report published',round((now.timestamp()-new)/60) if new else 'none','min before we asked','| team names we do not know',len(({tm_(p.get('team')) for p in P if isinstance(p,dict)}|set(TIP))-set(nbastatus.TEAMS.values())))
  for p in P if sp!='nba' else ():
    if p.get('team') not in teams:continue
    st=(p.get('official_status') or p.get('status') or '').lower()
    if st in('probable','available'):continue
    if st in('questionable','doubtful','day-to-day'):q.append(p['player_name'])
    else:o.append(p['player_name'])
  if not P:print('WARNING: no injury list for',sp)
  notes[sp]=dict(out=o,q=q)
  ALL={str(g.get('id')):g for g in api(f'/sports/{sport}/odds',ok404=True,markets=MK[sport],bookmakers=BOOKS,period='all') or [] if g.get('bookmakers')}  # one request brings every game: full game, quarters and halves
  for e in use:
    path=f"/sports/{sport}/events/{e['id']}/odds";d=ALL.pop(str(e['id']),None) or api(path,markets=MK[sport],bookmakers=BOOKS,period='all') or api(path,markets=MK[sport],bookmakers=BOOKS)  # asked alone only when it was missing
    if not d or not d.get('bookmakers'):continue
    for b in d['bookmakers']:b['markets']=[m for m in b['markets'] if not m.get('period') or m['period'] in PERIODS];early+=sum(bool(m.get('period')) for m in b['markets'])
    f=f"{W}/odds-{e['id']}.json"
    if sp=='nfl':
      k_=str(e['id']);age=now.timestamp()-WX.get(k_,{}).get('at',0);soon=datetime.fromisoformat(e['commence_time'].replace('Z','+00:00')).timestamp()-now.timestamp()<4*3600
      if age>(50 if soon else 170)*60:
        c=api(f"/sports/{sport}/events/{e['id']}/context",ok404=True)
        if c:WX[k_]=dict(at=now.timestamp(),c=dict(weather=c.get('weather'),is_indoor=c.get('is_indoor')))
      c=WX.get(k_,{}).get('c') or {};w=c.get('weather') or {}
      T_,WD=w.get('temperature_f'),w.get('wind_speed_mph');pp=w.get('precip_probability_pct') or 0;gust=w.get('wind_gust_mph') or 0;cond=(w.get('conditions') or '').strip();inn=bool(c.get('is_indoor'))
      txt='Indoors.' if inn else (f"{round(T_)} degrees, {round(WD)} mph wind"+(f" with gusts to {round(gust)}" if gust>=20 and gust>WD+5 else '')+(f", {cond.lower()}" if cond else '')+(f", {round(pp)}% chance of rain or snow" if pp>=30 else '')+'.' if T_ is not None and WD is not None else '')
      notes['games'][f"{e['away_team']}|{e['home_team']}"]=dict(x=txt,wind=0 if inn else WD or 0,temp=None if inn else T_,pp=0 if inn else pp,cond='' if inn else cond)
    json.dump(d,open(f,'w'));files.append(f);time.sleep(.3)
if down or games and not files:sys.exit('PropLine did not answer, most likely out of requests until 6 PM Central. The board that is up was left alone.')  # without this an empty board would go up
print('quarter and half markets:',early);json.dump({k:v for k,v in WX.items() if now.timestamp()-v['at']<2*86400},open(WXF,'w'))
json.dump(notes,open(W+'/notes.json','w'))
# NBA box scores (nbabox.py): the games on file are kept in the saved history. Trouble here never stops the board, it goes up with the games it has
NB=W+'/log/nbabox.json.gz';SEED=os.path.join(HERE,'history','nbabox.json')
if os.path.exists(NB):BX=json.load(gzip.open(NB,'rt'))
elif os.path.exists(SEED):BX=json.loads(gzip.decompress(unlock(json.load(open(SEED)))))  # the first run after the switch
else:sys.exit('There are no NBA box scores on file, so the board was left as it was. Fill them in first (nbaseed.py).')
try:print('NBA box scores:',nbabox.update(BX,NBAEV,api if LEFT[0] is None or LEFT[0]>300 else lambda *a,**k:None,now.timestamp()))
except Exception as e:print('WARNING: NBA box scores not brought up to date:',repr(e)[:150])
with gzip.GzipFile(NB,'wb',9,mtime=0) as f:f.write(json.dumps(BX,separators=(',',':'),sort_keys=True).encode())
os.makedirs(W+'/cache',exist_ok=True);shutil.copy(NB,W+'/cache/nbabox.json.gz')
r=subprocess.run([sys.executable,os.path.join(HERE,'engine.py'),W]+files)
if r.returncode:sys.exit('The math step failed, so the board was left as it was.')
data=open(W+'/data.js').read()[len('window.BOARD='):-1].encode()
# The same board again with PrizePicks' numbers and payouts. Its slips and record live in pp/log. If it fails, the Underdog board still goes up and the page hides the switch.
P=W+'/pp';os.makedirs(P+'/log',exist_ok=True);shutil.copy(W+'/notes.json',P)
q=subprocess.run([sys.executable,os.path.join(HERE,'engine.py'),P]+files,env={**os.environ,'APP':'pp','CACHE':W+'/cache'})
if q.returncode:print('WARNING: the PrizePicks board failed, only Underdog went up')
else:
  J=json.loads(data);X=json.loads(open(P+'/data.js').read()[len('window.BOARD='):-1]);J['pp']=dict(asof=X['asof'],sports=X['sports']);data=json.dumps(J,separators=(',',':')).encode()
try:J=json.loads(data);J['sch']=sched.page(sched.keep(W+'/log/sched.json',EVL,now.timestamp()));data=json.dumps(J,separators=(',',':')).encode()  # the days that have games, for the words on the page
except Exception as e:print('WARNING: no game days for the page:',type(e).__name__)
b=io.BytesIO()
with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for f in sorted(os.listdir(W+'/log')):z.write(f'{W}/log/{f}','log/'+f)
  for f in sorted(os.listdir(P+'/log')):z.write(f'{P}/log/{f}','pp/log/'+f)
os.makedirs(os.path.dirname(STATE),exist_ok=True);json.dump(lock(b.getvalue()),open(STATE,'w'))
S=os.path.join(HERE,'site');shutil.rmtree(S,ignore_errors=True);os.makedirs(S);[shutil.copy(os.path.join(HERE,f),S) for f in('index.html','sw.js','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png')];shutil.copytree(os.path.join(HERE,'cast'),S+'/cast') if os.path.isdir(os.path.join(HERE,'cast')) else 0;page=open(S+'/index.html').read();ver=hashlib.sha256(page.encode()).hexdigest()[:12];open(S+'/index.html','w').write(page.replace("VER='PAGEVER'",f"VER='{ver}'"));json.dump(dict(lock(data),ver=ver,at=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')),open(S+'/board.json','w'))
print('Board built with',len(files),'games. Requests left today:',LEFT[0],'resets',LEFT[1])
