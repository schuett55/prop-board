"""None, half or full: the football overs correction on new games. Rules in CORRTEST.md. Counts only. python corrtest.py HISTORY.json [test]"""
import sys,os,io,json,csv,zipfile,random,math,hashlib,collections
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);START='2026-12-31'
V1={'player_pass_rush_yds':-.042,'player_reception_longest':-.04,'player_solo_tackles':-.036,'player_rush_yds':-.031,'player_rush_longest':-.03,'player_rush_attempts':-.03,'player_rush_reception_yds':-.02,'player_pass_interceptions':-.02,'player_pass_attempts':-.019,'player_extra_points_made':-.018,'player_pass_completions':-.017,'player_reception_yds':-.017,'player_tackles_assists':-.014,'player_longest_completion':-.008,'player_receptions':-.005,'player_assists':0,'player_field_goals_made':.008,'player_kicking_points':.014,'player_pass_yds':.014}
MODELS={'none':0,'half':.5,'full':1}
def fp():return hashlib.sha256((open(H+'/CORRTEST.md').read()+open(os.path.abspath(__file__)).read()).encode()).hexdigest()[:12]
def rows(R,start=START):
  o=[]
  for r in R:
    if r['sport']!='nfl' or r['date']<start or r['market'] not in V1 or r['res'] in('','void') or float(r['books'] or 0)<3 or float(r['res'])==float(r['line']):continue
    o.append(dict(g=(r['date'],r['game']),m=r['market'],f=float(r['fair']),y=int(float(r['res'])>float(r['line']))))
  return o
P=lambda r,k:min(.98,max(.02,r['f']+k*V1[r['m']]))
LL=lambda p,y:-math.log(p if y else 1-p)
def rng(Q,fn,n=1000):
  R=random.Random(7);G=collections.defaultdict(list);[G[r['g']].append(fn(r)) for r in Q];v=[(sum(x),len(x)) for x in G.values()];b=sorted((lambda c:sum(a for a,_ in c)/sum(k for _,k in c))(R.choices(v,k=len(v))) for _ in range(n));return b[24],b[974]
def report(Q,tag):
  if not Q:return print('CT',tag,'no graded bets yet')
  n=len(Q);print(f"CT {tag}: {n} overs, {len({r['g'] for r in Q})} games, hit {100*sum(r['y'] for r in Q)/n:.1f}")
  for k,w in MODELS.items():
    e=lambda r:r['y']-P(r,w);l=lambda r:1000*(LL(P(r,w),r['y'])-LL(P(r,0),r['y']));a,b=rng(Q,e);c,d=rng(Q,l);print(f"CT {tag} {k}: said {100*sum(P(r,w) for r in Q)/n:.1f}, hit minus said {100*sum(map(e,Q))/n:+.1f} [{100*a:+.1f} {100*b:+.1f}], log loss next to none {sum(map(l,Q))/n:+.2f} [{c:+.2f} {d:+.2f}] (below 0 = better)")
  for m in V1:
    q=[r for r in Q if r['m']==m]
    if len(q)>=100:print(f"CT {tag} {m}: {len(q)}, hit {100*sum(r['y'] for r in q)/len(q):.1f}, "+', '.join(f"{k} {100*sum(P(r,w) for r in q)/len(q):.1f}" for k,w in MODELS.items()))
if __name__=='__main__':
  F=H+'/FROZEN_CORRTEST'
  if not os.path.exists(F) or open(F).read().strip()!=fp():sys.exit('CT STOPPED: not the frozen method, this is '+fp())
  from common import unlock
  Z=zipfile.ZipFile(io.BytesIO(unlock(json.load(open(sys.argv[1])))));R=[r for n in Z.namelist() if n.startswith('log/lines-') for r in csv.DictReader(io.StringIO(Z.read(n).decode()))]
  print('CT frozen',fp());report(rows(R),'NEW GAMES')
  if 'test' in sys.argv:report(rows(R,'2026-12-25'),'CHECK OF THE SCRIPT ONLY, old games')
