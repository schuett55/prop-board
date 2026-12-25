"""Refreshes the prop board. No AI involved. Needs two secrets: PROPLINE_KEY and BOARD_PASS."""
import os,sys,json,gzip,time,base64,io,zipfile,shutil,subprocess,urllib.request,urllib.error,urllib.parse
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
KEY=os.environ.get('PROPLINE_KEY','').strip();PASS=os.environ.get('BOARD_PASS','').strip();API=os.environ.get('PROPLINE_BASE','https://api.prop-line.com/v1')
if not KEY:sys.exit('Add the PROPLINE_KEY secret first (Settings, Secrets and variables, Actions).')
if len(PASS)<12:sys.exit('BOARD_PASS must be at least 12 characters. Three or four random words works well.')
HERE=os.path.dirname(os.path.abspath(__file__));STATE=os.path.join(HERE,'history','history.json');ITER=600000
BOOKS='underdog,pinnacle,fanduel,draftkings,betmgm,betrivers,fanatics,bovada,betonlineag,novig'
MK={'basketball_nba':'player_points,player_rebounds,player_assists,player_threes,player_steals,player_blocks,player_turnovers,player_points_rebounds_assists,player_points_rebounds,player_points_assists,player_rebounds_assists,player_blocks_steals',
'football_nfl':'player_pass_attempts,player_pass_completions,player_pass_yds,player_pass_interceptions,player_pass_tds,player_longest_completion,player_rush_attempts,player_rush_yds,player_rush_longest,player_rush_reception_yds,player_receptions,player_reception_targets,player_reception_yds,player_reception_longest,player_kicking_points,player_field_goals_made,player_extra_points_made,player_tackles_assists,player_solo_tackles,player_assists'}
LIVEMK={'nfl':'player_pass_attempts,player_pass_completions,player_pass_yds,player_pass_interceptions,player_pass_tds,player_rush_attempts,player_rush_yds,player_rush_reception_yds,player_receptions,player_reception_yds,player_kicking_points,player_field_goals_made,player_tackles_assists','nba':MK['basketball_nba']}
PERIODS=('q1','h1')  # 1st quarter and 1st half
MK={k:v+',h2h,spreads,totals' for k,v in MK.items()}
SP={'basketball_nba':'nba','football_nfl':'nfl'}
def kdf(salt,it):return PBKDF2HMAC(hashes.SHA256(),32,salt,it).derive(PASS.encode())
def lock(b):
  s,i=os.urandom(16),os.urandom(12);e=lambda x:base64.b64encode(x).decode();return dict(v=1,iter=ITER,salt=e(s),iv=e(i),data=e(AESGCM(kdf(s,ITER)).encrypt(i,b,None)))
def unlock(o):
  d=base64.b64decode;return AESGCM(kdf(d(o['salt']),o['iter'])).decrypt(d(o['iv']),d(o['data']),None)
def api(path,ok404=False,**q):
  url=API+path+('?'+urllib.parse.urlencode(q) if q else '')
  for n in range(4):
    try:
      r=urllib.request.urlopen(urllib.request.Request(url,headers={'X-API-Key':KEY,'Accept-Encoding':'gzip','User-Agent':'prop-board/1.0'}),timeout=120);b=r.read()
      return json.loads(gzip.decompress(b) if r.headers.get('Content-Encoding')=='gzip' else b)
    except urllib.error.HTTPError as e:
      if e.code==404 and ok404:return None
      if e.code==401:sys.exit('PropLine did not accept the key. Check the PROPLINE_KEY secret.')
      err=f'HTTP {e.code}';wait=min(int(e.headers.get('Retry-After') or 5),60)
    except Exception as e:err=type(e).__name__;wait=5
    time.sleep(wait)
  print('SKIPPED',path,err);return None
W=os.path.join(HERE,'work');shutil.rmtree(W,ignore_errors=True);os.makedirs(W+'/log')
if os.path.exists(STATE):
  try:z=zipfile.ZipFile(io.BytesIO(unlock(json.load(open(STATE)))))
  except Exception:sys.exit('The saved history will not open with this BOARD_PASS. Put the old passcode back, or delete the "history" branch to start over.')
  z.extractall(W)
