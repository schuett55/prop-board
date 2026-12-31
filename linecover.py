"""How much of the saved line history can be joined to players and games. Counts only: no names, no lines, no prices. Asks for nothing from any provider."""
import collections,gzip,io,json,os,subprocess,zipfile,csv,re
from common import unlock
import nbabox
g_=lambda *a:subprocess.run(['git',*a],capture_output=True,check=True).stdout
def br(b,f):g_('fetch','-q','--depth','1','origin',b);return unlock(json.loads(g_('show','FETCH_HEAD:'+f)))
J=lambda b,f:json.loads(gzip.decompress(br(b,f)))
key=lambda x:re.sub(r'[^a-z]','',re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?','',x.lower()))
K=json.load(gzip.open('p2keys.json.gz','rt'));BASE={tuple(x) for x in K['base']};ALL={(g,p):n for g,p,n in K['all']}
SKIP={'underdog','underdog_predict','kalshi','polymarket','polymarket_us'}
fam=lambda m:'quarter or half' if '@' in m else 'touchdown' if 'td' in m else 'combined' if sum(w in m for w in('points','rebounds','assists'))>1 or 'rush_reception' in m else m.replace('player_','').rstrip('+')
def show(nm,G,pid):  # G: game -> [(book,market,player,line,over,under)]
  B=collections.defaultdict(set);T=collections.defaultdict(set);n=0
  for g,R in G.items():
    for b,m,p,l,o,u in R:
      if m in('spreads','totals','h2h') or not m.startswith('player_'):continue
      n+=1;T[g,p,m].add(b)
      if o is not None and u is not None and l is not None and b not in SKIP:B[g,p,m,l].add(b)
  t3={k[:3] for k,v in B.items() if len(v)>2};t1={k[:3] for k in B};pg={k[:2] for k in t1};p3={k[:2] for k in t3}
  print('LC',nm,'| games',len(G),'with player lines',len({k[0] for k in T}),'| price rows',n,'| player-game-bets two sided',len(t1),'3+ books',len(t3),'| player-games',len(pg),'3+ books',len(p3))
  if pid:
    f={k:pid(*k) for k in pg};print('LC  ',nm,'player-games matched to a verified man who played',sum(v is not None for v in f.values()),'of',len(f),'| with an NFL pregame baseline',sum(v in BASE for v in f.values()),'| of the 3+ book ones: matched',sum(f[k] is not None for k in p3),'baseline',sum(f[k] in BASE for k in p3))
    c=collections.Counter();d=collections.Counter()
    for k in t3:c[fam(k[2])]+=1;d[fam(k[2])]+=f[k[:2]] in BASE
    print('LC  ',nm,'3+ book bets by kind (and with baseline)',{a:(b,d[a]) for a,b in c.most_common(14)})
# football, bought closing lines 2024 to 2026
S=J('lastyear','lastyear/lines.json') if 0 else None
for f in('lines.json','lastyear/lines.json'):
  try:S=J('lastyear',f);break
  except subprocess.CalledProcessError:pass
for y in('2024','2025','2026'):show('NFL bought '+y,{i:[(b,m if m.startswith('player_') else 'player_'+m,p or key(n or ''),l,o,u) for p,n,m,b,l,o,u,t in v] for i,v in S.items() if i[:4]==y},lambda g,p:(g,p) if (g,p) in ALL else None)
t=[x[7] for v in S.values() for x in v if x[7] is not None];t.sort();print('LC   minutes before kickoff, bought lines: middle',t[len(t)//2],'10% to 90%',t[len(t)//10],t[-len(t)//10])
# football, this season's PropLine closing lines, by name
P=J('past','past.json')['g'];N=collections.defaultdict(dict)
import pandas as pd
sch=json.load(open('p2sched.json'));NG={}
for (g,p),n in ALL.items():N[g][key(n or '')]=p
G={}
for i,q in P.items():
  g=sch.get(q.get('a','').split()[-1]+'|'+q.get('h','').split()[-1]+'|'+q['t'][:10]) if q.get('a') else None
  if q.get('r'):G[g or 'x'+i]=q['r']
print('LC   games not found on the schedule',sum(str(g).startswith('x') for g in G));show('NFL PropLine 2026',G,lambda g,p:(g,N[g][key(p)]) if key(p) in N.get(g,{}) else None)
# NBA
from nbastore import Store
from common import lock
A=Store(g_('remote','get-url','origin').decode().strip(),'nba-staging',lock,unlock,auth=g_('config','--get-all','http.https://github.com/.extraheader').decode().strip()).load();b,Q=nbabox.frames(A);W={(d,t) for q in Q for d,t in((q['d'],q['h']),(q['d'],q['a']))};M={}
for r in b.itertuples():M.setdefault((r.game_date,key(r.athlete_display_name)),r.athlete_id)
C=J('nbapast','close.json');D={};day=lambda t:str(pd.Timestamp(t).tz_convert('America/New_York').date())
for i,q in C.items():
  if q.get('r'):D[day(q['t']),i]=q['r']
print('LC   NBA days',min(k[0] for k in D),max(k[0] for k in D));show('NBA PropLine 2026-27',D,lambda g,p:M.get((g[0],key(p))))
O=collections.defaultdict(list)
for r in b.itertuples():O[r.athlete_id].append((r.game_date,r.team_abbreviation))
two=collections.defaultdict(set)
for g,R in D.items():
  for bk,m,p,l,o,u in R:
    if m.startswith('player_') and None not in(o,u,l) and bk not in SKIP:two[g,p,m,l].add(bk)
for need,nm_ in((1,'any book'),(3,'3+ books')):
  X={k[:3] for k,v in two.items() if len(v)>=need};c=collections.Counter();Y=set();dd=set()
  for g,p,m in X:
    a_=M.get((g[0],key(p)))
    if a_ is None:continue
    t_=next(t for d,t in O[a_] if d==g[0]);n=sum(d<g[0] and t==t_ for d,t in O[a_]);c['bets']+=1
    for z in(5,10):
      if n>=z:c['bets %d+ earlier'%z]+=1;Y.add((g,a_,z));dd.add((g[0],z))
  print('LC NBA depth',nm_,dict(c),{z:(sum(y[2]==z for y in Y),sum(d[1]==z for d in dd)) for z in(5,10)})
for y in('2024','2025'):
  Z={(i,x[0]) for i,v in S.items() if i[:4]==y for x in v};print('LC NFL weeks with lines',y,len({i[:7] for i in S if i[:4]==y}),'weeks with a baseline and a line',len({i[:7] for i,p in Z if (i,p) in BASE}))
H=J('nbapast','moves.json');print('LC NBA number history games',len(H),'with book history',sum(bool(x.get('b')) for x in H.values()),min(x['t'][:10] for x in H.values() if x.get('t')),max(x['t'][:10] for x in H.values() if x.get('t')))
U=J('past','ud.json');U=U.get('g',U);print('LC NFL Underdog number history games',len(U),'not empty',sum(bool(x.get('r')) for x in U.values() if isinstance(x,dict)))
# what the app itself saved before games
g_('fetch','-q','--depth','1','origin','history');z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(g_('show','FETCH_HEAD:history.json')))));print('LC app log files',[(n,z.getinfo(n).file_size) for n in z.namelist() if n.endswith(('.csv','.json'))])
for n in z.namelist():
  if 'lines-' in n:
    R=list(csv.DictReader(io.StringIO(z.read(n).decode())));print('LC',n,{s:(sum(r['sport']==s for r in R),len({r['date'] for r in R if r['sport']==s}),min((r['date'] for r in R if r['sport']==s),default=''),max((r['date'] for r in R if r['sport']==s),default='')) for s in('nfl','nba')})
