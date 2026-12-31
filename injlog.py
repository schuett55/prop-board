"""Keeps what the injury list said BEFORE each game, for research only. TEST COPY, December 30, 2026.
Uses the list the alerts already asked for: it never asks for anything itself. Nothing in the app reads these files.
One locked file a look on the `injuries` branch, made once. GitHub refuses a file name that is taken, so nothing can be replaced.
A look that failed is written down as failed. It says nothing about any player, least of all that he is healthy.
Only teams whose game had not started when the answer came in are kept.
Whatever goes wrong in here stays in here: the alerts carry on. Saving runs in the background, because a slow GitHub made one alert 29 minutes late in a test when it did not. The public log shows counts only."""
import base64,gzip,hashlib,json,os,threading,time,urllib.error,urllib.request
from datetime import datetime,timezone
import nbastatus
from common import LEFT,lock
from live import key
REPO=os.environ.get('GITHUB_REPOSITORY','schuett55/prop-board');RUN=os.environ.get('GITHUB_RUN_ID','local')+'-'+os.environ.get('GITHUB_RUN_ATTEMPT','1');ON=os.environ.get('INJ_LOG')=='on';BRANCH=os.environ.get('INJ_BRANCH','injuries')
RULE=hashlib.sha256(open(nbastatus.__file__,'rb').read()).hexdigest()[:12];SAW={};WAIT=[];N=dict(saved=0,failed_looks=0,taken=0,errors=0,dropped=0,unlockable=0);T=dict(tried=0,paused=0,n=0,job=None)
iso=lambda t:datetime.fromtimestamp(t,timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ');MOST=150  # looks that may wait for GitHub, more than a whole day of them. Past that the newest are let go and counted, what already waits is kept
last=lambda s,sp='nfl':'' if not isinstance(s,str) or not s.strip() else nbastatus.team(s) if sp=='nba' else s.split()[-1].lower()  # NBA teams by the app's own code
def saw(sp,d,asked):  # called right after the alerts' own request. Only remembers
  if ON:SAW[sp]=(d,asked,time.time())
def games(B,sp):  # {last word of the team: its next game}. id: league, Eastern date of the tip, teams
  G={}
  for g in B['sports'][sp]['games']:
    t=nbastatus.ts(g['t'])
    if t is None:continue
    x=dict(id=f"{sp}|{nbastatus.day(t)}|{g['k']}",n=g['n'],tip=g['t'],t=t)
    for s in g['n'].split(' at '):G.setdefault(last(s,sp),[]).append(x)
  return {k:sorted(v,key=lambda x:x['t']) for k,v in G.items()}
def look(sp,d,asked,got,S,B,now,R=None):  # one look, ready to lock
  o=dict(v=1,kind='look',sport=sp,asked=iso(asked),got=iso(got),rule=RULE,board=(B or {}).get('at'),result='ok',games=[],rows=[],count={})
  P=d.get('players') if isinstance(d,dict) else None
  if d is None:o['result']='failed';return o
  if not isinstance(P,list) or not P:o['result']='empty';return o
  try:G=games(B,sp)
  except (KeyError,TypeError,AttributeError):G=None
  if not G:o['result']='no board';o['count']=dict(listed=len(P));return o  # without the games nobody can say which rows are from before a tip
  nxt={k:next((x for x in v if x['t']>got),None) for k,v in G.items()};o['games']=sorted({x['id']:{k:x[k] for k in('id','n','tip')} for x in nxt.values() if x}.values(),key=lambda x:x['id'])
  C=dict(listed=len(P),kept=0,started=0,no_game=0,broken=0);A={};off=set()
  if sp=='nba':
    try:A=nbastatus.read(P,lambda p:(S['rel'].get('nba|'+key(p['player_name'])) or {}).get('t0') or (nxt.get(last(p.get('team'),sp)) or {}).get('t'),now)
    except Exception:A={};o['result']='ok, status not worked out'
  for p in P:
    if not isinstance(p,dict) or not isinstance(p.get('player_name'),str) or not last(p.get('team'),sp):C['broken']+=1;continue
    k=last(p['team'],sp)
    if k not in G:C['no_game']+=1;off.add(p['team']);continue
    if not nxt[k]:C['started']+=1;continue
    if sp=='nba':a=A.get(p['player_name']);r=dict(c=a['c'],by=a['by'],word=a['word'],published=iso(a['pub']) if a['pub'] else None) if a else None
    else:r=dict(c=(R.get(key(p['player_name'])) or [''])[0],by='list',word=p.get('status'),published=p.get('source_updated_at')) if isinstance(R,dict) else None
    o['rows'].append(dict(game=nxt[k]['id'],key=key(p['player_name']),resolved=r,raw=p));C['kept']+=1
  o['count']=C;o['not_playing']=sorted(off);return o  # not_playing: teams on the list without a game on our board, by name, so a team spelled a new way can be found
def add(o,now):
  T['n']+=1;o['run']=RUN;o['n']=T['n'];d=datetime.fromtimestamp(now,nbastatus.ET);o['file']=f"{d:%Y/%m/%d}/{o['sport']}-{datetime.fromtimestamp(now,timezone.utc):%Y%m%dT%H%M%SZ}-{RUN}-{T['n']}.json"
  if len(WAIT)>=MOST and o['kind']!='end':N['dropped']+=1;return
  WAIT.append(o)
def shut(o):return json.dumps(lock(gzip.compress(json.dumps(o,separators=(',',':'),allow_nan=False).encode(),mtime=0))).encode()  # locked before it goes anywhere: AES-256-GCM, its own salt and nonce every time
def push(o,b=None):  # one new file through GitHub's own door. It answers 422 when the name is taken, so an old file cannot change
  q=dict(message='Injury look',branch=BRANCH,content=base64.b64encode(b or shut(o)).decode())
  urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{REPO}/contents/{o['file']}",data=json.dumps(q).encode(),method='PUT',headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Accept':'application/vnd.github+json','User-Agent':'prop-board'}),timeout=12).read()
def keep(S,B,now,R=None):  # at the very end of a round, after the alerts went out. Never raises
  if not ON:return
  try:
    if not T['n']:add(dict(v=1,kind='start',sport='all',at=iso(now),rule=RULE),now)
    new=bool(SAW)
    for sp in list(SAW):
      d,a,g=SAW.pop(sp)
      try:o=look(sp,d,a,g,S,B,now,(R or {}).get(sp))
      except Exception as e:N['errors']+=1;o=dict(v=1,kind='look',sport=sp,asked=iso(a),got=iso(g),rule=RULE,result='failed',why=type(e).__name__,games=[],rows=[],count={})
      N['failed_looks']+=not o['result'].startswith('ok');add(o,now)
    if LEFT[0] is not None and LEFT[0]<45 and now-T['paused']>=1800:T['paused']=now;add(dict(v=1,kind='low',sport='all',at=iso(now),left=LEFT[0]),now)  # the alerts look less often now
    if WAIT and (new or now-T['tried']>=240):go(lambda:send(now))
  except Exception:N['errors']+=1
def go(f):  # one save at a time, never waited for
  if T['job'] is None or not T['job'].is_alive():T['job']=threading.Thread(target=f,daemon=True);T['job'].start()
def send(now,most=6,until=None):  # oldest first. Stops at the first trouble and tries again later
  T['tried']=now
  for _ in range(min(most,len(WAIT))):
    if until and time.time()>until:return
    o=WAIT[0]
    try:b=shut(o)
    except Exception:  # this one can never be locked: it must not hold up the rest. A bare failed look takes its place
      N['unlockable']+=1;WAIT[0]={k:o.get(k) for k in('v','kind','sport','asked','got','at','rule','run','n','file')}|dict(result='failed',why='could not be locked',games=[],rows=[],count={});o=WAIT[0]
      try:b=shut(o)
      except Exception:WAIT.pop(0);continue
    try:push(o,b)
    except urllib.error.HTTPError as e:
      if e.code!=422:return  # tried again later
      N['taken']+=1;WAIT.pop(0);continue  # the name is taken: the file that is there stays. Also what we hear when a save worked and only its answer got lost
    except Exception:return
    WAIT.pop(0);N['saved']+=1
def done(now):
  if not ON:return
  try:
    if T['job'] is not None:T['job'].join(20)  # the watch is over, now there is time
    add(dict(v=1,kind='end',sport='all',at=iso(now),counts=dict(N,waiting=len(WAIT))),now);send(now,MOST+1,time.time()+180)  # at most 3 minutes, the job has 25 to spare
  except Exception:N['errors']+=1
  print('Injury looks saved:',N['saved'],'| looks that failed:',N['failed_looks'],'| name already taken:',N['taken'],'| not saved:',len(WAIT)+N['dropped']+N['unlockable'],'| errors:',N['errors'])
