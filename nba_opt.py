"""Shared math for the NBA test copy. Started as a copy of the frozen football shadow.py (Dec 29, 2026); football never reads this file. Run nbashadow.py, not this."""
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
fa=lambda l:l['f']+l.get('nd',0)  # the chance used to RANK legs. nd = a small nudge (rebounds matchup). The EV gate, the 15% check and every log use f, the books' own chance
def risk(L):  # EV for each unit of swing, so a 4 leg does not win just because its payout is bigger
  p=prod(fa(l) for l in L);q=quoted(L);return (p*q-1)/(q*(p*(1-p))**.5)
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
  return json.loads(z.read('log/slips.json')),[r for n in z.namelist() if n.startswith('log/lines-') for r in csv.DictReader(io.StringIO(z.read(n).decode())) if r['sport']=='nba']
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
      if r.get(k):o.append(dict(p=r['p'],pid=r['pid'],t=r['t'],g=r['g'],m=r['m'],mk=r['mk'],l=float(r['l']),s=s,x=r[k],f=round(r['f'] if s=='o' else 1-r['f'],4),n=r['n'],ez=(31-2*r['rk'])/29 if r.get('rk') and not r.get('tm') else 0,h=round(sum(v>r['l'] for v in r['lg'])/len(r['lg']),3) if r.get('lg') else .5,**({'tm':1} if r.get('tm') else {}),**{a:1 for a in('q','z','wx','tp','td') if r.get(a)}))
  return o
worth=lambda l:l['f']*l['x']/BE if l.get('x') else 0
rankw=lambda l:fa(l)*l['x']/BE if l.get('x') else 0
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
  for l in sorted((l for l in L if core(l) and l['s'] in (sides or SIDES) and taken.get(who(l),0)<CAP),key=lambda l:(-rankw(l),-l['f'],str(lid(l)))):best.setdefault(who(l),l)
  P=[];nl=0
  for l in sorted(best.values(),key=lambda l:(-round(rankw(l),2),RANK.get(l.get('held'),1),-rankw(l),str(lid(l)))):  # about the same worth: the one that held its price goes first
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
def slipof(kind,L,**k):
  q=quoted(L);return dict(kind=kind,legs=[dict(l,rescue=rescue(l)) for l in L],base=STD.get(len(L)),quoted=round(q,3) if q else None,shown=None,prob=round(prod(l['f'] for l in L),4),ev=round(ev(L,q),4) if q else None,**k)
