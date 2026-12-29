"""SHADOW BOARD (his ask, Dec 29, 2026). Runs next to the live app and never writes to it: it reads the published board and the `history` branch, and saves only to the `shadowlog` branch, locked.
python shadow.py watch            follow today's games: lock both boards before the first kickoff, note alert and closing chances
python shadow.py grade            settle finished days from the live app's own results
python shadow.py report           side by side, totals only (safe for a public log)
python shadow.py replay DATE      the optimizer on a finished day's last saved prices, saves nothing
python shadow.py quote DATE N X   what Underdog showed (X) for shadow slip N, before any boost
python shadow.py probe [close]     checks every connection
python shadow.py payouts          the payout table and Rescue rules in use"""
import sys,os,io,re,csv,json,time,zipfile,itertools,collections,random,subprocess,statistics as st,urllib.request,shutil
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
ET=ZoneInfo('America/New_York');HERE=os.path.dirname(os.path.abspath(__file__));BOARD=os.environ.get('BOARD_URL','https://schuett55.github.io/prop-board/board.json');NV='https://github.com/nflverse/nflverse-data/releases/download/'
# --- payouts: help.underdogsports.com 13780101, read Dec 29, 2026. (all hit, one miss)
STD={2:3.5,3:6.5,4:12,5:20};FLEX={3:(3.25,1.09),4:(6,1.4),5:(10,2.5)};BE=.5373
CAP=2;SIZES=(3,4);PER=2;POOL=22;HI=1.951;STALE=2700;CUT=.98
FRESH=20*60;ODD=.15;SCORE='risk';SIDES='u';LMAX=None  # Core needs a board under 20 minutes old. A leg 15%+ better than its price is held out as a likely old or wrong line. SCORE: ev = most total EV, risk = EV for each unit of swing. LMAX: longest play lines allowed in the pool
TSV=lambda s:datetime.fromisoformat(s.replace('Z','+00:00')).timestamp();iso=lambda t:datetime.fromtimestamp(t,timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ');day=lambda t:datetime.fromtimestamp(t,ET).strftime('%Y-%m-%d')
who=lambda l:l.get('pid') or l['p'];lid=lambda l:(who(l),l['mk'],float(l['l']),l['s'])
def prod(v):
  o=1
  for x in v:o*=x
  return o
def quoted(L):return STD[len(L)]*prod(l['x'] for l in L) if len(L) in STD and all(l.get('x') for l in L) else None  # None when any price is missing: never a guess. what the feed's own multipliers come to. No legs share a game here, and those have paid in full (5 of 5 slips so far)
def ev(L,pay=None):
  q=pay or quoted(L);return None if q is None else prod(l['f'] for l in L)*q-1
def risk(L):  # EV for each unit of swing, so a 4 leg does not win just because its payout is bigger
  p=prod(l['f'] for l in L);q=quoted(L);return (p*q-1)/(q*(p*(1-p))**.5)
def rescue(l,flex=False):  # why Underdog's Rescue would NOT cover this leg, '' = it can (help article 16910268)
  if l['s']!='o':return 'under'
  if '@' in l['mk']:return 'quarter or half line'
  if re.search('kick|field_goal|extra_point|tackle|sack|_def|interceptions_def',l['mk']):return 'kicker or defense'
  if l.get('tm') or l['mk'] in('h2h','spreads','totals'):return 'team pick'
  return ''
# --- reading the live app, read only
def getboard():
  from common import unlock
  o=json.loads(urllib.request.urlopen(urllib.request.Request(BOARD+'?t='+str(int(time.time())),headers={'User-Agent':'shadow'}),timeout=60).read());return TSV(o['at']),json.loads(unlock(o))
def git(*a,ok=True,**k):return subprocess.run(['git','-C',HERE,*a],check=ok,capture_output=True,**k).stdout
def gethist():
  from common import unlock
  git('fetch','-q','--depth','1','origin','history');z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(git('show','FETCH_HEAD:history.json')))))
  return json.loads(z.read('log/slips.json')),[r for n in z.namelist() if n.startswith('log/lines-') for r in csv.DictReader(io.StringIO(z.read(n).decode())) if r['sport']=='nfl']
