"""Keeps what the injury list said BEFORE each game, for research only. TEST COPY, December 30, 2026.
Uses the list the alerts already asked for: it never asks for anything itself. Nothing in the app reads these files.
One locked file a look on the `injuries` branch, made once. GitHub refuses a file name that is taken, so nothing can be replaced.
The lock has nothing to do with the board passcode. INJ_PUB can only lock. What opens it is kept in the private project and is never here, so nobody who reads this project, or guesses the passcode, can read a look. No INJ_PUB: nothing is saved.
A look leaves the line only when GitHub took it, or when the file there is proven to be this very one.
A look that failed is written down as failed. It says nothing about any player, least of all that he is healthy.
Only teams whose game had not started when the answer came in are kept.
Whatever goes wrong in here stays in here: the alerts carry on. Saving runs in the background, because a slow GitHub made one alert 29 minutes late in a test when it did not. The public log shows counts only."""
import base64,gzip,hashlib,json,os,threading,time,urllib.error,urllib.parse,urllib.request
from datetime import datetime,timezone
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey,X25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
import nbastatus
from common import LEFT
from live import key
REPO=os.environ.get('GITHUB_REPOSITORY','schuett55/prop-board');RUN=os.environ.get('GITHUB_RUN_ID','local')+'-'+os.environ.get('GITHUB_RUN_ATTEMPT','1');BRANCH=os.environ.get('INJ_BRANCH','injuries')
def pub(x):
  try:b=base64.b64decode((x or '').strip(),validate=True);return X25519PublicKey.from_public_bytes(b) if len(b)==32 and any(b) else None
  except ValueError:return None
