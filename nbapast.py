"""NBA version of past.py, hist.py and offs.py: closing lines of every finished game this season (one request a game) and, for the last 30 days, the numbers Underdog and the sportsbooks posted over time (one request a game for both). For testing only (nbastudy.py), nothing here reaches the app.
Saved locked in its own "nbapast" branch, never in "past". The log prints counts only. Stops when PropLine says FLOOR requests are left."""
import os,json,gzip,time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone,timedelta
import past,hist,offs
from common import api,lock,unlock,LEFT,BOOKS
FLOOR=int(os.environ.get('FLOOR') or 1500);D='nbapast';T=past.T;NOW=datetime.now(timezone.utc)
MK='player_points,player_rebounds,player_assists,player_threes,player_steals,player_blocks,player_turnovers,player_points_rebounds_assists,player_points_rebounds,player_points_assists,player_rebounds_assists,player_blocks_steals'
def load(n):
  f=f'{D}/{n}.json';return json.loads(gzip.decompress(unlock(json.load(open(f))))) if os.path.exists(f) else {}
def save(n,S):os.makedirs(D,exist_ok=True);json.dump(lock(gzip.compress(json.dumps(S,separators=(',',':')).encode())),open(f'{D}/{n}.json','w'))
def ids():
  I={str(i):t for i,t in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'nbaids.json')))}
  last=max(I.values())
  for x in api('/sports/basketball_nba/scores',ok404=True,days_from=10) or []:
    if x['commence_time']>last:I[str(x['id'])]=x['commence_time']  # the list in nbaids.json already left out duplicates
  return sorted(((i,t) for i,t in I.items() if T(t)<NOW-timedelta(hours=5)),key=lambda z:T(z[1]))
def run(name,W,one,S,mins):
  t=time.time();n=e=0
  def go(i):
    if time.time()-t>mins*60 or (LEFT[0] is not None and LEFT[0]<=FLOOR):return i,None
    try:return i,one(i)
    except Exception as x:print('skipped one:',type(x).__name__);return i,None
  with ThreadPoolExecutor(8) as P:
    for i,c in P.map(go,W):
      if c is None:continue
      n+=1;S[i]=c;e+=not c.get('r')
      if n%50==0:print(name,n,'left',LEFT[0],flush=True)
  print(f"{name}: wanted {len(W)}, pulled {n}, empty {e}, saved {len(S)}, minutes {(time.time()-t)/60:.1f}, requests left {LEFT[0]}",flush=True)
def main():
  I=ids();C=load('close');H=load('moves')
  def close(i):
    d=api(f'/sports/basketball_nba/events/{i}/odds',ok404=True,markets=MK+',spreads,totals');return past.compact(d) if d else dict(t='',a='',h='',r=[])
  def moves(i):
    d=api(f'/sports/basketball_nba/events/{i}/odds/history',ok404=True,bookmakers=BOOKS,markets=MK,changes_only='true')
    if not d:return dict(t='',a='',h='',r=[],b=[])
    u=hist.compact(d);u['b']=offs.compact(d);return u
  W=[i for i,t in reversed(I) if T(t)>NOW-timedelta(days=30) and i not in H]
  run('closing lines',[i for i,t in I if i not in C],close,C,40);save('close',C)
  run('number history',W,moves,H,45);save('moves',H)
  print('games known',len(I),'closing lines',sum(len(g['r']) for g in C.values()),'Underdog bets with history',sum(len(g['r']) for g in H.values()),'book lines with history',sum(len(g.get('b') or []) for g in H.values()))
if __name__=='__main__':main()