num=lambda v:float(v) if v not in('',None) else None
def table(rows,LG):  # the board's rows with the id and bet type the page never gets, matched on the saved lines
  ix=collections.defaultdict(list)
  for r in LG:
    try:ix[r['date'],r['player'],float(r['line'])].append((round(float(r['fair']),3),num(r['om']),num(r['um']),r['market'],r['pid']))
    except ValueError:pass
  def hit(r):return [c for c in ix.get((r['d'],r['p'],float(r['l'])),()) if abs(c[0]-r['f'])<.0011 and (c[1] or 0)==(r['om'] or 0) and (c[2] or 0)==(r['um'] or 0)]
  V=collections.defaultdict(collections.Counter)
  for r in rows:
    h=hit(r)
    if len({c[3] for c in h})==1:V[r['m']][h[0][3]]+=1
  LB={m:c.most_common(1)[0][0] for m,c in V.items()};o=[];miss=0
  for r in rows:
    h=[c for c in ix.get((r['d'],r['p'],float(r['l'])),()) if c[3]==LB.get(r['m'])]
    if not h:miss+=1;continue
    o.append(dict(r,mk=h[0][3],pid=h[0][4]))
  return o,miss
def fromlines(LG,d):  # replay: the last saved numbers of a finished day, in the same shape
  o=[]
  for r in LG:
    try:
      if r['date']==d and r['line'] and r['fair']:o.append(dict(p=r['player'],pid=r['pid'],t=r['team'],g=r['game'],d=d,m=r['market'],mk=r['market'],l=float(r['line']),f=float(r['fair']),n=float(r['books'] or 0),om=num(r['om']),um=num(r['um']),tp=num(r.get('tp') or ''),tm=1 if r['market'] in('h2h','spreads','totals') else 0,td=1 if 'td' in r['market'] and 'pass' not in r['market'] else 0,gdp=r.get('gdp') or ''))
    except ValueError:pass
  return o
def legs(rows,d):  # both sides of every line, no filter yet
  o=[]
  for r in rows:
    if r['d']!=d:continue
    for s,k in(('o','om'),('u','um')):
      if r.get(k):o.append(dict(p=r['p'],pid=r['pid'],t=r['t'],g=r['g'],m=r['m'],mk=r['mk'],l=float(r['l']),s=s,x=r[k],f=round(r['f'] if s=='o' else 1-r['f'],4),n=r['n'],gdp=r.get('gdp')==s,gds=bool(r.get('gds')),gdm=bool(r.get('gdm')),**({'tm':1} if r.get('tm') else {}),**{a:1 for a in('q','z','wx','tp','td') if r.get(a)}))
  return o
worth=lambda l:l['f']*l['x']/BE if l.get('x') else 0
LONG={'player_longest_completion','player_rush_longest','player_reception_longest'}
RANK={'held':0}  # held first. Newly good and "no early look" count the same, or afternoon games would lose every tie to noon games
def mark(L,early=None):  # early: worth of every leg about 75 minutes out, {} when that look never came. good = worth .97+
  for l in L:
    if '@' not in l['mk'] and not l.get('tm') and not l.get('td') and l['n']>=3 and worth(l)-1>=ODD:l['odd']=1
    e=(early or {}).get(l['g'])
    a=None if e is None else e.get('|'.join(map(str,lid(l))))  # None: no early look at that game, or this player and number were not up yet. Neither says anything, so no label
    if a is not None:
      b=worth(l);l['held']='held' if a>=.97 and b>=.97 else 'faded' if a>=.97 else 'new' if b>=.97 else ''
  return L
def core(l):  # who may be on a Core slip: the live app's own safety rules, then the exact EV gate decides on the slip
  return bool(l.get('x')) and l['n']>=3 and not l.get('odd') and l.get('held')!='faded' and '@' not in l['mk'] and not any(l.get(k) for k in('q','z','td','tm')) and 'interceptions' not in l['mk'] and l['x']*1.87<=HI and not(l['s']=='o' and (l.get('wx') or l.get('tp'))) and not(l['s']=='u' and l['l']<1)
