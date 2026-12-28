"""Do trends, matchup, weather, injuries and game script, stacked, make the Game story slip better? 2006 to 2026 play by play, stand-in lines, run by hand next to p2006.parquet and inj2009.csv. His ask, Dec 28, 2026."""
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
T0=T.copy()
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

import os
b={y:q[['c','k','t']].mean().prod() for y,q in F.groupby('season')};F['luck']=F.season.map(b)
g0=pd.read_csv('/tmp/g.csv',low_memory=False).set_index('game_id')
F=F[F.game_id.isin(g0.index)].copy();g=g0.loc[F.game_id];F['wind']=np.where(g.roof.isin(['dome','closed']).values,0,g.wind.values);F['temp']=np.where(g.roof.isin(['dome','closed']).values,70,g.temp.values);F['week']=g.week.values;F['date']=g.gameday.values
F['home']=(g.home_team.values==F.posteam.values);F['rest']=np.where(F.home,g.home_rest-g.away_rest,g.away_rest-g.home_rest)
# trends: his last 3 against his last 8
for nm,k,t in(('ct','car','posteam'),('kt','kp','posteam'),('tt','thr','opp')):
  q=T[T.kind==k].set_index(['game_id','posteam']);F[nm]=[ (q.a3.get(z,np.nan)/max(q.a8.get(z,np.nan),.1)) for z in zip(F.game_id,F[t])]
# what the other defense gave up lately: carries to the lead back, kicker points; and throws the favorite's defense faced
D=T[['game_id','posteam','opp','kind','v']].copy();D['date']=g0.gameday.reindex(D.game_id).values;D=D.sort_values('date');D['al']=D.groupby(['opp','kind']).v.transform(lambda s:s.shift().rolling(8,min_periods=4).mean());A_=D.set_index(['game_id','posteam','kind']).al
for nm,k,t in(('ca','car','posteam'),('ka','kp','posteam'),('ta','thr','opp')):F[nm]=[A_.get((a,b_,k),np.nan) for a,b_ in zip(F.game_id,F[t])]
# injuries, ruled out before the game (2009 on)
I=[]
for y in range(2009,2027):
  if os.path.exists(f'inj{y}.csv') and os.path.getsize(f'inj{y}.csv')>1000:
    q=pd.read_csv(f'inj{y}.csv',low_memory=False);I.append(q[q.report_status.isin(['Out','Doubtful'])][['season','week','team','position']])
I=pd.concat(I);fix={'LA':'LA','STL':'LA','SD':'LAC','OAK':'LV'};I['team']=I.team.replace(fix)
cn=I.assign(gr=I.position.map(lambda p:'rb' if p in('RB','FB') else 'wr' if p in('WR','TE') else 'ol' if p in('T','G','C','OL','OT','OG') else 'front' if p in('DT','DE','NT','LB','ILB','OLB','MLB','DL') else 'db' if p in('CB','S','FS','SS','DB') else 'x')).groupby(['season','week','team','gr']).size()
for nm,gr,t in(('i_rb','rb','posteam'),('i_ol','ol','posteam'),('i_front','front','opp'),('i_wr','wr','opp'),('i_db','db','posteam')):F[nm]=[np.nan if y<2009 or y not in set(I.season) else cn.get((y,w,fix.get(z,z),gr),0) for y,w,z in zip(F.season,F.week,F[t])]
FA=F.copy();F=F[(F.sp>=3)&(F.sp<=7)].copy();N_=lambda c:F.groupby('season')[c].transform('median')
P=6.41
def sh(n,m):
  o=[]
  for a,e in((2006,2015),(2016,2026),(2022,2026)):
    q=F[m&F.season.between(a,e)]
    o.append(f"{100*q.h.mean():4.1f}% of {len(q):4}" if len(q)>24 else f'  few {len(q)}   ')
  q=F[m];print(f"  {n:46} {o[0]} | {o[1]} | 2022+ {o[2]} | all {100*q.h.mean():.1f}% of {len(q)}")