ET=ZoneInfo('America/New_York');now=datetime.now(timezone.utc);today=now.astimezone(ET).date();files=[];early=0;notes={'games':{},'live':[]}
for sport,sp in SP.items():
  ev=api(f'/sports/{sport}/events')
  if ev is None:continue
  use=[]
  for e in ev:
    t=datetime.fromisoformat(e['commence_time'].replace('Z','+00:00'));t=t if t.tzinfo else t.replace(tzinfo=timezone.utc);d=t.astimezone(ET).date()
    if not e.get('is_outright') and d==today and t>now-timedelta(hours=5):notes['live'].append(dict(s=sp,id=str(e['id']),n=f"{e['away_team'].split()[-1]} at {e['home_team'].split()[-1]}",t=t.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')))
    if t>now and not e.get('is_outright') and today<=d<=today+timedelta(days=1 if sp=='nfl' else 0):use.append(e)
  print(sp,'games:',len(use))
  if not use:continue
  teams={x for e in use for x in(e['home_team'],e['away_team'])};P=(api(f'/sports/{sport}/injuries') or {}).get('players',[]);o,q=[],[]
  for p in P:
    if p.get('team') not in teams:continue
    st=(p.get('official_status') or p.get('status') or '').lower()
    if st in('probable','available'):continue
    if st in('questionable','doubtful','day-to-day'):q.append(p['player_name'])
    else:o.append(p['player_name'])
  if not P:print('WARNING: no injury list for',sp)
  notes[sp]=dict(out=o,q=q)
  for e in use:
    path=f"/sports/{sport}/events/{e['id']}/odds";d=api(path,markets=MK[sport],bookmakers=BOOKS,period='all') or api(path,markets=MK[sport],bookmakers=BOOKS)  # one request covers full game, quarter and half
    if not d or not d.get('bookmakers'):continue
    for b in d['bookmakers']:b['markets']=[m for m in b['markets'] if not m.get('period') or m['period'] in PERIODS];early+=sum(bool(m.get('period')) for m in b['markets'])
    f=f"{W}/odds-{e['id']}.json"
    if sp=='nfl':
      c=api(f"/sports/{sport}/events/{e['id']}/context",ok404=True) or {};w=c.get('weather') or {}
      notes['games'][f"{e['away_team']}|{e['home_team']}"]=dict(x='Indoors.' if c.get('is_indoor') else f"{round(w['temperature_f'])} degrees, {round(w['wind_speed_mph'])} mph wind"+(f", {round(w['precip_probability_pct'])}% chance of rain or snow" if (w.get('precip_probability_pct') or 0)>=30 else '')+'.' if w.get('temperature_f') is not None and w.get('wind_speed_mph') is not None else '',wind=0 if c.get('is_indoor') else w.get('wind_speed_mph') or 0)
    json.dump(d,open(f,'w'));files.append(f);time.sleep(.3)
print('quarter and half markets:',early)
json.dump(notes,open(W+'/notes.json','w'))
r=subprocess.run([sys.executable,os.path.join(HERE,'engine.py'),W]+files)
if r.returncode:sys.exit('The math step failed, so the board was left as it was.')
data=json.loads(open(W+'/data.js').read()[len('window.BOARD='):-1]);data['live']=notes['live']
data['lines']={}
for g in notes['live']:  # games under way: one request each, trimmed to what the Live now view compares
  if datetime.fromisoformat(g['t'].replace('Z','+00:00'))>datetime.now(timezone.utc):continue
  sport=next(k for k,v in SP.items() if v==g['s']);d=api(f"/sports/{sport}/events/{g['id']}/odds",markets=LIVEMK[g['s']],bookmakers=BOOKS)
  if not d:continue
  B=[]
  for b in d.get('bookmakers') or []:
    M=[dict(key=m['key'],outcomes=[{k:o.get(k) for k in('name','description','point','price','payout_multiplier','player_team') if o.get(k) is not None} for o in m['outcomes'] if o['name'] in('Over','Under') and o.get('point') is not None]) for m in b['markets'] if not m.get('suspended_at') and not m.get('period')]
    B.append(dict(key=b['key'],last_update=b['last_update'],pregame_only=b.get('pregame_only') or False,markets=[m for m in M if m['outcomes']]))
  data['lines'][g['id']]=dict(at=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),bookmakers=B)
print('live games:',len(data['lines']))
data=json.dumps(data,separators=(',',':')).encode()
b=io.BytesIO()
with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for f in sorted(os.listdir(W+'/log')):z.write(f'{W}/log/{f}','log/'+f)
os.makedirs(os.path.dirname(STATE),exist_ok=True);json.dump(lock(b.getvalue()),open(STATE,'w'))
S=os.path.join(HERE,'site');shutil.rmtree(S,ignore_errors=True);os.makedirs(S);[shutil.copy(os.path.join(HERE,f),S) for f in('index.html','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png')];json.dump(lock(data),open(S+'/board.json','w'))
print('Board built with',len(files),'games.')