def optimize(L,gate=True,taken=None,sizes=None,sides=None):
  """The whole board in one go: up to PER slips of each size, every leg from a different game, nobody on more than CAP slips, no two slips sharing two legs, and the most total EV. gate=True keeps only slips where product(chance) x multiplier - 1 > 0."""
  SZ=sizes or SIZES
  import numpy as np
  from scipy.optimize import milp,LinearConstraint,Bounds
  from scipy.sparse import lil_matrix
  taken=taken or {};best={}
  for l in sorted((l for l in L if core(l) and l['s'] in (sides or SIDES) and taken.get(who(l),0)<CAP),key=lambda l:(-worth(l),-l['f'],str(lid(l)))):best.setdefault(who(l),l)
  P=[];nl=0
  for l in sorted(best.values(),key=lambda l:(-round(worth(l),2),RANK.get(l.get('held'),1),-worth(l),str(lid(l)))):  # about the same worth: the one that held its price goes first
    if l['mk'] in LONG:
      if LMAX is not None and nl>=LMAX:continue
      nl+=1
    P.append(l)
    if len(P)==POOL:break
  C=[(c,ev([P[i] for i in c])) for z in SZ for c in itertools.combinations(range(len(P)),z) if len({P[i]['g'] for i in c})==z]
  if gate:C=[x for x in C if x[1]>0]
  if not C:return [],P
  pairs={p:i for i,p in enumerate(sorted({p for c,_ in C for p in itertools.combinations(c,2)}))};nP,nS=len(P),len(SZ);M=lil_matrix((nP+nS+len(pairs),len(C)));ub=[CAP-taken.get(who(l),0) for l in P]+[PER]*nS+[1]*len(pairs)
  for j,(c,_) in enumerate(C):
    for i in c:M[i,j]=1
    M[nP+SZ.index(len(c)),j]=1
    for p in itertools.combinations(c,2):M[nP+nS+pairs[p],j]=1
  sc=[risk([P[i] for i in c]) if SCORE=='risk' else e for c,e in C]
  r=milp(-np.array([v+(0 if gate else 100) for v in sc]),constraints=LinearConstraint(M.tocsr(),-np.inf,ub),integrality=np.ones(len(C)),bounds=Bounds(0,1),options=dict(time_limit=60))
  if r.x is None:return [],P
  return [[P[i] for i in c] for (c,_),v in sorted(zip(C,r.x),key=lambda z:(len(z[0][0]),-z[0][1])) if v>.5],P
def swapin(old,sl,L,cnt):  # the same kind of leg from someone under the limit: side, full game or early, touchdown or not, about the same chance
  me={who(q) for q in sl if q is not old};tm={q['t'] for q in sl if q is not old};td=lambda q:'td' in q['mk'];c=[l for l in L if who(l) not in me and who(l)!=who(old) and cnt[who(l)]<CAP and l['s']==old['s'] and ('@' in l['mk'])==('@' in old['mk']) and td(l)==td(old) and abs(l['f']-old['f'])<=.04 and l['t'] not in tm and l['n']>=3 and not any(l.get(k) for k in('q','z','tm','wx','tp'))]
  return max(c,key=lambda l:(worth(l),l['f'],str(lid(l))),default=None)
SHELF={103:'Price + Hot',104:'Price + Hot',105:'Price + Hot',9:'Hail Mary',94:'Hail Mary',95:'Hail Mary',203:'Game + Players',204:'Game + Players',205:'Game + Players',3:'Best',4:'Best',5:'Best'}
def slipof(kind,L,**k):
  q=quoted(L);return dict(kind=kind,legs=[dict(l,rescue=rescue(l)) for l in L],base=STD.get(len(L)),quoted=round(q,3) if q else None,shown=None,prob=round(prod(l['f'] for l in L),4),ev=round(ev(L,q),4) if q else None,**k)
def build(L,live):  # the three shelves, Core first
  C,P=optimize(L);cnt=collections.Counter(who(l) for s in C for l in s);out=[slipof('Core',s) for s in C]
  N,_=optimize(L,gate=False);out+=[slipof('Core, no gate',s,study=1) for s in N];out+=[slipof('Core with 2 legs too',s,study=1) for s in optimize(L,sizes=(2,3,4))[0]];out+=[slipof('Core, overs too',s,study=1) for s in optimize(L,sides='ou')[0]]  # never a suggestion, only there so the gate itself can be judged
  for s in live:
    k=SHELF.get(s['size'])
    if k in(None,'Best'):continue
    S=[dict(l) for l in s['legs']];sw=0;ok=True
    for l in list(S):
      if l.get('say') and 'td' not in l['mk'] or l['mk'] in('h2h','spreads','totals') or cnt[who(l)]<CAP:continue
      n=swapin(l,S,L,cnt)
      if not n:ok=False;break
      S[[i for i,q in enumerate(S) if q is l][0]]=dict(n);sw+=1
    if ok:
      for l in S:
        if l['mk'] not in('h2h','spreads','totals'):cnt[who(l)]+=1
      out.append(slipof(k,S,swaps=sw))
  return out,dict(pool=len(P),over1=sum(worth(l)>1 for l in L if core(l) and l['s'] in SIDES),over97=sum(worth(l)>=.97 for l in L if core(l) and l['s'] in SIDES),legs=sum(core(l) and l['s'] in SIDES for l in L),longest=sum(l['mk'] in LONG for l in P),held=sum(l.get('held')=='held' for l in P),new=sum(l.get('held')=='new' for l in P),faded_out=sum(l.get('held')=='faded' for l in L),odd_out=sum(bool(l.get('odd')) for l in L),no_price=sum(not l.get('x') for l in L),games=len({l['g'] for l in L if core(l)}))