print('every game');sh('no filter',F.sp>0)
Fc={'back carrying more lately (10%+)':F.ct>=1.1,'back carrying less lately (10%+)':F.ct<=.9,'other passer throwing more lately (10%+)':F.tt>=1.1,'other passer throwing less lately':F.tt<=.9,'kicker hot lately (20%+)':F.kt>=1.2,'kicker cold lately':F.kt<=.8,
'defense gives up many carries':F.ca>N_('ca'),'defense gives up few carries':F.ca<=N_('ca'),'defense gives up many kicker points':F.ka>N_('ka'),'defense gives up few':F.ka<=N_('ka'),'favorite faces many throws':F.ta>N_('ta'),'favorite faces few throws':F.ta<=N_('ta'),
'wind 15+':F.wind>=15,'wind under 8 or indoors':F.wind<8,'cold, 32 or under':F.temp<=32,'indoors or 60+':F.temp>=60,'favorite at home':F.home,'favorite on the road':~F.home.astype(bool),'more rest':F.rest>=3,'less rest':F.rest<=-3,'total 47 or less':F.tot<=47,'total over 47':F.tot>47,
"favorite's other back out":F.i_rb>=1,"favorite's lineman out":F.i_ol>=1,"other team's front hurt (2+)":F.i_front>=2,"other team's catcher out":F.i_wr>=1,"favorite's defensive back out":F.i_db>=1}
for n,m in Fc.items():sh(n,m)
print('STACKED: how many of these say yes');good=['back carrying more lately (10%+)','other passer throwing more lately (10%+)','kicker hot lately (20%+)','defense gives up many carries','defense gives up many kicker points','favorite faces many throws','wind under 8 or indoors','favorite at home','total 47 or less',"favorite's other back out","other team's front hurt (2+)","favorite's defensive back out"]
F['n']=sum(Fc[k].astype(int) for k in good)
for lo,hi in((0,3),(4,4),(5,5),(6,6),(7,12)):sh(f'{lo} to {hi} of 12',F.n.between(lo,hi))
# learned: every factor at once, learned on one half of the seasons and used on the other
X=pd.DataFrame({'ct':F.ct-1,'tt':F.tt-1,'kt':(F.kt-1).clip(-1,1.5),'ca':F.ca-N_('ca'),'ka':F.ka-N_('ka'),'ta':(F.ta-N_('ta')),'wind':F.wind.fillna(7),'temp':F.temp.fillna(60),'home':F.home,'rest':F.rest,'tot':F.tot,'sp':F.sp,'rb':F.i_rb,'ol':F.i_ol,'front':F.i_front,'wr':F.i_wr,'db':F.i_db,'cL':F.carL,'kL':F.kpL,'tL':F.thrL}).astype(float);X=X.fillna(X.mean());X=(X-X.mean())/X.std();X['one']=1.
def lg(X,y,l=30):
  b=np.zeros(X.shape[1]);R=l*np.eye(len(b));R[-1,-1]=0
  for _ in range(20):p=1/(1+np.exp(-X@b));b+=np.linalg.solve((X*(p*(1-p))[:,None]).T@X+R,X.T@(y-p)-R@b)
  return b
