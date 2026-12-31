"""Follows games under way and publishes Underdog's live lines next to the sportsbooks, locked with the passcode. No AI involved.
Started by .github/workflows/live.yml. It leaves at once when no game is on or close, and slows down when the day's free requests run low."""
import os,re,json,gzip,time,subprocess,shutil,unicodedata,statistics as st,collections
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo
from common import BOOKS,SP,LEFT,api,lock
MK={'nfl':'player_pass_attempts,player_pass_completions,player_pass_yds,player_pass_interceptions,player_pass_tds,player_rush_attempts,player_rush_yds,player_rush_reception_yds,player_receptions,player_reception_yds,player_kicking_points,player_field_goals_made,player_tackles_assists',
'nba':'player_points,player_rebounds,player_assists,player_threes,player_steals,player_blocks,player_turnovers,player_points_rebounds_assists,player_points_rebounds,player_points_assists,player_rebounds_assists'}
STAT={'nfl':dict(player_pass_attempts='passing_attempts',player_pass_completions='passing_completions',player_pass_yds='passing_yards',player_pass_interceptions='interceptions',player_pass_tds='passing_tds',player_rush_attempts='rushing_attempts',player_rush_yds='rushing_yards',player_rush_reception_yds='rush_reception_yds',player_receptions='receptions',player_reception_yds='receiving_yards',player_kicking_points='kicking_points',player_field_goals_made='field_goals_made',player_tackles_assists='tackles_assists'),'nba':{m:m[7:] for m in MK['nba'].split(',')}}
KEYOF={v:k for k,v in SP.items()};LAST={'nfl':270,'nba':210}     # minutes after the start when a game is surely over
HALF={'nfl':(65,130),'nba':(45,95)}                             # minutes after the start when halftime can happen
RICH=1200;SOON=75*60;STOP=time.time()+float(os.environ.get('LIVE_HOURS','5.4'))*3600;TICK=float(os.environ.get('LIVE_TICK','20'));OUT=os.environ.get('LIVE_OUT','/tmp/live')
stamp=lambda t:datetime.fromtimestamp(t,timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def schedule():
  G={}
  for sport,sp in SP.items():
    for e in api(f'/sports/{sport}/events') or []:
      if e.get('is_outright'):continue
      t=datetime.fromisoformat(e['commence_time'].replace('Z','+00:00'));t=(t if t.tzinfo else t.replace(tzinfo=timezone.utc)).timestamp()
      if -LAST[sp]*60<t-time.time()<8*3600:G[str(e['id'])]=dict(s=sp,id=str(e['id']),t=t,n=f"{e['away_team'].split()[-1]} at {e['home_team'].split()[-1]}",a=e['away_team'].split()[-1],h=e['home_team'].split()[-1])
  return G
FRESH={'underdog':120};BOOKAGE=120  # seconds. 90 left almost nothing to compare; the two-check rule on the page catches what slips through. Seen Dec 25, 2026: books up to 135 seconds apart made a stale line look like a bargain
def trim(d):  # keep only what the page compares: live over and under prices at numbers Underdog offers, all read at nearly the same moment
  def ok(o):
    if o['name'] not in('Over','Under') or o.get('point') is None:return False
    try:return time.time()-datetime.fromisoformat((o.get('last_seen_at') or cur['last_update']).replace('Z','+00:00')).timestamp()<=FRESH.get(cur['key'],BOOKAGE)
    except ValueError:return False
  B=[];cur=next((b for b in d['bookmakers'] if b['key']=='underdog'),None)
  if not cur:return []
  M=lambda b:[m for m in b['markets'] if not m.get('suspended_at') and not m.get('period')];has={(m['key'],o['point']) for b in d['bookmakers'] if b['key']=='underdog' for m in M(b) for o in m['outcomes'] if ok(o)}
  for b in d['bookmakers']:
    cur=b;ms=[dict(key=m['key'],outcomes=[{k:o[k] for k in('name','description','point','price','payout_multiplier','player_team') if o.get(k) is not None} for o in m['outcomes'] if ok(o) and (m['key'],o['point']) in has]) for m in M(b)]
    B.append(dict(key=b['key'],last_update=b['last_update'],pregame_only=bool(b.get('pregame_only')),markets=[m for m in ms if m['outcomes']]))
  return B
def sofar(g):  # what each player has right now, {name|market: number}. None when the stats are not in
  d=api(f"/sports/{KEYOF[g['s']]}/events/{g['id']}/stats",ok404=True)
  if not isinstance(d,dict) or not d.get('stats'):return None
  T={(key(x['player_name']),x['stat_type']):x['stat_value'] for x in d['stats']};who={a for a,b in T}
  return {f'{p}|{m}':T.get((p,t),0) for p in who for m,t in STAT[g['s']].items() if (p,t) in T}
def pace(on,G,left,now,reset=None):  # seconds between pulls: 2.5 to 15 minutes, spread so the free requests last until they reset or the games end. None: halftime only
  if left is None:return 240 if len(on)<3 else 480 if len(on)<6 else 900
  try:reset=float(reset)
  except (TypeError,ValueError):reset=0
  if not now<reset<now+90000:reset=(now//86400+1)*86400  # PropLine resets at midnight UTC, 6 or 7 PM Central
  ct=datetime.now(ZoneInfo('America/Chicago'));boards=sum(9<=(ct.hour+h)%24<=21 for h in range(1,int((reset-now)/3600)+2))  # hourly boards still to come before the reset
  spare=left-25*boards;end=min(reset,max(g['t']+LAST[g['s']]*40 for g in G.values()))  # games really end near two thirds of LAST
  N=collections.Counter(g['s'] for g in on);w=sum((n+1 if n>1 else 2)+1 for n in N.values())*max(900,end-now)/max(spare,.1)
  return None if spare<=0 or w>1500 else min(900,max(150,w))
def key(x):  # same as pk() on the page
  x=re.sub(r' \([A-Z]+\)$','',x or '');x=unicodedata.normalize('NFKD',x).encode('ascii','ignore').decode().lower();return re.sub('[^a-z]','',re.sub(r' (jr|sr|ii|iii|iv|v)\.?$','',x))
def good(B):  # sides that beat a fair price in this pull. The page trusts one only if it was also here in the pull before.
  U={};F=collections.defaultdict(list);ip=lambda a:-a/(100-a) if a<0 else 100/(a+100)
  for b in B:
    if b['pregame_only']:continue
    for m in b['markets']:
      G=collections.defaultdict(dict)
      for o in m['outcomes']:G[f"{key(o['description'])}|{m['key']}|{o['point']:g}"][o['name']]=o
      for k,x in G.items():
        if b['key']=='underdog':U[k]=x
        elif len(x)==2:
          u,v=ip(x['Over']['price']),ip(x['Under']['price'])
          if 1<=u+v<1.2:F[k].append(u/(u+v))
  out=[]
  for k,x in U.items():
    if len(F[k])<3:continue
    f=st.median(F[k]);out+=[k+'|'+s for s,n,q in(('o','Over',f),('u','Under',1-f)) if q*((x.get(n) or {}).get('payout_multiplier') or 0)/.5373>=1]
  return out
def publish(L,bz=None):
  shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT);now=stamp(time.time())
  json.dump(dict(lock(gzip.compress(json.dumps(dict(at=now,games=L),separators=(',',':')).encode(),6)),z=1,at=now,half=sorted({g['s'] for g in L if g['half']}),bz=bz or {},stats=sum(bool(g['lines'] and g['lines'].get('has')) for g in L)),open(OUT+'/live.json','w'))
  url=os.environ.get('LIVE_PUSH')
  if not url:return
  g=lambda *a:subprocess.run(['git','-C',OUT,'-c','user.name=board','-c','user.email=board@users.noreply.github.com',*a],check=True,capture_output=True,timeout=90)
  try:g('init','-q','-b','live');g('add','live.json');g('commit','-qm','Live lines');g('push','-qf',url,'live')
  except Exception as e:print('could not publish this time:',type(e).__name__)   # never print the address, it holds a token
# Halftime alerts, NFL only (Dec 26, 2026, owner's ask). Games that kick off within half an hour of each other share two buzzes at most: the first one to reach the half, then the rest together.
WAS=os.environ.get('LIVE_WAS','/tmp/was/live.json');KEYFILE=os.environ.get('ALERT_KEY','/tmp/a/alerts.json')
def score(g,s):
  a,h=int(s['a']),int(s['h']);return f"{g['a']} {a}, {g['h']} {h}" if a>h else f"{g['h']} {h}, {g['a']} {a}"
SAY=dict(player_pass_attempts=('throws',33),player_pass_completions=('completions',21),player_pass_yds=('pass yards',225),player_rush_attempts=('carries',14),player_rush_yds=('rush yards',60),player_rush_reception_yds=('rush + receiving yards',75),player_receptions=('catches',5),player_reception_yds=('receiving yards',55))  # words and a normal full game (GAME in index.html)
def picks(g,s,L):  # overs close to hitting at a decent price, closest first: (how much of a normal game he still needs, name, words). 3+ sportsbooks, 45 to 75%, he has some already, and a price over fair must have held for two checks. Live picks are not tested, so the words only say what he needs
  U={};F=collections.defaultdict(list);ip=lambda a:-a/(100-a) if a<0 else 100/(a+100);out=[]
  if not L or time.time()-datetime.fromisoformat(L['at'].replace('Z','+00:00')).timestamp()>240:return []
  for b in L['bookmakers']:
    if b['pregame_only']:continue
    for m in b['markets']:
      if m['key'] not in SAY:continue
      G=collections.defaultdict(dict)
      for o in m['outcomes']:G[(key(o['description']),m['key'],o['point'])][o['name']]=o
      for k,x in G.items():
        if b['key']=='underdog':U[k]=x
        elif len(x)==2:
          u,v=ip(x['Over']['price']),ip(x['Under']['price'])
          if 1<=u+v<1.2:F[k].append(u/(u+v))
  has=L.get('has') or {}
  for (p,mk,l),x in U.items():
    o=x.get('Over');n=has.get(f'{p}|{mk}',0)
    if not o or len(F[(p,mk,l)])<3 or not 0<n<=l:continue
    f=st.median(F[(p,mk,l)]);v=f*(o.get('payout_multiplier') or 0)/.5373
    if not .45<=f<=.75 or v<.9 or v>=1 and f'{p}|{mk}|{l:g}|o' not in L['prev']:continue
    k=int(l)+1-int(n);many,full=SAY[mk];who=re.sub(r' (Jr|Sr|II|III|IV)[.]?$','',o['description'])
    out.append((k/full,who,f"{who} over {l:g} {many}, needs {k} more (estimated chance {f:.0%})"))
  got=set();return [x for x in sorted(out) if not (x[1] in got or got.add(x[1]))]
def note(L,state,more,lines,first=False):  # title, words and link for the games in L
  P=sorted(x for g in L for x in picks(g,state[g['id']],lines.get(g['id'])))[:2];tip=' Close to hitting: '+'; '.join(x[2] for x in P)+'.' if P else ''
  if len(L)>1:return f"{len(L)} {'' if first else 'more '}games at the half",'; '.join(score(g,state[g['id']]) for g in L)+'.'+(f" {more} more {'is' if more==1 else 'are'} close behind." if more else '')+tip,'./?go=half&s=nfl'
  g=L[0];s=state[g['id']];m=int(s['h'])-int(s['a']);t=g['a'] if m>0 else g['h']
  return 'Halftime: '+score(g,s),('All tied up.' if not m else f"The {t} are down {abs(m)}. Teams in that spot throw more about {'7 times in 10' if abs(m)>=14 else '2 times in 3'}." if abs(m)>=7 else "Still close, so no strong lean.")+(tip or ' Tap for the write-up.'),f"./?go=half&s=nfl&g={g['id']}"
def halves(G,state,BZ,now,lines={}):  # what to send now. BZ: ids already told, plus when each waiting game got there
  out=[];per=lambda g:state.get(g['id'],{}).get('per','').lower();at=lambda g:'halftime' in per(g);past=lambda g:at(g) or per(g)[:2] in('q3','q4','ot') or state.get(g['id'],{}).get('st')=='final'
  F=sorted((g for g in G.values() if g['s']=='nfl'),key=lambda g:g['t'])
  for g in F:
    if not at(g) or g['id'] in BZ['told'] or state[g['id']]['a'] is None or state[g['id']]['h'] is None:continue
    W=[x for x in F if abs(x['t']-g['t'])<=1800];told=[x for x in W if x['id'] in BZ['told']]
    if not told:
      L=[x for x in W if at(x) and state[x['id']]['a'] is not None]
      for x in L:BZ['told'].add(x['id']);BZ['n'][x['id']]=1
      out.append(note(L,state,0,lines,True));continue
    BZ['since'].setdefault(g['id'],now)
    if any(BZ['n'].get(x['id'])==2 for x in told):BZ['told'].add(g['id']);continue  # this group had its two
    L=[x for x in W if at(x) and x['id'] not in BZ['told'] and state[x['id']]['a'] is not None];left=[x for x in W if not past(x)]
    if left and now-min(BZ['since'].get(x['id'],now) for x in L)<360:continue  # wait for the rest, 6 minutes at most
    for x in L:BZ['told'].add(x['id']);BZ['n'][x['id']]=2
    out.append(note(L,state,len(left),lines))
  return out
def buzz(M):
  if not os.path.exists(KEYFILE):return
  try:
    import alerts
    for t,b,u in M:alerts.send(KEYFILE,t,b,'half'+str(int(time.time())),u,900)
  except Exception as e:print('Halftime alert not sent:',type(e).__name__)
def main():
  G=schedule();got=time.time();BZ=dict(told=set(),n={},since={})
  try:BZ['n']=dict(json.load(open(WAS)).get('bz') or {});BZ['told']=set(BZ['n'])  # a new watcher must not repeat what the last one sent
  except Exception:pass
  seen={};pulls=0;state={};lines={};over=set();pulled={}
  while time.time()<STOP:
    now=time.time()
    if now-got>3600:G=schedule() or G;got=now
    on=[g for g in G.values() if g['id'] not in over and g['t']<=now<g['t']+LAST[g['s']]*60];nxt=min((g['t']-now for g in G.values() if g['t']>now),default=1e9)
    if not on:
      if nxt>SOON:break
      time.sleep(min(nxt+60,600) if TICK>1 else TICK);continue
    left=LEFT[0]
    if left is not None and left<40:print('Low on free requests, stopping for now.');break
    wait=pace(on,G,left,now,LEFT[1]);change=False
    inhalf=lambda g:HALF[g['s']][0]*60<now-g['t']<HALF[g['s']][1]*60
    for sp in {g['s'] for g in on}:
      if now-seen.get(sp,0)<(110 if any(g['s']==sp and inhalf(g) for g in on) else (wait or 900)-15):continue
      seen[sp]=now
      for x in api(f'/sports/{KEYOF[sp]}/scores',ok404=True,days_from=1) or []:
        i=str(x.get('id'))
        if i not in G:continue
        s=dict(st=x.get('status') or '',per=str(x.get('period') or ''),ck=str(x.get('clock') or ''),a=x.get('away_score'),h=x.get('home_score'))
        if s!=state.get(i):state[i]=s;change=True
        if s['st']=='final':over.add(i)
    on=[g for g in on if g['id'] not in over];athalf=lambda g:'halftime' in state.get(g['id'],{}).get('per','').lower();rich=left is not None and left>RICH;due=[]
    for g in on:
      gap=(80 if rich else 110) if athalf(g) else 180 if not state and inhalf(g) else wait
      if gap is not None and now-pulled.get(g['id'],0)>=gap:due.append(g)
    if rich:due=[g for g in on if any(x['s']==g['s'] for x in due)]  # one odds request brings every game, so refresh them all together
    if due:
      t0=time.time();fresh={}
      for sp in {g['s'] for g in due}:  # trim right away, while the prices are new: with six games on, waiting for each box score made the last ones too old to use
        D=[g for g in due if g['s']==sp];B_={}
        if sum(g['s']==sp for g in on)>1:B_={str(x.get('id')):x for x in api(f'/sports/{KEYOF[sp]}/odds',ok404=True,markets=MK[sp],bookmakers=BOOKS) or []}
        for g in D:
          pulled[g['id']]=now;d=B_.get(g['id'])
          if not d or not d.get('bookmakers'):d=api(f"/sports/{KEYOF[sp]}/events/{g['id']}/odds",ok404=True,markets=MK[sp],bookmakers=BOOKS)
          if d and d.get('bookmakers'):fresh[g['id']]=(g,trim(d),stamp(time.time()))
      with ThreadPoolExecutor(4) as X:has=dict(zip(fresh,X.map(sofar,[v[0] for v in fresh.values()])))
      for i,(g,B,at) in fresh.items():was=lines.get(i);lines[i]=dict(at=at,bookmakers=B,good=good(B),prev=was['good'] if was else [],has=has[i]);change=True;pulls+=1
      print(f'{len(fresh)} games in {time.time()-t0:.0f} seconds')
    M=halves(G,state,BZ,now,lines)
    if change or M:publish([dict(s=g['s'],id=g['id'],n=g['n'],a=g['a'],h=g['h'],t=stamp(g['t']),st=state.get(g['id'],{}),half='halftime' in state.get(g['id'],{}).get('per','').lower(),every=round((110 if 'halftime' in state.get(g['id'],{}).get('per','').lower() else wait or 900)/60),lines=lines.get(g['id'])) for g in on],{k:v for k,v in BZ['n'].items() if k in G})
    if M:buzz(M)
    time.sleep(TICK)
  print('Done. Line pulls:',pulls,'| games seen:',len(pulled))
if __name__=='__main__':main()