# --- playing time and role, last 3 games against the ones before
def roles(ids,season,date):
  import pandas as pd
  o={}
  try:
    g=pd.read_csv(NV+'schedules/games.csv',low_memory=False);wk=int(g[(g.season==season)&(g.gameday>=date)].week.min());s=pd.read_parquet(NV+f'snap_counts/snap_counts_{season}.parquet');u=pd.read_parquet(NV+f'stats_player/stats_player_week_{season}.parquet');pl=pd.read_parquet(NV+'players/players.parquet');P={r.gsis_id:r.pfr_id for r in pl.itertuples() if r.gsis_id and r.pfr_id}
    dl=lambda v:round(st.mean(v[-3:])-st.mean(v[:-3]),3) if len(v)>=5 else None
    for i in ids:
      a=s[(s.pfr_player_id==P.get(i))&(s.week<wk)&(s.offense_snaps>0)].sort_values('week').offense_pct.tolist();b=u[(u.player_id==i)&(u.week<wk)].sort_values('week');f=lambda c:b[c].fillna(0).astype(float).tolist()
      if len(b):o[i]=dict(snap3=dl(a),tgt3=dl(f('targets')),car3=dl(f('carries')),att3=dl(f('attempts')),games=len(b))
  except Exception as e:print('LK roles not added:',type(e).__name__)
  return o
# --- our own branch
F=os.path.join(HERE,'shadowlog.json')
def load():
  from common import unlock
  if os.environ.get('SHADOW_LOCAL'):return json.load(open(F)) if os.path.exists(F) else {}
  if not git('ls-remote','origin','refs/heads/shadowlog').strip():return {}
  git('fetch','-q','--depth','1','origin','shadowlog');return json.loads(unlock(json.loads(git('show','FETCH_HEAD:shadowlog.json'))))
def save(S):
  from common import lock
  if os.environ.get('SHADOW_LOCAL'):json.dump(S,open(F,'w'));return
  d='/tmp/shadowlog';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);json.dump(lock(json.dumps(S,separators=(',',':')).encode()),open(d+'/shadowlog.json','w'))
  r=lambda *a:subprocess.run(['git','-C',d,*a],check=True,capture_output=True);r('init','-q','-b','shadowlog');r('config','user.name','shadow');r('config','user.email','shadow@users.noreply.github.com');r('add','-A');r('commit','-qm','Shadow log');r('push','-qf',f"https://x-access-token:{os.environ['GH_TOKEN']}@github.com/{os.environ['GITHUB_REPOSITORY']}.git",'shadowlog')
# --- the clock
def groups(G):  # kickoffs within 50 minutes share a group, like the live alert
  o=[]
  for t,k in sorted((TSV(g['t']),g['k']) for g in G):
    if o and t-o[-1]['t']<=3000:o[-1]['g'].append(k)
    else:o.append(dict(t=t,g=[k]))
  return o
def due(D,GR,now,at):  # what to do now: ('early',group,None), ('alert',group,stale), ('build',group,blocked) or ('close',group,None)
  if D.get('waiting') and GR:  # the slips of the day. Hard rule: no Core slip from a board over 20 minutes old. It waits for a fresh one until 10 minutes before the first kickoff, then goes without Core
    g=next((g for g in GR if iso(g['t'])==D['waiting']),None) or next((g for g in GR if g['t']>now),GR[-1])  # a kickoff that moved must not leave it waiting for a time that no longer exists
    if now-at<=FRESH and g['t']>now or g['t']-now<=600:return 'build',g,not(now-at<=FRESH and g['t']>now)
  for g in GR:
    k=iso(g['t']);left=g['t']-now
    if 62*60<=left<=110*60 and at>=g['t']-110*60 and D.setdefault('early_at',{}).get(k)!=iso(at):return 'early',g,None  # same window as the live app's "held its price"
    if k not in D['alert'] and 0<left<=45*60 and (at>=g['t']-45*60 and left<=40*60 or left<=24*60):return 'alert',g,now-at>STALE
    if k not in D['close'] and 0<left<=6*60:return 'close',g,None
  return None
