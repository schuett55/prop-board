"""Pulls every number Underdog posted on finished NFL games, one request a game, for testing (moves.py). Needs PropLine's Hobby plan. Nothing here reaches the app.
Kept small: for each bet, one entry each time the number changed: [hours before kickoff, number, over price, under price, last over price, last under price]. Saved locked in the "past" branch as ud.json. The log prints counts only."""
import os,json,gzip,sys
from datetime import datetime,timezone,timedelta
from common import api,lock,unlock,LEFT
F=os.environ.get('UD_STATE','past/ud.json');FLOOR=int(os.environ.get('FLOOR') or 1500);MOST=int(os.environ.get('MOST') or 230)
MK='player_anytime_td,player_pass_attempts,player_pass_completions,player_pass_yds,player_pass_interceptions,player_pass_tds,player_longest_completion,player_rush_attempts,player_rush_yds,player_rush_longest,player_rush_reception_yds,player_receptions,player_reception_yds,player_reception_longest,player_reception_targets,player_kicking_points,player_field_goals_made,player_tackles_assists,player_solo_tackles,player_sacks,player_pass_rush_yds'
T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'))
def compact(d):
  t0=T(d['commence_time']);O={}
  for b in d.get('bookmakers') or []:
    if b['key']!='underdog':continue
    for m in b['markets']:
      if m.get('period') not in(None,'q1','h1') or (m.get('line_type') or 'main')!='main':continue
      mk=m['key']+(f"@{m['period']}" if m.get('period') else '')
      for o in m['outcomes']:
        if o['name'] not in('Over','Under'):continue
        for s in o.get('snapshots') or []:
          if s.get('point') is None or T(s['recorded_at'])>t0+timedelta(seconds=60):continue
          O.setdefault((o.get('description') or '',mk),{}).setdefault((s['recorded_at'],s['point']),{})[o['name'][0]]=s['price']
  R=[]
  for (p,mk),S in O.items():
    seg=[]
    for (at,pt),x in sorted(S.items()):
      if not seg or seg[-1][1]!=pt:seg.append([round((t0-T(at)).total_seconds()/3600,2),pt,x.get('O'),x.get('U'),x.get('O'),x.get('U')])
      else:
        for i,z in((4,'O'),(5,'U')):
          if z in x:seg[-1][i]=x[z]
          if z in x and seg[-1][i-2] is None:seg[-1][i-2]=x[z]
    # when both a drop and a rise carry the same time stamp the sort keeps them apart, which is fine
    if seg:R.append([p,mk,seg])
  return dict(t=d['commence_time'],a=d['away_team'],h=d['home_team'],r=R)
def load():return json.loads(gzip.decompress(unlock(json.load(open(F))))) if os.path.exists(F) else dict(g={})
def save(S):os.makedirs(os.path.dirname(F) or '.',exist_ok=True);json.dump(lock(gzip.compress(json.dumps(S,separators=(',',':')).encode())),open(F,'w'))
def ids():  # pastids.json plus every NFL game of the last 14 days, oldest first. PropLine drops number history after about 30 days, so this runs weekly
  I={str(i):t for i,t in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pastids.json')))}
  for x in api('/sports/football_nfl/scores',ok404=True,days_from=14) or []:I[str(x['id'])]=x['commence_time']
  return [[i,t] for i,t in sorted(I.items(),key=lambda z:T(z[1]))]
def main():
  S=load();now=datetime.now(timezone.utc);I=ids();W=[i for i,t in reversed(I) if now-timedelta(days=30)<T(t)<now-timedelta(hours=5) and i not in S['g']];n=e=0
  for i in W[:MOST]:
    if LEFT[0] is not None and LEFT[0]<=FLOOR:break
    d=api(f'/sports/football_nfl/events/{i}/odds/history',ok404=True,bookmakers='underdog',markets=MK,period='all',changes_only='true');c=compact(d) if d else dict(t='',r=[]);n+=1;e+=not c['r']
    if c['r']:S['g'][i]=c
    if n==3 and e==3:print('First three games came back empty, stopping.');break
    if n%25==0:save(S)
  save(S);print(f"Games known {len(I)}. Games pulled now {n}, empty {e}. Saved {len(S['g'])}. Bets {sum(len(g['r']) for g in S['g'].values())}, number changes {sum(len(x[2])-1 for g in S['g'].values() for x in g['r'])}. Requests left {LEFT[0]}, floor {FLOOR}.")
if __name__=='__main__':main()
