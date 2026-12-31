"""Which games are on which day, for the words on the page only. Nothing that picks, grades or sends reads it. No requests: it is handed the list of games run.py already asked for."""
import json,os
from datetime import datetime,timezone
def ts(s):
  try:t=datetime.fromisoformat(s.replace('Z','+00:00'));return (t if t.tzinfo else t.replace(tzinfo=timezone.utc)).timestamp()
  except (AttributeError,TypeError,ValueError):return None
def keep(path,lists,now):  # lists: {'nfl': PropLine's games, 'nba': ...}. A sport that didn't answer is not in it, and then its games stay as they were, with their old time
  try:O=json.load(open(path));O=O if isinstance(O,dict) else {}
  except (OSError,ValueError):O={}
  for sp,ev in lists.items():
    if not isinstance(ev,list):continue
    G={str(e['id']):e['commence_time'] for e in ev if isinstance(e,dict) and e.get('id') and not e.get('is_outright') and e.get('home_team') and e.get('away_team') and ts(e.get('commence_time')) is not None}
    was=(O.get(sp) or {}).get('g') or {}
    G.update({i:t for i,t in was.items() if i not in G and ts(t) is not None and now-2*86400<ts(t)<=now})  # PropLine stops listing a game when it starts, so those are remembered. One that hasn't started and is gone from the list was called off or moved
    O[sp]=dict(at=int(now),g={i:t for i,t in G.items() if ts(t)<now+9*86400})
  json.dump(O,open(path,'w'),sort_keys=True);return O
def page(O):return {sp:dict(at=x['at'],t=sorted(set(x['g'].values()))) for sp,x in O.items() if isinstance(x,dict) and isinstance(x.get('g'),dict)}
