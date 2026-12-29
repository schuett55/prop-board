"""Which teams had nothing left to play for before a game: seed already locked, or out of the playoffs. The rest of the season is played out 4,000 times by coin flip; locked = same seed every time, out = never in. Tiebreaks: head to head, division, conference, strength of victory (common games left out), so a few close calls can be wrong. python seeds.py checks it."""
import random,collections,itertools
DIV={'AFC':[('BUF','MIA','NE','NYJ'),('BAL','CIN','CLE','PIT'),('HOU','IND','JAX','TEN'),('DEN','KC','LV','LAC')],'NFC':[('DAL','NYG','PHI','WAS'),('CHI','DET','GB','MIN'),('ATL','CAR','NO','TB'),('ARI','LA','SF','SEA')]}
D={t:d for c in DIV.values() for d in c for t in d};C={t:c for c,v in DIV.items() for d in v for t in d}
def standings(R):  # R: (home, away, 1 home won, 0 lost, .5 tie)
  W=collections.Counter();N=collections.Counter();DW=collections.Counter();DN=collections.Counter();CW=collections.Counter();CN=collections.Counter();H=collections.defaultdict(list);B=collections.defaultdict(list)
  for h,a,x in R:
    for t,o,v in((h,a,x),(a,h,1-x)):
      W[t]+=v;N[t]+=1;H[t,o].append(v)
      if v==1:B[t].append(o)
      if D[t] is D[o]:DW[t]+=v;DN[t]+=1
      if C[t]==C[o]:CW[t]+=v;CN[t]+=1
  p=lambda t:round(W[t]/max(1,N[t]),5)
  def order(T,div):  # best first
    T=list(T);o=[]
    while T:
      m=max(map(p,T));K=[t for t in T if p(t)==m]
      if len(K)>1:
        def h2h(t):
          g=[v for q in K if q!=t for v in H[t,q]];full=all(H[t,q] for q in K if q!=t)
          if div or len(K)==2:return sum(g)/len(g) if g else .5
          return 1 if full and g and all(v==1 for v in g) else 0 if full and g and all(v==0 for v in g) else .5
        sov=lambda t:sum(W[q] for q in B[t])/max(1,sum(N[q] for q in B[t]))
        K.sort(key=lambda t:(h2h(t),DW[t]/max(1,DN[t]) if div else 0,CW[t]/max(1,CN[t]),sov(t),random.random()),reverse=True)
      o.append(K[0]);T.remove(K[0])
    return o
  S={}
  for c,v in DIV.items():
    F=[order(d,1) for d in v];w=order([f[0] for f in F],0);rest=[]
    L=[f[1:] for f in F]  # wild cards: only the best left in each division is compared
    while len(rest)<3:
      k=order([l[0] for l in L if l],0)[0];rest.append(k)
      for l in L:
        if l and l[0]==k:l.pop(0)
    for i,t in enumerate(w+rest):S[t]=i+1
  return S
def status(games,season,week,n=4000,seed=1):  # before that week's games
  random.seed(seed);g=[r for r in games if r['season']==season and r['type']=='REG'];done=[(r['h'],r['a'],r['x']) for r in g if r['week']<week];todo=[(r['h'],r['a']) for r in g if r['week']>=week];Z=collections.defaultdict(collections.Counter)
  for _ in range(n):
    q=random.random();S=standings(done+[(h,a,int(random.random()<.5)) for h,a in todo])
    for t in D:Z[t][S.get(t,0)]+=1
  return {t:('out' if set(c)=={0} else 'locked' if len(c)==1 else 'playing') for t,c in Z.items()}
def load(df):return [dict(season=r.season,week=r.week,type=r.game_type,h=r.home_team,a=r.away_team,x=None if r.home_score!=r.home_score else 1 if r.home_score>r.away_score else 0 if r.home_score<r.away_score else .5) for r in df.itertuples()]
if __name__=='__main__':
  import pandas as pd,sys
  G=load(pd.read_csv(sys.argv[1] if len(sys.argv)>1 else 'https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv',low_memory=False))
  for y,w in((2024,17),(2024,18),(2025,17),(2025,18)):
    s=status(G,y,w);print(y,w,'locked',sorted(t for t,v in s.items() if v=='locked'),'out',sorted(t for t,v in s.items() if v=='out'))
