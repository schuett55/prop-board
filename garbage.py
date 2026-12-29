"""Do catchers with nothing at the half pick up after it, by the score? Plays 2022 to 2026, no prices. python garbage.py"""
import collections,statistics as st,pandas as pd
NV='https://github.com/nflverse/nflverse-data/releases/download/'
pl=pd.read_parquet(NV+'players/players.parquet');G2={r.pfr_id:r.gsis_id for r in pl.itertuples() if r.pfr_id and r.gsis_id}
R=[]
for y in range(2022,2027):
  p=pd.read_parquet(f'{NV}pbp/play_by_play_{y}.parquet',columns=['game_id','week','season_type','qtr','home_team','away_team','total_home_score','total_away_score','receiver_player_id','complete_pass','yards_gained','receiving_yards','two_point_attempt','pass_attempt','posteam','sack']);p=p[p.season_type=='REG']
  V=collections.defaultdict(float);H={}
  for g,x in p.groupby('game_id'):
    a=x[x.qtr<=2].tail(1).iloc[0];H[g]=(x.week.iloc[0],x.home_team.iloc[0],a.total_home_score-a.total_away_score)
  for r in p[(p.receiver_player_id.notna())&(p.two_point_attempt!=1)].itertuples():
    h=1 if r.qtr<=2 else 2;V[r.game_id,r.receiver_player_id,'t',h]+=1
    if r.complete_pass==1:V[r.game_id,r.receiver_player_id,'c',h]+=1;V[r.game_id,r.receiver_player_id,'y',h]+=r.yards_gained if r.receiving_yards!=r.receiving_yards else r.receiving_yards
  s=pd.read_parquet(f'{NV}snap_counts/snap_counts_{y}.parquet');s=s[(s.game_type=='REG')&(s.offense_snaps>0)&s.position.isin(['WR','TE','RB','FB'])]
  P=collections.defaultdict(list)
  for r in s.sort_values('week').itertuples():
    i=G2.get(r.pfr_player_id)
    if not i or r.game_id not in H:continue
    w,hm,m=H[r.game_id];f=lambda k,h:V.get((r.game_id,i,k,h),0);o=P[i][:]
    P[i].append((f('c',1),f('c',2),f('y',2)))
    if len(o)<3:continue
    av=st.mean(a+b for a,b,_ in o)
    if av<1.5:continue
    R.append(dict(y=y,w=w,g=r.game_id,pos=r.position,lead=m if r.team==hm else -m,av=av,u2=st.mean(b for _,b,_ in o),uy=st.mean(c for *_,c in o),any2=st.mean(b>0 for _,b,_ in o),h1=f('c',1),t1=f('t',1),c2=f('c',2),y2=f('y',2)))
D=pd.DataFrame(R);B=[('down 14+',-99,-14),('down 7-13',-13,-7),('within 6',-6,6),('ahead 7-13',7,13),('ahead 14+',14,99)]
def show(n,q):
  print('==',n)
  for l,a,b in B:
    x=q[(q.lead>=a)&(q.lead<=b)]
    if len(x)<30:print(f'  {l}: {len(x)} few');continue
    print(f"  {l:11} n {len(x):5} usual catches/game {x.av.mean():.2f} | 1+ catch after half {100*(x.c2>0).mean():.1f} (his usual {100*x.any2.mean():.1f}) | catches {x.c2.mean():.2f} usual {x.u2.mean():.2f} = {x.c2.sum()/x.u2.sum():.2f}x | yards {x.y2.sum()/x.uy.sum():.2f}x | beat usual {100*(x.c2>x.u2).mean():.1f}")
Z=D[D.h1==0]
show('NOTHING AT THE HALF, 2022-26',Z)
for y in range(2022,2027):
  print(y,[f"{l} {100*(x.c2>0).mean():.0f}% {x.c2.sum()/x.u2.sum():.2f}x ({len(x)})" for l,a,b in B for x in [Z[(Z.y==y)&(Z.lead>=a)&(Z.lead<=b)]]])
show('  no targets either',Z[Z.t1==0]);show('  had targets',Z[Z.t1>0])
for a,b in((1.5,2.5),(2.5,4),(4,20)):show(f'  usual {a} to {b} catches',Z[(Z.av>=a)&(Z.av<b)])
for q in('WR','TE','RB'):show('  '+q,Z[Z.pos==q])
show('HAD 1+ CATCH AT THE HALF',D[D.h1>0])
for l,a,b in(('down 14-16',-16,-14),('down 17-20',-20,-17),('down 21+',-99,-21)):
  x=Z[(Z.lead>=a)&(Z.lead<=b)];print(l,len(x),round(100*(x.c2>0).mean(),1),round(x.c2.sum()/x.u2.sum(),2))
