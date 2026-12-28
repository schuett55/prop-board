import pandas as pd,numpy as np,itertools,warnings;warnings.filterwarnings('ignore')
C=['game_id','season','game_date','posteam','home_team','spread_line','total_line','rusher_player_id','rush_attempt','rushing_yards','passer_player_id','pass_attempt','sack','two_point_attempt','receiver_player_id','complete_pass','receiving_yards','field_goal_result','extra_point_result']
pos=pd.read_csv('/tmp/st/new_stats_player_week_2026.csv',usecols=['player_id','position'],low_memory=False).drop_duplicates('player_id').set_index('player_id').position.to_dict()
import os,urllib.request
if not os.path.exists('players.csv'):os.system('curl -sL -o players.csv https://github.com/nflverse/nflverse-data/releases/download/players/players.csv')
pl=pd.read_csv('players.csv',low_memory=False);pos.update(dict(zip(pl.gsis_id,pl.position)))
O=[]
for y in range(2016,2027):
  p=pd.read_parquet(f'p{y}.parquet',columns=C) if y<2026 else pd.read_csv('/tmp/st/new_play_by_play_2026.csv.gz',usecols=C,low_memory=False)
  p=p[p.posteam.notna()&p.two_point_attempt.ne(1)];g=p.drop_duplicates('game_id').set_index('game_id');K=['posteam','game_id','game_date']
  pa=p[p.pass_attempt.eq(1)&p.sack.ne(1)&p.passer_player_id.notna()];q=pa.groupby(K+['passer_player_id']).agg(thr=('pass_attempt','size'),cmp=('complete_pass','sum'),pyd=('receiving_yards','sum')).reset_index().rename(columns={'passer_player_id':'p'})
  r=p[p.rush_attempt.eq(1)&p.rusher_player_id.notna()].groupby(K+['rusher_player_id']).agg(car=('rush_attempt','size'),ryd=('rushing_yards','sum')).reset_index().rename(columns={'rusher_player_id':'p'})
  c=pa[pa.receiver_player_id.notna()].groupby(K+['receiver_player_id']).agg(cat=('complete_pass','sum'),cyd=('receiving_yards','sum')).reset_index().rename(columns={'receiver_player_id':'p'})
  k=p.assign(kp=3*p.field_goal_result.eq('made')+p.extra_point_result.eq('good')).groupby(K).kp.sum().reset_index();k['p']=k.posteam+'K'
  t=q.merge(r,how='outer',on=K+['p']).merge(c,how='outer',on=K+['p']).fillna(0);t['pos']=t.p.map(pos);t=t[t.pos.isin(['QB','RB','WR','TE','FB','HB'])];t=pd.concat([t,k.assign(pos='K')]).fillna(0).sort_values('game_date')
  V=['thr','cmp','pyd','car','ryd','cat','cyd','kp']
  gb=t.groupby('p')
  for v in V:t['a_'+v]=gb[v].transform(lambda s:s.shift().rolling(8,min_periods=4).mean());t['b_'+v]=gb[v].transform(lambda s:s.shift().rolling(3,min_periods=3).mean())
  G=g.loc[t.game_id];h=t.posteam.values==G.home_team.values;t['sp']=np.where(h,1,-1)*G.spread_line.values;t['tot']=G.total_line.values;t['season']=y;O.append(t.dropna(subset=['a_kp','b_kp','sp','tot']))
T=pd.concat(O).reset_index(drop=True)
# who a line would go up on: his team's lead man at the spot, by his last 8
role={}
def lead(ps,by,least,n):
  q=T[T.pos.isin(ps)&(T[by]>=least)].copy();q['r']=q.groupby(['game_id','posteam'])[by].rank(ascending=False,method='first');return q[q.r==n]
S={'QB':(lead(['QB'],'a_thr',18,1),['thr','cmp','pyd']),'RB':(lead(['RB','HB','FB'],'a_car',7,1),['car','ryd','cat','cyd']),'WR1':(lead(['WR'],'a_cyd',30,1),['cat','cyd']),'WR2':(lead(['WR'],'a_cyd',22,2),['cat','cyd']),'TE':(lead(['TE'],'a_cyd',18,1),['cat','cyd']),'K':(T[T.pos=='K'],['kp'])}
R=T.drop_duplicates(['game_id','posteam'])[['game_id','posteam','season','sp']].reset_index(drop=True);ix={k:i for i,k in enumerate(zip(R.game_id,R.posteam))};L={}
for ro,(q,vs) in S.items():
  for v in vs:
    A=np.column_stack([np.ones(len(q)),q['a_'+v],q['b_'+v],q.sp,q.sp.abs(),q.tot]);b,*_=np.linalg.lstsq(A,q[v].values,rcond=None);e=A@b;o=np.zeros(len(q))
    for y in q.season.unique():
      m=(q.season==y).values;c=min(np.linspace(-.25,.25,101),key=lambda c:abs((q[v].values[m]>e[m]*(1+c)).mean()-.5));o[m]=q[v].values[m]>e[m]*(1+c)
    a=np.full(len(R),np.nan);a[[ix[z] for z in zip(q.game_id,q.posteam)]]=o;L[ro,v]=a