def snap(L):return [dict(p=l['p'],pid=l['pid'],t=l['t'],g=l['g'],m=l['m'],mk=l['mk'],l=l['l'],s=l['s'],x=l['x'],f=l['f'],n=l['n'],gdp=l['gdp'],gds=l['gds'],gdm=l['gdm']) for l in L if l['gdp']]
def early_(D):  # game -> worth of each leg at the early look, only for games that had one
  return {g:e['w'] for e in D.get('early',{}).values() for g in e['g']}
def opens(LG,d):  # game total when the app first saw it
  return {r['game']:num(r.get('line0') or '') for r in LG if r['date']==d and r['market']=='totals'}
def lockday(D,L,live,now,at,date,blocked=False):
  mark(L,early_(D));D['check']=[{a:l[a] for a in('p','pid','t','g','mk','l','s','x','f')} for l in L if l.get('odd')];D['blocked']=blocked
  D['slips'],D['pool']=build([dict(l,q=1) for l in L] if blocked else L,live);D['live']=[slipof('Live '+SHELF[s['size']],s['legs'],size=s['size']) for s in live if s['size'] in SHELF];D['locked']=iso(now);D['board_at']=iso(at)
  D['role']=roles({who(l) for s in D['slips']+D['live'] for l in s['legs']},int(date[:4])-(int(date[5:7])<6),date)
def closing(names):  # one fresh look a few minutes before kickoff with the live app's own code, in a scratch folder. Nothing is published
  src=os.environ.get('LIVE_SRC') or os.path.join(HERE,'live_src')
  if not os.path.isdir(src):return None
  d='/tmp/close';shutil.rmtree(d,ignore_errors=True);shutil.copytree(src,d,ignore=shutil.ignore_patterns('.git'));os.makedirs(d+'/history',exist_ok=True);git('fetch','-q','--depth','1','origin','history');open(d+'/history/history.json','wb').write(git('show','FETCH_HEAD:history.json'))
  env={k:v for k,v in os.environ.items() if k not in('GH_TOKEN','GITHUB_TOKEN')};r=subprocess.run([sys.executable,'-c',"import sys;sys.path.insert(0,'.');import common;common.SP={'football_nfl':'nfl'};import runpy;runpy.run_path('run.py',run_name='__main__')"],cwd=d,env=env,capture_output=True,text=True,timeout=900)
  if r.returncode:print('LK closing look failed');return None
  D=json.loads(open(d+'/work/data.js').read()[13:-1].replace('<\\/','</'));LG=[r for f in os.listdir(d+'/work/log') if f.startswith('lines-') for r in csv.DictReader(open(d+'/work/log/'+f)) if r['sport']=='nfl'];rows,_=table(D['sports']['nfl']['rows'],LG)
  return {'|'.join(map(str,(who(r),r['mk']))):[r['l'],r['f'],r['om'],r['um'],r['n']] for r in rows if r['g'] in names}
