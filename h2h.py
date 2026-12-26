"""Past seasons for the H2H button. Run by hand each summer: python3 h2h.py CACHEDIR 2026 2027 (last NFL season and last NBA season to include).
Writes h2h.json.gz: for each player, his games against each team. Same counting as engine.py, because it runs engine.py's own loaders. Uses no PropLine requests."""
import sys,os,json,gzip
HERE=os.path.dirname(os.path.abspath(__file__));cache,ny,by=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
src=open(HERE+'/engine.py').read().split('# --- what is needed')[0];O={}
def season(sp,y):
  sys.argv=['engine.py',cache];g={'__name__':'past','__file__':HERE+'/engine.py'};exec(compile(src,'engine.py','exec'),g);g['NFLY']=g['NBAY']=y;g['time'].time=lambda:0  # never refetch a finished season
  g['load_'+sp]()
  if sp=='nfl':  # the roster lists only a traded player's last team, so find his earlier games by name when only one player has it
    import pandas as pd
    k=g['key'];N={}
    for (s,n,t),v in ((q,v) for q,v in g['WHO'].items() if q[0]=='nfl'):N.setdefault(n,set()).add(v[0])
    G=pd.read_parquet(f'{cache}/cache/pbp{y}.parquet',columns=['game_id','game_date','home_team']).drop_duplicates('game_id').set_index('game_id')
    for r in pd.read_parquet(f'{cache}/cache/snap{y}.parquet').itertuples():
      i=N.get(k(r.player),())
      if len(i)==1 and r.game_id in G.index:
        i=next(iter(i));d=str(G.loc[r.game_id].game_date)[:10]
        if d not in g['PLAY'][('nfl',i)]:g['PLAY'][('nfl',i)][d]=(r.opponent,G.loc[r.game_id].home_team==r.team,(round(100*r.offense_pct),round(100*r.defense_pct)),r.team)
    q=pd.read_parquet(f'{cache}/cache/pbp{y}.parquet',columns=['game_date','home_team','posteam','defteam','receiver_player_id','rusher_player_id','passer_player_id']);q['d']=q.game_date.astype(str).str[:10]
    for c in('receiver_player_id','rusher_player_id','passer_player_id'):  # a few names never match the snap list; the plays still say who he faced
      for i,d,t,o,h in q[[c,'d','posteam','defteam','home_team']].dropna().drop_duplicates().itertuples(index=False):
        if d not in g['PLAY'][('nfl',i)]:g['PLAY'][('nfl',i)][d]=(o,h==t,(1,0),t)
  return g
import time;real=time.time
for sp,Y in(('nfl',range(ny-4,ny+1)),('nba',range(by-2,by+1))):
  M=[];mi={};P={};nq=[]
  for y in Y:
    g=season(sp,y);time.time=real;S={}
    for (s,m,i),v in g['STAT'].items():
      if m not in mi:mi[m]=len(M);M.append(m)
      for d,x in v.items():
        if x:S.setdefault((i,d),[]).append([mi[m],g['num'](x)])
    for (s,i),G in g['PLAY'].items():
      for d,(o,h,u,t) in G.items():
        a,b=(1,0) if sp=='nba' else u
        if sp=='nba' and (sp,t,d) not in g['PER'] and d not in nq:nq.append(d)
        z=S.get((i,d),[])
        if z or a or b:P.setdefault(i,{}).setdefault(o,[]).append([d,t,int(a>0),int(b>0),z])
    print(sp,y,'players so far',len(P))
  for q in P.values():
    for v in q.values():v.sort(key=lambda z:z[0])
  O[sp]=dict(m=M,nq=nq,p=P)
with gzip.GzipFile(HERE+'/h2h.json.gz','wb',9,mtime=0) as f:f.write(json.dumps(O,separators=(',',':')).encode())
print('size',os.path.getsize(HERE+'/h2h.json.gz'))
