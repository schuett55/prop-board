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
# stand-in line: his expected number moved to where half go over, by bet type and season
for (k_,y),q in T.groupby(['kind','season']):
  best=min(np.arange(-3,3.01,.1),key=lambda c:abs((q.v>q.e+c).mean()-.5));T.loc[q.index,'o']=(q.v>q.e+best).astype(float)
print('over rates',T.groupby('kind').o.mean().round(3).to_dict(),'rows',len(T));P=T.groupby('kind').o.mean()
D={k_:q[['p','o','sp']].values.tolist() for k_,q in T.groupby(['game_id','posteam','kind'])};GM=T.drop_duplicates(['game_id','posteam'])[['game_id','posteam','opp','season','sp']].values.tolist()
def tell(n,A,Z):
  W=[]
  for g,a,b,y,sp in GM:
    L=[D.get((g,a,k_)) for k_ in A]+[D.get((g,b,k_)) for k_ in Z]
    if any(x is None for x in L):continue
    c=[q for q in itertools.product(*L) if len({x[0] for x in q})==len(q)]
    for q in c:W.append((g,y,np.prod([x[1] for x in q]),1/len(c),sp))
  w=pd.DataFrame(W,columns=['g','y','h','w','sp']);e=np.prod([P[k_] for k_ in A+Z]);f=lambda q:f"{100*(q.h*q.w).sum()/q.w.sum():.1f}% ({q.g.nunique()})"
  print(f"{n:45} by luck {100*e:.1f}% | 2016-20 {f(w[w.y<=2020])} 2021-25 {f(w[w.y.between(2021,2025)])} 2026 {f(w[w.y==2026])} | 2016-25 ahead team favored 3+ {f(w[(w.y<2026)&(w.sp>=3)])}, 7+ {f(w[(w.y<2026)&(w.sp>=7)])}, close {f(w[(w.y<2026)&(w.sp.abs()<3)])}, underdog 3+ {f(w[(w.y<2026)&(w.sp<=-3)])} | worst year {min((100*(q.h*q.w).sum()/q.w.sum(),y) for y,q in w.groupby('y'))}")
tell('carries + other QB throws',['car'],['thr']);tell('carries + kicker',['car','kp'],[]);tell('kicker + other QB throws',['kp'],['thr']);tell('other QB throws + his back catches',[],['thr','rbc']);tell('CARRIES + KICKER + OTHER QB THROWS',['car','kp'],['thr']);tell('carries + other QB throws + RB catches',['car'],['thr','rbc']);tell('CARRIES + KICKER + QB THROWS + RB CATCHES',['car','kp'],['thr','rbc'])