opp={};[opp.setdefault(z,[]).append(i) for i,z in enumerate(R.game_id)];J=np.array([next((j for j in opp[z] if j!=i),-1) for i,z in enumerate(R.game_id)]);ok=J>=0
NM={('QB','thr'):'QB attempts',('QB','cmp'):'QB completions',('QB','pyd'):'QB pass yards',('RB','car'):'back carries',('RB','ryd'):'back rush yards',('RB','cat'):'back catches',('RB','cyd'):'back rec yards',('K','kp'):'kicker',**{(w,'cat'):f'{n} catches' for w,n in(('WR1','top WR'),('WR2','2nd WR'),('TE','TE'))},**{(w,'cyd'):f'{n} yards' for w,n in(('WR1','top WR'),('WR2','2nd WR'),('TE','TE'))}}
cols=[('A',)+k for k in L]+[('Z',)+k for k in L];M=np.array([L[c[1:]] if c[0]=='A' else np.where(ok,L[c[1:]][np.where(ok,J,0)],np.nan) for c in cols]);H=(M==1);P=~np.isnan(M);ses=R.season.values;sp=R.sp.values
e1=ses<=2020;e2=(ses>=2021)&(ses<=2025);e3=ses==2026;old=ses<=2025;fav=sp>=3
print('rows',len(R),{c[1:]:round(float(np.nanmean(L[c[1:]])),2) for c in cols[:len(L)]})
cut=lambda s:any(('QB' in [cols[i][1] for i in s if cols[i][0]==t]) and any(cols[i][1] in('WR1','WR2','TE') or cols[i][1]=='RB' and cols[i][2] in('cat','cyd') for i in s if cols[i][0]==t) for t in 'AZ')
name=lambda s:' + '.join(NM[cols[i][1:]] for i in s if cols[i][0]=='A')+' // other: '+' + '.join(NM[cols[i][1:]] for i in s if cols[i][0]=='Z')
nc=len(cols);RES={}
def rate(h,p,m):n=(p&m).sum();return (h&m).sum()/n if n>=150 else np.nan
prev=[((i,),H[i],P[i]) for i in range(nc)]
def grow(z):
  for s in itertools.combinations(range(nc),z):
    if len({cols[i][:2] for i in s})<z or cols[s[0]][0]!='A':continue
    yield s
def scan(z):
  out=[];cache={}
  for s in grow(z):
    if len({cols[i][0] for i in s})<2:continue  # Underdog needs both teams
    k=s[:-1]
    if k not in cache:
      if len(cache)>4000:cache.clear()
      cache[k]=(np.logical_and.reduce(H[list(k)]),np.logical_and.reduce(P[list(k)]))
    h=cache[k][0]&H[s[-1]];p=cache[k][1]&P[s[-1]];out.append((rate(h,p,e1),s,h,p) if z<5 else (rate(h,p,e1),s))
  return out
PAY={3:6.5,4:12,5:20}
for z in(3,4,5):
  o=[x for x in scan(z) if x[0]==x[0]];o.sort(key=lambda x:-x[0]);print(f'\n=== {z} legs: {len(o)} slips tried, by luck {100*.5**z:.1f}%, best picked on 2016-20 only')
  for nm,q in(('NO QB WITH HIS OWN CATCHER',[x for x in o if not cut(x[1])]),('with a QB and his own catcher (gets cut)',[x for x in o if cut(x[1])])):
    print(nm)
    for x in q[:14 if 'NO' in nm else 5]:
      s=list(x[1]);h=np.logical_and.reduce(H[s]);p=np.logical_and.reduce(P[s]);b=rate(h,p,e2);v=rate(h,p,old);f=rate(h,p,old&fav);d=rate(h,p,old&(sp<=-3));t=rate(h,p,e3)
      print(f"  {100*x[0]:4.1f} -> {100*b:4.1f}% | ten years {100*v:4.1f}%, first team favored 3+ {100*f:4.1f}, underdog 3+ {100*d:4.1f}, 2026 {100*t:4.1f} | at full {PAY[z]}x back {v*PAY[z]:.2f} favored {f*PAY[z]:.2f} | {name(x[1])}")
np.savez('all.npz',M=M,ses=ses,sp=sp,cols=np.array(['|'.join(c) for c in cols]))
