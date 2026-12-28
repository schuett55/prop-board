"""Ten-year check of the game story slips (2016-26 public play by play in p2016.parquet and so on, run by hand). Stand-in lines, so it shows only how much the legs move together."""
import pandas as pd,numpy as np,itertools,warnings;warnings.filterwarnings('ignore')
C=['game_id','season','game_date','posteam','home_team','away_team','spread_line','total_line','rusher_player_id','rush_attempt','qb_scramble','passer_player_id','pass_attempt','sack','two_point_attempt','receiver_player_id','complete_pass','field_goal_result','extra_point_result']
O=[]
for y in range(2006,2027):
  p=pd.read_parquet(f'p{y}.parquet',columns=C) if y<2026 else pd.read_parquet('/tmp/sm/ppw/cache/pbp2026.parquet',columns=C)
  p=p[p.posteam.notna()&p.two_point_attempt.ne(1)];g=p.drop_duplicates('game_id').set_index('game_id');K=['posteam','game_id','game_date']
  pa=p[p.pass_attempt.eq(1)&p.sack.ne(1)&p.passer_player_id.notna()];qb=pa.groupby(K+['passer_player_id']).size().rename('v').reset_index().rename(columns={'passer_player_id':'p'})
  qi=set(qb.groupby('p').v.sum().loc[lambda s:s>=60].index)
  ru=p[p.rush_attempt.eq(1)&p.rusher_player_id.notna()&~p.rusher_player_id.isin(qi)].groupby(K+['rusher_player_id']).size().rename('v').reset_index().rename(columns={'rusher_player_id':'p'})
  rb=set(ru.groupby('p').v.sum().loc[lambda s:s>=40].index)
  rc=p[p.complete_pass.eq(1)&p.receiver_player_id.isin(rb)].groupby(K+['receiver_player_id']).size().rename('v').reset_index().rename(columns={'receiver_player_id':'p'})
  base=ru[ru.p.isin(rb)][K+['p']].merge(rc,how='left',on=K+['p']).fillna({'v':0})
  k=p.assign(v=3*p.field_goal_result.eq('made')+p.extra_point_result.eq('good')).groupby(K).v.sum().reset_index();k['p']=k.posteam
  for nm,t,mn in(('car',ru[ru.p.isin(rb)],7),('thr',qb[qb.p.isin(qi)],22),('rbc',base,1.2),('kp',k,0)):
    t=t.sort_values('game_date').copy();r=t.groupby('p').v;t['a8']=r.transform(lambda s:s.shift().rolling(8,min_periods=4).mean());t['a3']=r.transform(lambda s:s.shift().rolling(3,min_periods=3).mean());t=t.dropna(subset=['a8','a3']);t=t[t.a8>=mn]
    G=g.loc[t.game_id];h=t.posteam.values==G.home_team.values;t['sp']=np.where(h,1,-1)*G.spread_line.values;t['tot']=G.total_line.values;t['opp']=np.where(h,G.away_team.values,G.home_team.values);t['kind']=nm;t['season']=y;O.append(t)
T=pd.concat(O).dropna(subset=['sp','tot']);T['e']=0.
for k_ in T.kind.unique():
  q=T[T.kind==k_];A=np.column_stack([np.ones(len(q)),q.a8,q.a3,q.sp,q.sp.abs(),q.tot]);b,*_=np.linalg.lstsq(A,q.v.values,rcond=None);T.loc[T.kind==k_,'e']=A@b
T=T.reset_index(drop=True)

T['L']=0.
for (k_,y),q in T.groupby(['kind','season']):
  best=min(np.arange(-3,3.01,.1),key=lambda c:abs((q.v>q.e+c).mean()-.5));T.loc[q.index,'L']=q.e+best
T=T[T.kind.isin(['car','kp','thr'])]
# one back a team: the one with the highest line
T=T.sort_values('L',ascending=False).drop_duplicates(['game_id','posteam','kind'])
W={k:q.set_index(['game_id','posteam'])[['v','L']] for k,q in T.groupby('kind')}
G=T.drop_duplicates(['game_id','posteam'])[['game_id','posteam','opp','season','sp','tot']]
for k,t in(('car','posteam'),('kp','posteam'),('thr','opp')):
  G=G.merge(W[k].rename(columns={'v':k+'v','L':k+'L'}),how='inner',left_on=['game_id',t],right_index=True)

F=G.copy();F['c']=F.carv>F.carL;F['k']=F.kpv>F.kpL;F['t']=F.thrv>F.thrL;F['h']=F.c&F.k&F.t
b={y:q[['c','k','t']].mean().prod() for y,q in F.groupby('season')}
def sh(n,q):
  h=q.h.mean();N=len(q);se=(h*(1-h)/max(N,1))**.5
  print(f"{n:34} {N:5} games, all hit {100*h:.1f}% [{100*(h-1.64*se):.1f} to {100*(h+1.64*se):.1f}] luck {100*np.mean([b[y] for y in q.season]):.1f}")
fav=F[(F.sp>=3)&(F.sp<=7)]
for a,e in((2006,2010),(2011,2015),(2006,2015),(2016,2021),(2022,2024),(2025,2026),(2022,2026),(2006,2026)):sh(f'fav 3-7 {a}-{e}',fav[fav.season.between(a,e)])
print('by season',{y:(round(100*q.h.mean(),1),len(q)) for y,q in fav.groupby('season')})
for n,m in(('fav 1-2.5',(F.sp>0)&(F.sp<3)),('fav 3-4.5',(F.sp>=3)&(F.sp<5)),('fav 5-7',(F.sp>=5)&(F.sp<=7)),('fav 7.5-9.5',(F.sp>7)&(F.sp<10)),('fav 10+',F.sp>=10)):
  sh(n+' 2006-15',F[m&(F.season<2016)]);sh(n+' 2016-26',F[m&(F.season>=2016)]);sh(n+' 2022-26',F[m&(F.season>=2022)])
for n,lo,hi in(('total under 42',0,42),('total 42-47',42,47.01),('total over 47',47.01,99)):
  q=fav[(fav.tot>=lo)&(fav.tot<hi)];sh(n+' 2006-15',q[q.season<2016]);sh(n+' 2016-21',q[q.season.between(2016,2021)]);sh(n+' 2022-26',q[q.season>=2022])
# how a whole Sunday goes: $3 on each game that fits
for a,e in((2022,2026),(2006,2015)):
  q=fav[fav.season.between(a,e)].copy();q['wk']=q.game_id.str[:7]
  w=q.groupby('wk').h.agg(['sum','size']);pl=w['sum']*3*6.41-3*w['size'];pl2=w['sum']*3*5.8-3*w['size'];print(a,e,'weeks',len(w),'games a week',round(w['size'].mean(),1),'weeks up',round(100*(pl>0).mean()),'% at least one win',round(100*(w['sum']>0).mean()),'% avg week $',round(pl.mean(),2),'if paid 5.8x',round(pl2.mean(),2));sq=pl.groupby(pl.index.str[:4]).sum().round(0).to_dict();print('  by season $',sq)
