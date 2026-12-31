"""How often does a saved sportsbook line sit exactly on one of V2.1's five numbers? 2025 only. Counts only: no names, lines, prices or results."""
import collections,gzip,json,re,subprocess
from common import unlock
g_=lambda *a:subprocess.run(['git',*a],capture_output=True,check=True).stdout
def br(b,f):g_('fetch','-q','--depth','1','origin',b);return unlock(json.loads(g_('show','FETCH_HEAD:'+f)))
S=None
for f in('lines.json','lastyear/lines.json'):
  try:S=json.loads(gzip.decompress(br('lastyear',f)));break
  except subprocess.CalledProcessError:pass
if not isinstance(S,dict):raise SystemExit('FC no lines file')
F=json.load(gzip.open('p2five.json.gz','rt'));SKIP={'underdog','underdog_predict','kalshi','polymarket','polymarket_us','prizepicks'}
C=collections.defaultdict(collections.Counter)
for g,v in S.items():
  if g[:4]!='2025':continue
  B=collections.defaultdict(set)
  for p,n,m,b,l,o,u,t in v:
    m=m if m.startswith('player_') else 'player_'+m
    if None not in(p,l,o,u) and b not in SKIP:B[p,m,l].add(b)
  N=collections.defaultdict(set)
  for (p,m,l),b in B.items():
    if len(b)>2:N[p,m].add(l)
  for (p,m),L in N.items():
    x=F.get(g+'|'+p,{}).get(m)
    if x:C[m]['with 3+ books on a number']+=1;C[m]['number is one of the five']+=bool(L&set(x));C[m]['more than one book number']+=len(L)>1
for m,c in C.items():print('FC',m,dict(c))
