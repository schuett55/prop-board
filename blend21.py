"""Rushing unders, game story and easier numbers on play by play 2006-26 (run by hand in a folder with p2006.parquet and so on). Stand-in lines: each season's line and every easier number's fair chance come only from earlier seasons, and DO count the defense, the spread and the total, as a book would. Dec 28, 2026."""
import pandas as pd,numpy as np,warnings,pickle,os;warnings.filterwarnings('ignore')
C=['game_id','season','game_date','posteam','home_team','away_team','spread_line','total_line','rusher_player_id','rush_attempt','rushing_yards','yards_gained','passer_player_id','pass_attempt','sack','two_point_attempt','receiver_player_id','complete_pass','receiving_yards','field_goal_result','extra_point_result']
O=[]
for y in range(2006,2027):
  p=pd.read_parquet(f'p{y}.parquet' if y<2026 else '/tmp/sm/ppw/cache/pbp2026.parquet',columns=C)
  p=p[p.posteam.notna()&p.two_point_attempt.ne(1)];g=p.drop_duplicates('game_id').set_index('game_id');K=['posteam','game_id','game_date']
  pa=p[p.pass_attempt.eq(1)&p.sack.ne(1)&p.passer_player_id.notna()];q=pa.groupby(K+['passer_player_id']).agg(thr=('pass_attempt','size'),pyd=('receiving_yards','sum')).reset_index().rename(columns={'passer_player_id':'p'});qi=set(q.groupby('p').thr.sum().loc[lambda s:s>=60].index)
  r=p[p.rush_attempt.eq(1)&p.rusher_player_id.notna()].groupby(K+['rusher_player_id']).agg(car=('rush_attempt','size'),ryd=('rushing_yards','sum'),lng=('yards_gained','max')).reset_index().rename(columns={'rusher_player_id':'p'})
  k=p.assign(kp=3*p.field_goal_result.eq('made')+p.extra_point_result.eq('good')).groupby(K).kp.sum().reset_index();k['p']=k.posteam+'K'
  t=q[q.p.isin(qi)].merge(r,how='outer',on=K+['p']).fillna(0);t['pos']=np.where(t.p.isin(qi),'QB','RB');rb=set(t[t.pos=='RB'].groupby('p').car.sum().loc[lambda s:s>=40].index);t=t[(t.pos=='QB')|t.p.isin(rb)]
  t=pd.concat([t,k.assign(pos='K')]).fillna(0);G=g.loc[t.game_id];h=t.posteam.values==G.home_team.values;t['sp']=np.where(h,1,-1)*G.spread_line.values;t['tot']=G.total_line.values;t['opp']=np.where(h,G.away_team.values,G.home_team.values);t['season']=y
  # rushing yards allowed to backs and quarterbacks by the defense before this game, this season
  for po in('RB','QB'):
    a=t[t.pos==po].groupby(['opp','game_date']).ryd.sum().reset_index().sort_values('game_date');a['al']=a.groupby('opp').ryd.transform(lambda s:s.shift().expanding(4).mean());a['rk']=a.groupby('game_date').al.rank() if 0 else np.nan
    # rank against every defense's latest average
    piv=a.pivot(index='game_date',columns='opp',values='al').ffill();rk=piv.rank(axis=1,method='first');t.loc[t.pos==po,'al']=[piv.at[d,o] if o in piv.columns and d in piv.index else np.nan for d,o in zip(t[t.pos==po].game_date,t[t.pos==po].opp)];t.loc[t.pos==po,'rk']=[rk.at[d,o] if o in rk.columns and d in rk.index else np.nan for d,o in zip(t[t.pos==po].game_date,t[t.pos==po].opp)]
  O.append(t)