PUB=pub(os.environ.get('INJ_PUB'));ON=os.environ.get('INJ_LOG')=='on' and PUB is not None
M=threading.Lock();ONE=threading.Lock();STOP=threading.Event()  # M: the line itself. ONE: only its holder may save, in the background or at the end
RULE=hashlib.sha256(open(nbastatus.__file__,'rb').read()).hexdigest()[:12];SAW={};WAIT=[];N=dict(saved=0,failed_looks=0,already=0,refused=0,renamed=0,errors=0,dropped=0,unlockable=0);T=dict(tried=0,paused=0,n=0,job=None)
iso=lambda t:datetime.fromtimestamp(t,timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ');MOST=150  # looks that may wait for GitHub, more than a whole day of them. Past that the newest are let go and counted, what already waits is kept
last=lambda s,sp='nfl':'' if not isinstance(s,str) or not s.strip() else nbastatus.team(s) if sp=='nba' else s.split()[-1].lower()  # NBA teams by the app's own code
KNOWN=dict(nba=set(nbastatus.TEAMS.values()),nfl=set('cardinals falcons ravens bills panthers bears bengals browns cowboys broncos lions packers texans colts jaguars chiefs rams chargers raiders dolphins vikings patriots saints giants jets eagles steelers 49ers seahawks buccaneers titans commanders'.split()))
NFLC=dict({x:'out' for x in('out','injured_reserve','ir','pup','physically_unable_to_perform','nfi','non_football_injury','suspended','suspension')},**{x:'q' for x in('questionable','doubtful','day_to_day')},probable='',available='',active='')  # words we know. Any other word is no status here, whatever the alerts make of it
word=lambda x:x.strip().lower().replace(' ','_').replace('-','_') if isinstance(x,str) else None
def ours(p,x,all_,got):  # a league report names its game by time. nbastatus takes any game of that day. Here, when it could be another game of that day, the league's part is not used
  g=nbastatus.ts(p.get('official_game_at'))
  if g is None or abs(g-x['t'])<=300 or nbastatus.day(g)!=nbastatus.day(x['t']):return p
  if g>got and not any(y['id']!=x['id'] and nbastatus.day(y['t'])==nbastatus.day(x['t']) for y in all_):return p  # his only game that day, still ahead: a moved start
  return {k:v for k,v in p.items() if not k.startswith('official_')}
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
  o=dict(v=3,kind='look',sport=sp,asked=iso(asked),got=iso(got),rule=RULE,board=(B or {}).get('at'),result='ok',games=[],cover=[],rows=[],count={})
  P=d.get('players') if isinstance(d,dict) else None
  if d is None:o['result']='failed';return o
  if not isinstance(P,list) or not P:o['result']='empty';return o
  try:G=games(B,sp)
  except (KeyError,TypeError,AttributeError):G=None
  if not G:o['result']='no board';o['count']=dict(listed=len(P));return o  # without the games nobody can say which rows are from before a tip
  nxt={k:next((x for x in v if x['t']>got),None) for k,v in G.items()};o['games']=sorted({x['id']:{k:x[k] for k in('id','n','tip')} for x in nxt.values() if x}.values(),key=lambda x:x['id'])
  o['cover']=sorted([x['id'],k] for k,x in nxt.items() if x)  # game and team. A team that plays an earlier game first is NOT covered for its later one: nobody can say 'not listed' about that
  C=dict(listed=len(P),kept=0,started=0,no_game=0,broken=0);A={};off=set()
  W={}
  for p in P:
    if isinstance(p,dict) and isinstance(p.get('player_name'),str) and last(p.get('team'),sp):W.setdefault((p['player_name'],last(p['team'],sp)),[]).append(p)
  if sp=='nba':  # worked out for THIS game's tip and for the moment the list came in. Never with the tip the alerts remember, that can be his last game
    for (nm,k),q in W.items():
      x=nxt.get(k)
      try:A[nm,k]=nbastatus.say([ours(p,x,G[k],got) for p in q],x['t'],got-60) if x else None  # say() lets a report be 60 seconds early, here nothing may be
      except Exception:o['result']='ok, some statuses not worked out'
  names=[key(n) for n,_ in W]
  for p in P:
    if not isinstance(p,dict) or not isinstance(p.get('player_name'),str) or not last(p.get('team'),sp):C['broken']+=1;continue
    k=last(p['team'],sp)
    if k not in KNOWN[sp]:C['broken']+=1;off.add(p['team']);continue  # a team name we can't place: his row can't be tied to a game, so nobody on this list may be called 'not listed'
    if k not in G:C['no_game']+=1;off.add(p['team']);continue
    if not nxt[k]:C['started']+=1;continue
    if sp=='nba':a=A.get((p['player_name'],k));r=dict(c=a['c'],by=a['by'],word=a['word'],published=iso(a['pub'])) if a and a['by'] and a['pub'] else None  # a status without a time we can use is not a status
    else:r=dict(c=NFLC[word(p.get('status_code'))],by='list',word=p.get('status'),published=iso(nbastatus.ts(p['source_updated_at']))) if isinstance(R,dict) and word(p.get('status_code')) in NFLC and (nbastatus.ts(p.get('source_updated_at')) or 9e99)<=got and names.count(key(p['player_name']))==1 else None  # two men with one name: the alerts can't tell them apart either
    o['rows'].append(dict(game=nxt[k]['id'],team=k,tip=nxt[k]['tip'],key=key(p['player_name']),resolved=r,raw=p));C['kept']+=1
  o['count']=C;o['not_playing']=sorted(off);return o  # not_playing: teams on the list without a game on our board, by name, so a team spelled a new way can be found
def add(o,now):
  T['n']+=1;o['run']=RUN;o['n']=T['n'];d=datetime.fromtimestamp(now,nbastatus.ET);o['file']=f"{d:%Y/%m/%d}/{o['sport']}-{datetime.fromtimestamp(now,timezone.utc):%Y%m%dT%H%M%SZ}-{RUN}-{T['n']}.json"
  with M:
    if len(WAIT)>=MOST and o['kind']!='end':N['dropped']+=1;return
    WAIT.append(dict(o=o,b=None,no=0))  # b: the locked file, made once, so a second try sends the very same bytes
def shut(o,to=None):  # a new one time key for every file. The name is part of the lock, so a file put under another name does not open. Filled up to a round size, so the size says little
  to=to or PUB;g=gzip.compress(json.dumps(o,separators=(',',':'),allow_nan=False).encode(),mtime=0);g=len(g).to_bytes(4,'big')+g;g+=bytes(-len(g)%32768);k=X25519PrivateKey.generate();raw=lambda x:x.public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)
  me=raw(k.public_key());iv=os.urandom(12);e=lambda x:base64.b64encode(x).decode();K=HKDF(hashes.SHA256(),32,None,b'prop-board injury look 2'+me+raw(to)).derive(k.exchange(to))
  return json.dumps(dict(v=2,once=e(me),iv=e(iv),data=e(AESGCM(K).encrypt(iv,g,o['file'].encode())))).encode()
def ask(file,data=None):return urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{REPO}/contents/{file}"+('' if data else '?ref='+urllib.parse.quote(BRANCH)),data=data,method='PUT' if data else 'GET',headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Accept':'application/vnd.github+json','User-Agent':'prop-board'}),timeout=12).read()
def there(file,b):  # same: the file there is exactly this one. other: something else has the name. none: nothing there. Anything unclear is an error, and the look stays in line
  try:x=json.loads(ask(file))
  except urllib.error.HTTPError as e:
    if e.code==404:return 'none'
    raise
  if not isinstance(x,dict) or not isinstance(x.get('sha'),str) or x.get('type')!='file':raise ValueError
  return 'same' if x['sha']==hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest() else 'other'