def tick(S,now,look=getboard,hist=gethist,close=closing,cache={}):
  """One look. Returns seconds to sleep, or None when today is finished."""
  if now-cache.get('t',0)>240:cache['at'],cache['b']=look();cache['t']=now
  G=[g for g in cache['b']['sports'].get('nfl',{}).get('games',[]) if day(TSV(g['t']))==day(now)];date=day(now);D=S.setdefault(date,dict(alert={},close={},games={}));cache['t']=0 if D.get('waiting') and now-cache['at']>FRESH else cache['t']
  for g in G:D['games'][g['k']]=g['t']
  GR=groups([dict(k=k,t=t) for k,t in D['games'].items()]);a=due(D,GR,now,cache['at'])
  if a:
    w,g,old=a;k=iso(g['t'])
    if w=='early':
      SL,LG=hist();rows,_=table(cache['b']['sports']['nfl']['rows'],LG);E=D.setdefault('early',{}).setdefault(k,dict(g=g['g'],w={}));D['early_at'][k]=iso(cache['at'])
      for l in legs(rows,date):
        if l['g'] in g['g'] and '@' not in l['mk'] and not l.get('tm') and not l.get('td'):i='|'.join(map(str,lid(l)));E['w'][i]=round(max(worth(l),E['w'].get(i,0)),4)
      print('LK early look',k,'legs',len(E['w']),'worth .97+',sum(v>=.97 for v in E['w'].values()),'board age s',round(now-cache['at']));save(S);return 5
    if w=='build':
      D['tries']=D.get('tries',0)+1
      if D['tries']>3:D.update(slips=[],live=[],check=[],pool={},blocked=True,failed=True);D.pop('waiting');print('LK slips could not be made today, the rest of the log carries on');save(S);return 5
      SL,LG=hist();rows,miss=table(cache['b']['sports']['nfl']['rows'],LG);live=[s for s in SL if s['sport']=='nfl' and s['date']==date]
      lockday(D,legs(rows,date),live,now,cache['at'],date,old);D['tot']={x['g']:dict(open=opens(LG,date).get(x['g']),lock=float(x['l'])) for x in rows if x['mk']=='totals' and x['d']==date};D.pop('waiting')
      print('LK slips made',date,'games',len(D['games']),'board age s',round(now-cache['at']),'CORE BLOCKED, board too old' if old else 'fresh','| core',sum(s['kind']=='Core' for s in D['slips']),'too few games for Core' if len(D['games'])<min(SIZES) else '','shelves',dict(collections.Counter(s['kind'] for s in D['slips'])),D['pool'],'odd lines held out',len(D['check']),'rows not matched',miss);save(S);return 5
    if w=='alert':
      SL,LG=hist();rows,miss=table(cache['b']['sports']['nfl']['rows'],LG);L=legs(rows,date)
      if 'slips' not in D and not D.get('waiting'):D['waiting']=k  # the build step right after this one makes them
      A={'|'.join(map(str,lid(l))):l['f'] for l in L if l['g'] in g['g']};D['alert'][k]=dict(at=iso(now),board_at=iso(cache['at']),age=round(now-cache['at']),stale=bool(old),picks=snap([l for l in L if l['g'] in g['g']]),f=A);print('LK alert look',k,'legs',len(A),'alert picks',len(D['alert'][k]['picks']),'board age s',round(now-cache['at']),'fallback',bool(old))
    else:c=close(set(g['g']));D['close'][k]=c or {};print('LK closing look',k,'lines',len(c or {}))
    save(S);return 5
  left=[g['t'] for g in GR if iso(g['t']) not in D['close'] and g['t']>now]
  return 30 if D.get('waiting') else min(60,max(20,(min(left)-now)/30)) if left else None
# --- settle and compare
def settle(S,LG):
  n=0
  for d,D in S.items():
    if 'slips' not in D or d>=day(time.time()) and not os.environ.get('SHADOW_LOCAL'):continue
    R={(r['pid'] or r['player'],r['market']):r['res'] for r in LG if r['date']==d};C={k:v for c in D['close'].values() for k,v in c.items()};A={k:v for a in D['alert'].values() for k,v in a['f'].items()};old={g for k,a in D['alert'].items() if a['stale'] for g in D['games'] if abs(TSV(D['games'][g])-TSV(k))<=3000}
    T={g:dict(v,close=(C.get(g.split('@')[-1]+'|totals') or [None])[0]) for g,v in (D.get('tot') or {}).items()}
    def leg(l):
      v=R.get((who(l),l['mk']));l['res']='' if v in(None,'') else 'void' if v=='void' else 'push' if float(v)==float(l['l']) else 'won' if (float(v)>float(l['l']))==(l['s']=='o') else 'lost'
      l['p_alert']=A.get('|'.join(map(str,lid(l))));c=C.get(f"{who(l)}|{l['mk']}");l['p_close']=None if not c or c[0]!=float(l['l']) else round(c[1] if l['s']=='o' else 1-c[1],4);l['l_close']=c[0] if c else None;l['stale']=l.get('g') in old;t=T.get(l.get('g'));l['total']=t;e=t and (t['close'] if t['close'] is not None else t['lock']);l['tot_move']=None if not t or t['open'] is None or e is None else round(e-t['open'],1);l.update({k:v for k,v in (D.get('role') or {}).get(who(l),{}).items()})
    for s in D['slips']+D['live']:
      for l in s['legs']:leg(l)
      v=[l['res'] for l in s['legs']];s['res']='lost' if 'lost' in v else '' if '' in v else 'void' if all(x in('void','push') for x in v) else 'won'
      k=[l for l in s['legs'] if l['res']=='won'];s['ret']=0 if s['res']=='lost' else None if not s['res'] else 1 if s['res']=='void' else (s['shown'] or s['quoted']) if len(k)==len(s['legs']) else (quoted(k) if len(k) in STD else 1)
      n+=bool(s['res'])
    for a in D['alert'].values():
      for l in a['picks']:leg(l)
    for l in D.get('check',[]):leg(l)
  return n