T=pd.concat(O).sort_values('game_date').reset_index(drop=True);T['al']=T.al.fillna(T.groupby('pos').al.transform('mean')).fillna(0)
OUT=[]
for pos,v,mn,st in(('RB','car',7,2),('RB','ryd',7,10),('RB','lng',7,4),('QB','ryd',0,10),('QB','car',0,2),('QB','thr',22,2),('QB','pyd',22,20),('K','kp',0,1)):
  t=T[T.pos==pos].copy();by={'RB':'car','QB':'thr','K':'kp'}[pos];gb=t.groupby('p')
  t['w8']=gb[by].transform(lambda s:s.shift().rolling(8,min_periods=4).mean());t['a8']=gb[v].transform(lambda s:s.shift().rolling(8,min_periods=4).mean());t['a3']=gb[v].transform(lambda s:s.shift().rolling(3,min_periods=3).mean());t=t.dropna(subset=['w8','a8','a3','sp','tot']);t=t[t.w8>=(22 if pos=='QB' else mn)]
  if pos=='QB' and v in('ryd','car'):t=t[t.a8>=(5 if v=='ryd' else 1.5)]
  t=t.sort_values('w8',ascending=False).drop_duplicates(['game_id','posteam']);t['sl']=t.a8*(t.al-t.al.mean())/max(1,t.al.mean())
  X=lambda q:np.column_stack([np.ones(len(q)),q.a8,q.a3,q.sp,q.sp.abs(),q.tot,q.al,q.sl])
  for y in range(2010,2027):
    a=t[(t.season<y)];z=t[t.season==y].copy();b,*_=np.linalg.lstsq(X(a),a[v].values,rcond=None);ea=np.maximum(X(a)@b,.5);e=np.maximum(X(z)@b,.5);res=a[v].values/ea;sz=np.quantile(ea,[1/3,2/3])
    R=[np.sort(res[np.digitize(ea,sz)==i]) for i in range(3)];cdf=lambda L,e_:np.searchsorted(R[np.digitize(e_,sz)],L/e_,side='left')/len(R[np.digitize(e_,sz)])
    L0=[np.floor(e_*np.median(R[np.digitize(e_,sz)]))+.5 for e_ in e];
    for i in(0,1):  # the half number closest to a coin flip
      L0=[min((l-1,l,l+1),key=lambda x:abs(cdf(x,e_)-.5) if x>0 else 9) for l,e_ in zip(L0,e)]
    z['L']=L0
    for n in(0,1,2,3):
      z[f'u{n}']=[cdf(l+n*st/2,e_) for l,e_ in zip(L0,e)];z[f'y{n}']=(z[v].values<z.L+n*st/2).astype(int)
    z['kind']=pos+' '+v;z['val']=z[v];OUT.append(z[['kind','p','game_id','posteam','opp','season','game_date','sp','tot','rk','L','val']+[f'{c}{n}' for n in range(4) for c in 'uy']])
D=pd.concat(OUT);D.to_pickle('/tmp/sm/blend21.pkl')
f=lambda q,n:f"said {100*q[f'u{n}'].mean():.0f} hit {100*q[f'y{n}'].mean():.1f} edge {100*(q[f'y{n}']-q[f'u{n}']).mean():+.1f} back {(q[f'y{n}']*.93/q[f'u{n}'].clip(.05)).mean():.2f}"
for k,q in D.groupby('kind'):print(k,len(q),'all unders',f(q,0))
print()
for k in('RB ryd','RB car','RB lng','QB ryd','QB car'):
  for dn,dm in(('top 4 D',D.rk<=4),('5 to 8',D.rk.between(5,8)),('9 to 24',D.rk.between(9,24)),('worst 8',D.rk>=25)):
    for sn,sm in(('any',D.sp>-99),('underdog 3+',D.sp<=-3),('close',D.sp.abs()<3),('favored 3+',D.sp>=3)):
      q=D[(D.kind==k)&dm&sm];o,w=q[q.season<2019],q[q.season>=2019]
      print(f"{k} {dn:8} {sn:11} {len(q):5} | regular {f(q,0)} | 2 steps {f(q,2)} | 2010-18 {f(o,2)} | 2019-26 {f(w,2)}")
