"""The 4 leg story with unders on older seasons (2006 to 2026 play by play, stand-in lines set so each leg is a coin flip each season; run by hand next to p2006.parquet and so on): favorite's lead back carries over, both other backs rush yards under, favorite's passer throws under. Dec 28, 2026."""
import pandas as pd,numpy as np,itertools,warnings;warnings.filterwarnings('ignore')
C=['game_id','season','game_date','posteam','home_team','away_team','spread_line','total_line','rusher_player_id','rush_attempt','qb_scramble','passer_player_id','pass_attempt','sack','two_point_attempt','receiver_player_id','complete_pass','field_goal_result','extra_point_result','rushing_yards']
O=[]
for y in range(2006,2027):
  p=pd.read_parquet(f'p{y}.parquet',columns=C) if y<2026 else pd.read_parquet('/tmp/sm/ppw/cache/pbp2026.parquet',columns=C)
  p=p[p.posteam.notna()&p.two_point_attempt.ne(1)];g=p.drop_duplicates('game_id').set_index('game_id');K=['posteam','game_id','game_date']
  pa=p[p.pass_attempt.eq(1)&p.sack.ne(1)&p.passer_player_id.notna()];qb=pa.groupby(K+['passer_player_id']).size().rename('v').reset_index().rename(columns={'passer_player_id':'p'})
  qi=set(qb.groupby('p').v.sum().loc[lambda s:s>=60].index)
  ru=p[p.rush_attempt.eq(1)&p.rusher_player_id.notna()&~p.rusher_player_id.isin(qi)].groupby(K+['rusher_player_id']).size().rename('v').reset_index().rename(columns={'rusher_player_id':'p'})
  rb=set(ru.groupby('p').v.sum().loc[lambda s:s>=40].index)
  ry=p[p.rush_attempt.eq(1)&p.rusher_player_id.isin(rb)].groupby(K+['rusher_player_id']).rushing_yards.sum().rename('v').reset_index().rename(columns={'rusher_player_id':'p'})
  rc=p[p.complete_pass.eq(1)&p.receiver_player_id.isin(rb)].groupby(K+['receiver_player_id']).size().rename('v').reset_index().rename(columns={'receiver_player_id':'p'})
  base=ru[ru.p.isin(rb)][K+['p']].merge(rc,how='left',on=K+['p']).fillna({'v':0})
  k=p.assign(v=3*p.field_goal_result.eq('made')+p.extra_point_result.eq('good')).groupby(K).v.sum().reset_index();k['p']=k.posteam
  for nm,t,mn in(('car',ru[ru.p.isin(rb)],7),('thr',qb[qb.p.isin(qi)],22),('ryd',ry,12)):
    t=t.sort_values('game_date').copy();r=t.groupby('p').v;t['a8']=r.transform(lambda s:s.shift().rolling(8,min_periods=4).mean());t['a3']=r.transform(lambda s:s.shift().rolling(3,min_periods=3).mean());t=t.dropna(subset=['a8','a3']);t=t[t.a8>=mn]
    G=g.loc[t.game_id];h=t.posteam.values==G.home_team.values;t['sp']=np.where(h,1,-1)*G.spread_line.values;t['tot']=G.total_line.values;t['opp']=np.where(h,G.away_team.values,G.home_team.values);t['kind']=nm;t['season']=y;O.append(t)
T=pd.concat(O).dropna(subset=['sp','tot']);T['e']=0.
for k_ in T.kind.unique():
  q=T[T.kind==k_];A=np.column_stack([np.ones(len(q)),q.a8,q.a3,q.sp,q.sp.abs(),q.tot]);b,*_=np.linalg.lstsq(A,q.v.values,rcond=None);T.loc[T.kind==k_,'e']=A@b
T=T.reset_index(drop=True)

T['L']=0.
for (k_,y),q in T.groupby(['kind','season']):
  best=min(np.arange(-3,3.01,.1),key=lambda c:abs((q.v>q.e+c).mean()-.5));T.loc[q.index,'L']=q.e+best
T=T.sort_values('L',ascending=False);T['rk']=T.groupby(['game_id','posteam','kind']).cumcount()
def W(k,r):return T[(T.kind==k)&(T.rk==r)].set_index(['game_id','posteam'])[['v','L']]
G=T.drop_duplicates(['game_id','posteam'])[['game_id','posteam','opp','season','sp','tot']]
for n,k,r,t in(('c','car',0,'posteam'),('q','thr',0,'posteam'),('o','thr',0,'opp'),('x','ryd',0,'opp'),('y','ryd',1,'opp')):G=G.merge(W(k,r).rename(columns={'v':n+'v','L':n+'L'}),how='left',left_on=['game_id',t],right_index=True)
Lg={'c':G.cv>G.cL,'q':G.qv<G.qL,'x':G.xv<G.xL,'y':G.yv<G.yL,'o':G.ov>G.oL}
for n in Lg:G[n]=np.where(G[n+'v'].isna(),np.nan,Lg[n]*1.)
b={(y,n):q[n].mean() for y,q in G.groupby('season') for n in Lg}
def sh(t,legs,q,pay):
  q=q.dropna(subset=list(legs))
  if len(q)<40:return print(t,'few',len(q))
  h=q[list(legs)].prod(axis=1);N=len(q);m=h.mean();se=(m*(1-m)/N)**.5;l=np.mean([np.prod([b[y,n] for n in legs]) for y in q.season])
  print(f"  {t:24} {N:5} games hit {100*m:.1f}% [{100*(m-1.64*se):.1f} to {100*(m+1.64*se):.1f}] luck {100*l:.1f} needs {100/pay:.1f} back {m*pay:.2f}")
for nm,legs,pay in(('4 LEGS: back over, both other backs under, own passer under','cxyq',7.2),('3 LEGS: without the passer','cxy',4.16),('4 LEGS with ONE other back + other passer over','cxqo',7.2),('back + own passer','cq',2.86)):
  print(nm,'at',pay)
  for r,lo,hi in(('favorite of 3 to 7',3,7),('favorite of 7.5+',7.5,40),('favorite under 3',.5,2.9)):
    F=G[(G.sp>=lo)&(G.sp<=hi)];print(' ',r)
    for a_,e_ in((2006,2010),(2011,2015),(2016,2019),(2020,2023),(2024,2026),(2006,2023),(2006,2026)):sh(f'{a_} to {e_}',legs,F[F.season.between(a_,e_)],pay)
F=G[(G.sp>=3)&(G.sp<=7)].dropna(subset=list('cxyq'));print('by season',{y:(round(100*q[list('cxyq')].prod(axis=1).mean(),1),len(q)) for y,q in F.groupby('season')})