def swing(q,N=20000):  # what these slips would do over and over at the books' chances; one leg lands the same way on every slip it is on
  rnd=random.Random(5);K={};Q=[]
  for d,s in q:
    ks=[(d,)+lid(l) for l in s['legs']];
    if not(s['shown'] or s['quoted']):continue
    K.update({k:l['f'] for k,l in zip(ks,s['legs'])});Q.append((ks,(s['shown'] or s['quoted'])))
  o=[]
  for _ in range(N):
    y={k for k,f in K.items() if rnd.random()<f};o.append(sum(2*p*all(k in y for k in ks)-2 for ks,p in Q))
  return st.mean(o),st.pstdev(o),sum(x==-2*len(Q) for x in o)/N
def line(n,q):
  if not q:return print(f'LK {n}: no slips')
  g=[(d,s) for d,s in q if s.get('res') in('won','lost')];mx=max((v for v in collections.Counter((d,who(l)) for d,s in q for l in s['legs'] if l['mk'] not in('h2h','spreads','totals')).values()),default=0);m,sd,z=swing(q);L=[l for _,s in g for l in s['legs'] if l['res'] in('won','lost')]
  print(f"LK {n}: slips {len(q)}, graded {len(g)}, won {sum(s['res']=='won' for _,s in g)}, expected {sum(s['prob'] for _,s in g):.2f}, money at $2 {sum(2*s['ret']-2 for _,s in g if s['ret'] is not None):+.2f} | legs hit {100*st.mean(l['res']=='won' for l in L) if L else 0:.1f} said {100*st.mean(l['f'] for l in L) if L else 0:.1f} | average EV {100*st.mean(s['ev'] or 0 for _,s in q):+.1f}% | most slips one player is on {mx} | usual result {m:+.1f}, swing {sd:.1f}, nothing wins {100*z:.0f}%")
def report(S):
  D={d:v for d,v in S.items() if 'slips' in v};print('LK days',{d:dict(pool=v['pool'],alerts=len(v['alert']),fallback=sum(a['stale'] for a in v['alert'].values()),closing=sum(bool(c) for c in v['close'].values())) for d,v in D.items()})
  print('LK == LIVE');A=[(d,s) for d,v in D.items() for s in v['live']];[line(n,[x for x in A if c(x[1])]) for n,c in(('all main slips',lambda s:True),('Best 3, 4, 5',lambda s:s['kind']=='Live Best'),('Price + Hot',lambda s:s['kind']=='Live Price + Hot'),('Hail Mary',lambda s:s['kind']=='Live Hail Mary'),('Game + Players',lambda s:s['kind']=='Live Game + Players'))]
  print('LK == SHADOW');B=[(d,s) for d,v in D.items() for s in v['slips']];line('Core',[x for x in B if x[1]['kind']=='Core']);[line(f'Core {z} legs',[x for x in B if x[1]['kind']=='Core' and len(x[1]['legs'])==z]) for z in SIZES];line('Core without the EV gate (study only)',[x for x in B if x[1]['kind']=='Core, no gate']);line('Core if 2 legs were let in (study only)',[x for x in B if x[1]['kind']=='Core with 2 legs too']);line('Core with overs let in (study only)',[x for x in B if x[1]['kind']=='Core, overs too']);[line(k,[x for x in B if x[1]['kind']==k]) for k in('Price + Hot','Hail Mary','Game + Players')];line('everything it would suggest',[x for x in B if not x[1].get('study')])
  c=[s for _,s in A+B if s.get('shown')];print('LK PAYOUTS seen',len(c),'cut',sum(s['shown']<CUT*s['quoted'] for s in c),'| legs Rescue cannot cover, Core',dict(collections.Counter(l['rescue'] or 'can be covered' for _,s in B if s['kind']=='Core' for l in s['legs'])),'live',dict(collections.Counter(l['rescue'] or 'can be covered' for _,s in A for l in s['legs'])))
  def clv(n,L):
    L=list({(d,)+lid(l):l for d,l in L}.values());c=[l for l in L if l.get('p_alert') is not None and l.get('p_close') is not None];g=[l for l in L if l.get('res') in('won','lost')]
    print(f"LK CLV {n}: legs {len(L)}, both chances {len(c)}, moved our way {100*st.mean(l['p_close']>l['p_alert'] for l in c) if c else 0:.0f}%, average {100*st.mean(l['p_close']-l['p_alert'] for l in c) if c else 0:+.2f} points, number changed {sum(l.get('l_close') not in(None,float(l['l'])) for l in L)}, fallback {sum(bool(l.get('stale')) for l in L)}, hit {100*st.mean(l['res']=='won' for l in g) if g else 0:.1f} of {len(g)}, snaps up lately {sum((l.get('snap3') or 0)>=.05 for l in L)}, down {sum((l.get('snap3') or 0)<=-.05 for l in L)}")
  guards(S);totals(S);clv('Core legs',[(d,l) for d,s in B if s['kind']=='Core' for l in s['legs']]);clv('live main slip legs',[(d,l) for d,s in A for l in s['legs']]);clv('live alert picks',[(d,l) for d,v in D.items() for a in v['alert'].values() for l in a['picks']])
