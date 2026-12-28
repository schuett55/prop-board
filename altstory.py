"""Ten-year check of the game story slips (2016-26 public play by play in p2016.parquet and so on, run by hand). Stand-in lines, so it shows only how much the legs move together."""
import pandas as pd,numpy as np,itertools,warnings;warnings.filterwarnings('ignore')
C=['game_id','season','game_date','posteam','home_team','away_team','spread_line','total_line','rusher_player_id','rush_attempt','qb_scramble','passer_player_id','pass_attempt','sack','two_point_attempt','receiver_player_id','complete_pass','field_goal_result','extra_point_result']
O=[]
for y in range(2016,2027):
  p=pd.read_parquet(f'p{y}.parquet',columns=C) if y<2026 else pd.read_csv('/tmp/st/new_play_by_play_2026.csv.gz',usecols=C,low_memory=False)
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
F=G[(G.sp>=3)&(G.sp<=7)];print(len(F))
PR={}
def pr(k,d):
  q=T[T.kind==k];return (q.v>q.L-d).mean()
def run(dc,dk,dt,lab):
  p=[pr('car',dc),pr('kp',dk),pr('thr',dt)];b=[pr('car',0),pr('kp',0),pr('thr',0)]
  mult=np.prod([min(1,y/x) for x,y in zip(p,b)]);pay=6.41*mult;pay2=6.41*np.prod([min(1,y/x)*(.95 if d else 1) for x,y,d in zip(p,b,(dc,dk,dt))])
  h=((F.carv>F.carL-dc)&(F.kpv>F.kpL-dk)&(F.thrv>F.thrL-dt));o=[]
  for a,e in((2022,2024),(2025,2026),(2022,2026),(2016,2021)):
    m=F.season.between(a,e);o.append((h[m].mean(),m.sum()))
  print(f"{lab:34} p {[round(x,3) for x in p]} pays {pay:.2f} (if 5% worse price {pay2:.2f}) | 22-24 {o[0][0]*100:.1f} 25-26 {o[1][0]*100:.1f} | 22-26 {o[2][0]*100:.1f} ({o[2][1]}) back {o[2][0]*pay:.2f}, {o[2][0]*pay2:.2f} | 16-21 {o[3][0]*100:.1f} ({o[3][1]}) back {o[3][0]*pay:.2f}, {o[3][0]*pay2:.2f}")
run(0,0,0,'regular')
for d in(1,2,3,4,5):run(0,0,d,f'QB throws {d} less')
for d in(1,2,3):run(d,0,0,f'carries {d} less')
for d in(1,2,3):run(0,d,0,f'kicker {d} less')
run(1,1,1,'all 1 less');run(2,1,2,'carries 2, kick 1, throws 2 less');run(3,1,4,'carries 3 kick 1 throws 4');run(3,3,5,'carries 3 kick 3 throws 5')
m=F.season>=2022;c,k,t=F.carv>F.carL,F.kpv>F.kpL,F.thrv>F.thrL
print('misses: exactly two hit',round(100*((c*1+k*1+t*1)[m]==2).mean(),1));x=F[m]
print('missed by one thing within 1: ',round(100*(((c*1+k*1+t*1)==2)&((F.carv>F.carL-1)&(F.kpv>F.kpL-1)&(F.thrv>F.thrL-1)))[m].mean(),1))
