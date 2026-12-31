"""Which games are on which day, for the words on the page only. Nothing that picks, grades or sends reads it. No requests: it is handed the list of games run.py already asked for. Every game keeps PropLine's own number, so two games at the same minute stay two games."""
import json
from datetime import datetime,timezone
def ts(s):
  try:t=datetime.fromisoformat(s.replace('Z','+00:00'));return (t if t.tzinfo else t.replace(tzinfo=timezone.utc)).timestamp()
  except (AttributeError,TypeError,ValueError,OverflowError):return None
name=lambda e:f"{e['away_team'].split()[-1]} at {e['home_team'].split()[-1]}"  # as the board writes it
good=lambda x:isinstance(x,dict) and ts(x.get('t')) is not None and isinstance(x.get('n'),str)
def real(e):return isinstance(e,dict) and e.get('id') not in(None,'') and all(isinstance(e.get(k),str) and e[k].strip() for k in('home_team','away_team')) and ts(e.get('commence_time')) is not None
def keep(path,lists,now):  # lists: {'nfl': PropLine's games, 'nba': ...}. A sport that didn't answer is not in it, and then its games stay as they were, with their old time
  try:O=json.load(open(path));O=O if isinstance(O,dict) else {}
  except (OSError,ValueError):O={}
  for sp,ev in lists.items():
    if not isinstance(ev,list):continue
    G={};bad=0
    for e in ev:
      if isinstance(e,dict) and e.get('is_outright'):continue
      if not real(e):bad+=1;continue
      i=str(e['id']);x=dict(t=e['commence_time'],n=name(e))
      if i in G and G[i]!=x:bad+=1;continue  # one number, two games
      G[i]=x
    was=O.get(sp);was=was.get('g') if isinstance(was,dict) else {};was=was if isinstance(was,dict) else {}
    bad+=not G and any(good(x) and now<ts(x['t'])<now+36*3600 for x in was.values())  # a list that is suddenly empty with games due is not proof of an empty day
    G.update({i:x for i,x in was.items() if i not in G and good(x) and now-2*86400<ts(x['t'])<=now})  # PropLine stops listing a game when it starts, so those are remembered. One that hasn't started and is gone from the list was called off or moved
    O[sp]=dict(at=int(now),ok=not bad,g={i:x for i,x in G.items() if ts(x['t'])<now+9*86400})  # ok: every entry could be read. If not, the page never says there are no games
  json.dump(O,open(path,'w'),sort_keys=True);return O
def page(O):return {sp:dict(at=x['at'],ok=bool(x.get('ok')),g=[[i,g['t'],g['n']] for i,g in sorted(x['g'].items(),key=lambda z:(ts(z[1]['t']),z[0]))]) for sp,x in O.items() if isinstance(x,dict) and isinstance(x.get('at'),int) and isinstance(x.get('g'),dict) and all(good(g) for g in x['g'].values())}
