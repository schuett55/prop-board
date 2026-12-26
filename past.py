"""Pulls the closing player lines of finished NFL games, one request a game, for testing rules (study.py). Nothing here reaches the app.
Stops when PropLine says FLOOR requests are left, so the board, alerts and live lines keep theirs. Saved locked with the passcode in the "past" branch. The log prints counts only."""
import os,sys,json,gzip,base64,collections
from datetime import datetime,timezone,timedelta
from common import api,lock,unlock,LEFT
F=os.environ.get('PAST_STATE','past/past.json');FLOOR=int(os.environ.get('FLOOR') or 400);MOST=int(os.environ.get('MOST') or 230)
MK='player_anytime_td,player_1st_td,player_pass_attempts,player_pass_completions,player_pass_yds,player_pass_interceptions,player_pass_tds,player_longest_completion,player_rush_attempts,player_rush_yds,player_rush_longest,player_rush_reception_yds,player_receptions,player_reception_yds,player_reception_longest,player_kicking_points,player_field_goals_made,player_extra_points_made,player_tackles_assists,player_solo_tackles,player_assists,player_sacks,player_pass_rush_yds,spreads,totals'
SKIP={'prizepicks','sleeper','dabble','parlayplay','pick6','betr'}
T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'))
def compact(d):  # [book, bet, player, number, over price, under price]. A yes-only price has no number or no under
  t0=T(d['commence_time']);o=[]
  for b in d.get('bookmakers') or []:
    if b['key'] in SKIP:continue
    for m in b['markets']:
      if T(m['last_update'])>t0+timedelta(seconds=120) or m['key']=='h2h':continue
      mk=m['key']+(f"@{m['period']}" if m.get('period') else '')
      if m.get('period') not in(None,'q1','h1'):continue
      x=collections.defaultdict(dict)
      for z in m['outcomes']:
        p=z.get('description') or z['name'];n=z['name']
        if n in('No',):continue
        s='u' if n=='Under' else 'o'
        if m['key'] in('spreads','totals'):p=n if m['key']=='spreads' else 'total'
        pt=z.get('point')
        if n not in('Over','Under') and pt is None and n[:1].isdigit() and '+' in n[:5]:pt=float(n.split('+')[0])-.5;s='m'  # "3+ catches"
        v=z.get('payout_multiplier') if b['key']=='underdog' else z['price']
        x[p,pt][s]=v
      for (p,pt),v in x.items():
        if 'm' in v:o.append([b['key'],mk+'+',p,pt,v['m'],None])
        elif 'o' in v:o.append([b['key'],mk,p,pt,v['o'],v.get('u')])
  return dict(t=d['commence_time'],a=d['away_team'],h=d['home_team'],r=o)
def load():
  if not os.path.exists(F):return dict(ids=[],g={})
  return json.loads(gzip.decompress(unlock(json.load(open(F)))))
def main():
  S=load();now=datetime.now(timezone.utc)
  S['ids']=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pastids.json')))  # [event id, kickoff], from PropLine's event id list
  W=sorted((t,i) for i,t in S['ids'] if T(t)<now-timedelta(hours=5) and i not in S['g']);W=[x for p in zip(W[::2],W[1::2][::-1]) for x in p]+(W[-1:] if len(W)%2 else []);n=e=0  # early and late weeks take turns, so any stopping point has both
  for t,i in W[:MOST]:
    if LEFT[0] is not None and LEFT[0]<=FLOOR:break
    d=api(f'/sports/football_nfl/events/{i}/odds',ok404=True,markets=MK,period='all')
    c=compact(d) if d else dict(t=t,r=[]);S['g'][i]=c;n+=1;e+=not c['r']
    if n%25==0:save(S)
  save(S);print(f"Games pulled now {n}, with nothing in them {e}. Saved {sum(bool(g['r']) for g in S['g'].values())} of {len(S['ids'])}. Lines saved {sum(len(g['r']) for g in S['g'].values())}. Requests left {LEFT[0]}, floor {FLOOR}.")
def save(S):os.makedirs(os.path.dirname(F) or '.',exist_ok=True);json.dump(lock(gzip.compress(json.dumps(S,separators=(',',':')).encode())),open(F,'w'))
if __name__=='__main__':main()
