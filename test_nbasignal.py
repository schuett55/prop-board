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

# --- the three safeguards
good=N['good'];assert all(good(v) for v in(0,3,2.5,np.float64(1))) and not any(good(v) for v in(None,float('nan'),float('inf'),-1,'5',True))
D='2026-12-01';mkb=lambda **k:pd.DataFrame([dict(game_date=D,athlete_display_name=n,athlete_id=i,team_abbreviation=t) for n,i,t in k['P']])
on,ever=N['people'](mkb(P=[('Al Bee','1','BOS'),('Al Bee Jr.','2','NY'),('Cy Dee','3','BOS'),('Cy Dee','4','LAL'),('Eve Fox','5','LAL')]))
w=lambda k,a='NY',h='BOS':N['who'](on,ever,D,k,a,h);assert w('albee')[0] is None and 'two men' in w('albee')[1];assert w('cydee')==('3','');assert w('evefox')[0] is None and 'another team' in w('evefox')[1] and w('nobody')[0] is None
# a man with that name sat out and his namesake played: not guessed either
on2,ev2=N['people'](pd.concat([mkb(P=[('Al Bee','1','BOS')]),mkb(P=[('Al Bee','2','NY')]).assign(game_date='2026-11-01')]));assert N['who'](on2,ev2,D,'albee','NY','BOS')[0] is None
K={'t':D+'T23:00:00Z','a':'New York Knicks','h':'Boston Celtics'};bk=['fanduel','draftkings','betmgm'];seg=lambda late:[[-7200,10.5,-110,-110],[-60,11.5,-110,-110],*([[late,12.5,-110,-110]] if late is not None else [])]
for late,want in((None,11.5),(0,11.5),(5,11.5),(-1,12.5)):assert list(N['strict'](dict(K,r=[[b,'player_points','Cy Dee',seg(late)] for b in bk]))['cydee','player_points']['fanduel'])==[want],late
C={'g':dict(K,r=[[b,'spreads','Boston Celtics',-3.5,-110,-110] for b in bk]+[[b,'totals','total',220.5,-110,-110] for b in bk]+[[b,m,'Cy Dee',10.5,-110,-110] for b in bk for m in('player_points','player_points_rebounds')])}
base=dict(rate=dict.fromkeys('PRATSBO',5.),avg=dict.fromkeys('PRATSBO',5.),pace=0.,tp=110.,open=0.,uns=.1,t='BOS',o='NY',lg=110.)
import os;os.path.exists('p2teams.json') or sys.exit('run it next to p2teams.json')
for miss,n in((None,1),(float('nan'),1),(float('inf'),1),(3.,2)):
  R=N['lines'](C,{},on,ever,{('3',D):dict(base,y=dict(dict.fromkeys('PRATSBO',4.),P=12.,R=miss))});assert len(R)==n and R[0]['mk']=='player_points' and R[0]['y']==1,(miss,len(R))  # points are known, points + rebounds are not: refused, not a miss
assert not N['lines'](C,{},on,ever,{('3',D):dict(base,y=dict.fromkeys('PRATSBO',None))})
x=b.copy();k=next(k for k in F if k[1]=='2026-11-25');early=x[(x.athlete_id==k[0])&(x.game_date<k[1])].index[0]
for v in(np.nan,np.inf,-2.):
  z=x.copy();z.loc[early,'points']=v;H=N['features'](z);assert k not in H
z=x.copy();i=x[(x.athlete_id==k[0])&(x.game_date==k[1])].index[0];z.loc[i,'rebounds']=np.nan;H=N['features'](z);assert k in H and not good(H[k]['y']['R']) and good(H[k]['y']['P']) and str(strip(H[k]))==str(strip(F[k]))
print('safeguards: missing results refused, two men with one name refused, nothing from the tip on')