def guards(S):
  D={d:v for d,v in S.items() if 'slips' in v};L=[l for v in D.values() for s in v['slips'] if s['kind']=='Core' for l in s['legs']];O=[l for v in D.values() for l in v.get('check',[])];g=[l for l in O if l.get('res') in('won','lost')]
  print('LK GUARDS: days Core was blocked for an old board',sum(bool(v.get('blocked')) for v in D.values()),'| Core legs by early look',dict(collections.Counter(l.get('held') or 'no early look' for l in L)),'| odd lines held out',len(O),f"hit {sum(l['res']=='won' for l in g)} of {len(g)}")
def totals(S):  # a tag to look back on, it never touches a pick
  L={}
  for d,v in S.items():
    if 'slips' in v:
      for s in v['slips']:
        if s['kind'] in('Core','Core, overs too'):
          for l in s['legs']:L[(d,)+lid(l)]=(l,s['kind']=='Core' or L.get((d,)+lid(l),(0,0))[1])
  for n,c in(('Core legs',lambda k:k),('study legs, overs too',lambda k:True)):
    for w,m in(('total up 1+',lambda t:t>=1),('about the same',lambda t:-1<t<1),('total down 1+',lambda t:t<=-1)):
      for sd,sn in(('u','unders'),('o','overs')):
        q=[l for l,k in L.values() if c(k) and l['s']==sd and l.get('tot_move') is not None and m(l['tot_move'])];g=[l for l in q if l.get('res') in('won','lost')]
        if q:print(f"LK GAME TOTAL {n}, {w}, {sn}: {len(q)}, hit {sum(l['res']=='won' for l in g)} of {len(g)}, said {100*st.mean(l['f'] for l in q):.1f}")
  print('LK GAME TOTAL not known for',sum(l.get('tot_move') is None for l,_ in L.values()),'of',len(L),'legs')
def main(a):
  w=a[0] if a else 'report'
  if w=='payouts':
    print('LK Standard',STD,'Flex',FLEX,'| break-even a leg',{z:round((1/p)**(1/z),4) for z,p in STD.items()});return
  if w=='replay':
    SL,LG=gethist();L=legs(fromlines(LG,a[1]),a[1]);live=[s for s in SL if s['sport']=='nfl' and s['date']==a[1]];D=dict(alert={},close={},games={});D['slips'],D['pool']=build(L,live);D['live']=[slipof('Live '+SHELF[s['size']],s['legs'],size=s['size']) for s in live if s['size'] in SHELF];settle({a[1]:D},LG);report({a[1]:D});return
  S=load()
  if w=='probe':  # does every connection work? Saves a time stamp in our own branch, nothing else
    at,B=getboard();SL,LG=gethist();rows=B['sports'].get('nfl',{}).get('rows',[]);t,m=table(rows,LG);print('LK probe: board age min',round((time.time()-at)/60),'games',len(B['sports'].get('nfl',{}).get('games',[])),'rows',len(rows),'matched',len(t),'missed',m,'saved lines',len(LG),'slips',len(SL))
    if len(a)>1:c=closing({g['k'] for g in B['sports']['nfl']['games']});print('LK probe: closing look lines',None if c is None else len(c),'rows with books',sum(v[4]>=3 for v in (c or {}).values()))
    S['probe']=dict(at=iso(time.time()));save(S);print('LK probe: saved and read back',load()['probe']==S['probe']);return
  if w=='watch':
    t0=time.time();lim=float(os.environ.get('MAXMIN','330'))*60;bad=0
    while time.time()-t0<lim:
      try:n=tick(S,time.time());bad=0
      except Exception as e:
        bad+=1;print('LK a look failed',type(e).__name__);n=60
        if bad>20:raise
      if n is None:print('LK today is finished');break
      time.sleep(n)
    else:open('/tmp/again','w').write('1')
  elif w=='grade':print('LK slips settled',settle(S,gethist()[1]));save(S);report(S)
  elif w=='quote':
    s=[s for s in S[a[1]]['slips'] if not s.get('study')][int(a[2])-1];s['shown']=float(a[3]);print('LK quote saved, cut',round(100*max(0,1-s['shown']/s['quoted']),1),'%');save(S)
  elif w=='report':report(S)
if __name__=='__main__':main(sys.argv[1:])
