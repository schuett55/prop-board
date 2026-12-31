"""Everything engine.py learns from the NBA box scores, old source against new, for the games both have. Local, no requests.
python dev/nba_same.py ENGINE_OLD.py ENGINE_NEW.py OLDDIR NEWDIR [-v]   (-v names players: never in a public log. Each folder holds cache/)"""
import sys,json,gzip,collections,time
o,n,od,nd=sys.argv[1:5]
def load(e,d):
  sys.argv=['engine.py',d];g={'__name__':'x','__file__':e};exec(compile(open(e).read().split('# --- what is needed')[0],e,'exec'),g);t=time.time;g['time'].time=lambda:0;g['load_nba']();g['time'].time=t;return g
A,B=load(o,od),load(n,nd);S=json.load(gzip.open(nd+'/cache/nbabox.json.gz','rt'));K={(t,g['d']) for g in S['g'].values() for t in(g['h'],g['a'])};D={d for _,d in K};C=collections.Counter();bad=collections.defaultdict(list)
def ck(k,x,y,w=''):
  C[k]+=1
  if x!=y:bad[k].append((w,x,y))
team={}
for (s,p),P in list(A['PLAY'].items())+list(B['PLAY'].items()):
  for d,v in P.items():
    if s=='nba' and (v[3],d) in K:team[p,d]=v[3]
num=lambda x:None if x is None else float(x)
for p,d in team:
  ck('who, opponent, home, minutes, team',A['PLAY'][('nba',p)].get(d),B['PLAY'][('nba',p)].get(d),(p,d));ck('took part',d in A['DID'][('nba',p)],d in B['DID'][('nba',p)],(p,d))
  for m in sorted({k[1] for k in A['STAT'] if k[0]=='nba'}):
    q='@' in m
    if q and (team[p,d],d) not in {(t,x) for s,t,x in B['PER']}:C['quarters not on file yet']+=1;continue
    f=lambda g:num(g['STAT'].get(('nba',m,p),{}).get(d,0 if q else None));ck('quarter and half stats' if q else 'full game stats',f(A),f(B),(p,d,m))
    ck('what a bet is graded with'+(', quarters' if q else ''),A['actual']('nba',p,m,team[p,d],d) if 'actual' in A else 0,B['actual']('nba',p,m,team[p,d],d) if 'actual' in B else 0,(p,d,m))
  for k in('sh','th'):ck('shots and threes tried',num(A['USE'][('nba',k,p)].get(d)),num(B['USE'][('nba',k,p)].get(d)),(p,d,k))
  ck('name shown',A['FULL'].get(('nba',p)),B['FULL'].get(('nba',p)),p)
for t,d in K:
  for q in('','q1','h1'):ck('team scores',A['GS'].get(('nba',t,d,q)),B['GS'].get(('nba',t,d,q)),(t,d,q))
  ck('game over and checked',('nba',t,d) in A['FINAL'],('nba',t,d) in B['FINAL'],(t,d));ck('opponent',A['OPP'].get(('nba',t,d)),B['OPP'].get(('nba',t,d)),(t,d))
ck('sat out or unsure, that day',{p for p,D_ in A['MAYBE'].items() if D_&{d for p2,d in team if p2==p[1]}},{p for p,D_ in B['MAYBE'].items() if D_&{d for p2,d in team if p2==p[1]}})
print('games',len(S['g']),'player games',len(team));[print(('ok   ' if k not in bad else 'DIFF ')+k,C[k],len(bad[k]) if k in bad else '',bad.get(k,[])[:4] if '-v' in sys.argv else '') for k in C];sys.exit(bool(bad))
