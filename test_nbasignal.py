import sys,io,contextlib,numpy as np,pandas as pd
sys.argv=['x','synthetic'];src=open('nbasignal.py').read().split('\nif SYN:')[0];N={};exec(compile(src,'n','exec'),N)
g=np.random.default_rng(3);T=[f'T{i}' for i in range(10)];R=[]
for d in range(45):
  o=list(g.permutation(10))
  for a,b in zip(o[::2],o[1::2]):
    s={a:int(g.integers(95,130)),b:int(g.integers(95,130))}
    for t,u in((a,b),(b,a)):
      for p in range(9):
        if g.random()<.12:continue
        R.append(dict(game_date=str(pd.Timestamp('2026-10-20')+pd.Timedelta(days=d))[:10],athlete_id=f'{t}-{p}',team_abbreviation=T[t],opponent_team_abbreviation=T[u],team_score=s[t],minutes_real=float(g.uniform(12,38)),**{c:float(g.integers(0,12)) for c in(*N['COLS'].values(),'field_goals_attempted','free_throws_attempted','offensive_rebounds')}))
b=pd.DataFrame(R);F=N['features'](b);cut='2026-11-20';c=b.copy();late=c.game_date>=cut
for k in(*N['COLS'].values(),'team_score','minutes_real','field_goals_attempted'):c.loc[late,k]=c.loc[late,k]*3+1
G=N['features'](c);e=[k for k in F if k[1]<=cut];strip=lambda x:{a:v for a,v in x.items() if a!='y'}
assert e and all(str(strip(F[k]))==str(strip(G[k])) for k in e),'later games leaked in';assert any(strip(F[k])!=strip(G[k]) for k in F if k[1]>cut)
# tonight's absences must not count: take a man out tonight only
k=next(k for k in F if k[1]=='2026-11-15');t=F[k]['t'];x=b[~((b.game_date==k[1])&(b.team_abbreviation==t)&(b.athlete_id!=k[0]))];H=N['features'](x);assert H[k]['open']==F[k]['open']
# by hand
m=b[(b.athlete_id==k[0])&(b.game_date<k[1])].sort_values('game_date');assert abs(F[k]['rate']['P']-m.points.sum()/m.minutes_real.sum()*m.minutes_real.tail(5).mean())<1e-9 and abs(F[k]['avg']['R']-m.rebounds.mean())<1e-9
print('features: earlier games only, by hand equal,',len(F),'made-up player games')