print('LEARNED from all of it, graded on seasons it never saw')
S=F.season.values;y=F.h.values.astype(float);M=X.values;pr=np.zeros(len(F))
for a in(lambda s:s%2==0,lambda s:s%2==1):pr[a(S)]=1/(1+np.exp(-M[a(S)]@lg(M[~a(S)],y[~a(S)])))
F['pr']=pr;F['q']=F.groupby('season').pr.rank(pct=True)
for n,lo,hi in(('worst third',0,.334),('middle third',.334,.667),('best third',.667,1.01),('best tenth',.9,1.01)):sh(n,(F.q>lo)&(F.q<=hi))
ll=lambda p:-(y*np.log(p)+(1-y)*np.log(1-p)).mean();bs=np.array([y[S!=s_].mean() for s_ in S]);print('  miss, learned',round(ll(pr),5),'just the average',round(ll(bs),5))
# more legs: this game's story with another game's story pair, and two stories, same week
F['wk']=F.game_id.str[:7];import itertools as it
print('MORE LEGS, two different games the same week, best games by the learned score first')
for nm,f2,pay in(('5 legs: story + back and passer from another game','p2',20*.986),('6 legs: two stories','h',35*.972)):
  F['p2']=F.c&F.t
  for a,e in((2006,2015),(2016,2026)):
    r=[];z=[]
    for w,q in F[F.season.between(a,e)].groupby('wk'):
      if len(q)<2:continue
      q=q.sort_values('pr',ascending=False);r.append(q.h.iloc[0]&q[f2].iloc[1]);v=[q.h.iloc[i_]&q[f2].iloc[k_] for i_ in range(len(q)) for k_ in range(len(q)) if i_!=k_];z.append(np.mean(v))
    print(f"  {nm:52} {a}-{e}: best two {100*np.mean(r):.1f}% of {len(r)} weeks, any two {100*np.mean(z):.1f}%, needs {100/pay:.1f}")

print('TRY TO BREAK IT: rest')
def line(n,q):print(f"  {n:44} "+' | '.join(f"{a}-{e} {100*q[q.season.between(a,e)].h.mean():4.1f}% of {q.season.between(a,e).sum():3}" for a,e in((2006,2010),(2011,2015),(2016,2020),(2021,2026)))+f" | all {100*q.h.mean():.1f}% of {len(q)}, back carries {100*q.c.mean():.0f} kicker {100*q.k.mean():.0f} throws {100*q.t.mean():.0f}")
for n,lo,hi in(('3 to 5 days more',3,5),('6+ days more (off a bye)',6,20),('1 or 2 more',1,2),('the same',0,0),('1 or 2 less',-2,-1),('3+ less',-20,-3)):line(n,F[F.rest.between(lo,hi)])
print(' other favorites, never looked at:')
for n,m in(('favorite under 3',(FA.sp>0)&(FA.sp<3)),('favorite of 7.5+',FA.sp>7)):
  line(n+', 3+ days more rest',FA[m&(FA.rest>=3)]);line(n+', the rest',FA[m&(FA.rest<3)])
print('TRY TO BREAK IT: the stack')
for k in(5,6,7,8):line(f'{k}+ of 12',F[F.n>=k])
R_=F.assign(n2=F.n+(F.rest>=3)*1);line('8+ of 13 with rest counted',R_[R_.n2>=8]);line('7+ of 12, no rest help',F[(F.n>=7)&(F.rest<3)]);line('rest and 6+ of 12',F[(F.n>=6)&(F.rest>=3)])
print('  leave one reason out, 7+ of the other 11:',{k[:22]:(round(100*F[(F.n-Fc[k].astype(int))>=7].h.mean(),1),int(((F.n-Fc[k].astype(int))>=7).sum())) for k in good})
r_=np.random.default_rng(1);hh=F.h.values.astype(float);se=F.season.values;mk=[(F.n>=k).values for k in(5,6,7,8)]+[m.fillna(False).values.astype(bool) for m in Fc.values()];old=se<2016;real=[min(hh[m&old].mean(),hh[m&~old].mean()) for m in mk if (m&old).sum()>40 and (m&~old).sum()>40];mk=[m for m in mk if (m&old).sum()>40 and (m&~old).sum()>40]
c7=c25=0
for _ in range(2000):
  z=hh.copy()
  for y_ in np.unique(se):i_=np.where(se==y_)[0];z[i_]=r_.permutation(z[i_])
  v=max(min(z[m&old].mean(),z[m&~old].mean()) for m in mk);c7+=v>=max(real);c25+=v>=.252
print(f'  best filter in both halves {100*max(real):.1f}% at worst; shuffled luck does that well {100*c7/2000:.1f}% of the time')