def push(w):  # one new file through GitHub's own door. True only when the file is known to be there
  try:ask(w['o']['file'],json.dumps(dict(message='Injury look',branch=BRANCH,content=base64.b64encode(w['b']).decode())).encode());N['saved']+=1;return True
  except urllib.error.HTTPError as e:
    if e.code not in(409,422):raise
  s=there(w['o']['file'],w['b'])  # 422 can mean the name is taken, or that GitHub did not like the request. So look
  if s=='same':N['saved']+=1;N['already']+=1;return True  # saved before, only the answer got lost
  if s=='other' and w['no']<20:w['o']['file']=w['o']['file'][:-5]+'x.json';w['b']=None;N['renamed']+=1  # never over another file: it gets a new name and goes next time
  else:N['refused']+=1
  w['no']+=1;return False
def keep(S,B,now,R=None):  # at the very end of a round, after the alerts went out. Never raises
  if not ON:return
  try:
    if not T['n']:add(dict(v=3,kind='start',sport='all',at=iso(now),rule=RULE),now)
    new=bool(SAW)
    for sp in list(SAW):
      d,a,g=SAW.pop(sp)
      try:o=look(sp,d,a,g,S,B,now,(R or {}).get(sp))
      except Exception as e:N['errors']+=1;o=dict(v=3,kind='look',sport=sp,asked=iso(a),got=iso(g),rule=RULE,result='failed',why=type(e).__name__,games=[],cover=[],rows=[],count={})
      N['failed_looks']+=not o['result'].startswith('ok');add(o,now)
    if LEFT[0] is not None and LEFT[0]<45 and now-T['paused']>=1800:T['paused']=now;add(dict(v=3,kind='low',sport='all',at=iso(now),left=LEFT[0]),now)  # the alerts look less often now
    if WAIT and not STOP.is_set() and (new or now-T['tried']>=240):go(lambda:send(now))
  except Exception:N['errors']+=1
def go(f):  # one save at a time, never waited for
  if T['job'] is None or not T['job'].is_alive():T['job']=threading.Thread(target=f,daemon=True);T['job'].start()
def send(now,most=6,until=None,end=False):  # oldest first. Stops at the first trouble and tries again later. False: somebody else is saving
  if not end and not ONE.acquire(blocking=False):return False  # at the end, done() already holds it
  try:
    T['tried']=now;tried=set()
    for _ in range(most):
      if until and time.time()>until or STOP.is_set() and not end:return True
      with M:w=next((w for w in WAIT if id(w) not in tried and (end or w['no']<3)),None)  # refused 3 times: it waits for the end, the rest go on
      if not w:return True
      tried.add(id(w))
      if w['b'] is None:
        try:w['b']=shut(w['o'])
        except Exception:  # this one can never be locked: it must not hold up the rest. A bare failed look takes its place
          N['unlockable']+=1;w['o']={k:w['o'].get(k) for k in('v','kind','sport','asked','got','at','rule','run','n','file')}|dict(result='failed',why='could not be locked',games=[],cover=[],rows=[],count={})
          try:w['b']=shut(w['o'])
          except Exception:gone(w);continue
      try:ok=push(w)
      except Exception:return True
      if ok:gone(w)
    return True
  finally:
    if not end:ONE.release()
def gone(w):  # this very one, wherever it stands by now
  with M:
    for i,x in enumerate(WAIT):
      if x is w:del WAIT[i];return
def done(now,wait=60):
  if not ON:return
  try:
    STOP.set()  # the one in the background finishes the file it is on and stops
    mine=ONE.acquire(timeout=wait)
    add(dict(v=3,kind='end',sport='all',at=iso(now),counts=dict(N,waiting=len(WAIT))),now)
    if mine:
      try:send(now,2*MOST,time.time()+180,end=True)  # at most 3 minutes, the job has 25 to spare
      finally:ONE.release()
  except Exception:N['errors']+=1
  print('Injury looks saved:',N['saved'],'| looks that failed:',N['failed_looks'],'| there already:',N['already'],'| refused:',N['refused'],'| NOT SAVED:',len(WAIT)+N['dropped'],'| could not be locked:',N['unlockable'],'| errors:',N['errors'])
