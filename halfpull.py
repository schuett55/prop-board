"""Saves the numbers that were up at HALFTIME of finished NFL games (Underdog and the sportsbooks), two requests a game, for testing halfbets.py. Only the last 30 days are there. Locked, in the "halfpast" branch. Counts only in the log."""
import os,json,gzip,time,collections
from datetime import datetime
import pandas as pd
from common import api,lock,unlock,LEFT
import hist
F='halfpast/half.json';FLOOR=int(os.environ.get('FLOOR') or 1800);T=hist.T;NV='https://github.com/nflverse/nflverse-data/releases/download/'
MK='player_reception_yds,player_receptions,player_rush_yds,player_rush_attempts,player_pass_yds,player_pass_attempts,player_pass_completions,player_pass_tds,player_anytime_td,player_rush_reception_yds,player_kicking_points,player_reception_longest,player_rush_longest'
def load():return json.loads(gzip.decompress(unlock(json.load(open(F))))) if os.path.exists(F) else {}
def save(S):os.makedirs('halfpast',exist_ok=True);json.dump(lock(gzip.compress(json.dumps(S,separators=(',',':')).encode())),open(F,'w'))
def clock():  # (away, home, day) -> last play of the 2nd quarter, first of the 3rd
  from lastyear import NICK
  d=pd.read_parquet(NV+'pbp/play_by_play_2026.parquet',columns=['game_id','game_date','away_team','home_team','qtr','time_of_day']);d=d[d.time_of_day.notna()];o={}
  for g,x in d.groupby('game_id'):
    a=x[x.qtr==2].time_of_day;b=x[x.qtr==3].time_of_day
    if len(a) and len(b):o[NICK[x.away_team.iloc[0]],NICK[x.home_team.iloc[0]],x.game_date.iloc[0]]=(g,T(max(a)).timestamp(),T(min(b)).timestamp())
  return o
def keep(d,a,b):
  R=[]
  for bk in d.get('bookmakers') or []:
    for m in bk['markets']:
      lt=m.get('line_type') or 'main'
      if lt=='milestone':continue
      O={}
      for o in m['outcomes']:
        s_={'Over':'O','Under':'U','Yes':'O','No':'U'}.get(o['name'])
        if not s_:continue
        for s in o.get('snapshots') or []:
          t=T(s['recorded_at']).timestamp()
          if s.get('price') is None or not a-360<=t<=b+60:continue
          O.setdefault((o.get('description') or '',s.get('point')),{}).setdefault(round(t-a),{})[s_]=s['price']
      for (p,pt),S in O.items():
        have={};seg=[]
        for t in sorted(S):
          have.update(S[t]);seg.append([t,have.get('O'),have.get('U')])
        R.append([bk['key'],m['key']+(f"@{m['period']}" if m.get('period') else ''),p,pt,seg,int(lt!='main')])
  return R
def main():
  from concurrent.futures import ThreadPoolExecutor
  U=hist.load()['g'];S=load();C=clock();t0=time.time();W=[]
  for i,g in U.items():
    d=pd.Timestamp(g['t']).tz_convert('America/New_York').strftime('%Y-%m-%d');c=C.get((g['a'].split()[-1],g['h'].split()[-1],d))
    if c and i not in S:W.append((i,c,g['t']))
  print('LK games to pull',len(W),'of',len(U))
  def one(w):
    i,c,t=w
    if time.time()-t0>2700 or (LEFT[0] is not None and LEFT[0]<=FLOOR):return i,None
    r=[]
    for bk in('underdog','draftkings,fanduel,betmgm,novig,hardrock,betrivers,bovada,pinnacle,fanatics,thescorebet'):
      d=api(f'/sports/football_nfl/events/{i}/odds/history',ok404=True,bookmakers=bk,markets=MK,period='all',changes_only='true')
      if d:r+=keep(d,c[1],c[2])
    return i,dict(id=c[0],t=t,gap=round(c[2]-c[1]),r=r)
  with ThreadPoolExecutor(3) as P:
    for i,c in P.map(one,sorted(W,key=lambda w:w[2])):
      if c and c['r']:S[i]=c
  save(S);b=collections.Counter(x[0] for g in S.values() for x in g['r']);print('LK saved',len(S),'games, lines',sum(len(g['r']) for g in S.values()),'by book',dict(b),'Underdog kinds',dict(collections.Counter(x[1] for g in S.values() for x in g['r'] if x[0]=='underdog').most_common(24)),'minutes',round((time.time()-t0)/60,1),'requests left',LEFT[0])
if __name__=='__main__':main()
