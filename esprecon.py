"""Esports feed look (his ask, Dec 29, 2026): which titles and player bets have 3+ sportsbooks with both sides. Counts only."""
import re,collections,json
from datetime import datetime,timezone
import common;from common import api,LEFT
DFS={'underdog','prizepicks','betr','sleeper','parlayplay','dabble','pick6','draftkings_pick6','courtside_dfs','chalkboard','boom','ownersbox','vivid_picks','rebet'}
MK=['player_kills','player_headshots','player_deaths','player_assists','player_kills_maps_1_2','player_headshots_maps_1_2','player_kills_maps_1_3','player_headshots_maps_1_3','player_assists_maps_1_2','player_assists_maps_1_3','player_fantasy_points','player_fantasy_points_maps_1_2','player_first_bloods','player_awp_kills_maps_1_2','player_kills_assists','player_kills_assists_maps_1_2','player_kills_map_1','player_kills_map_2','player_kills_map_3','total_kills','kills_handicap']
ev=api('/sports/esports/events') or [];EV={str(e['id']):e for e in ev};now=datetime.now(timezone.utc)
title=lambda e:e.get('tour') or 'title not named'
print('LKN esports matches listed',len(ev),dict(collections.Counter(title(e) for e in ev)))
seen=collections.defaultdict(lambda:collections.defaultdict(dict));bulk=[]
for m in(MK[:11],MK[11:]):
  r=api('/sports/esports/odds',ok404=True,markets=','.join(m),period='all');print('LKN bulk answer',None if r is None else len(r));bulk+=r or []
allm=collections.Counter();soon=sorted((e for e in ev if e['commence_time']>now.strftime('%Y-%m-%dT%H:%M')),key=lambda e:(title(e) not in('CS2','League of Legends','Valorant','Dota 2'),e['commence_time']))[:40]
def add(d):
  e=EV.get(str(d.get('id')),d)
  for b in d.get('bookmakers') or []:
    for m in b['markets']:
      if not m['key'].startswith('player'):continue
      for o in m['outcomes']:
        if o['name'] in('Over','Under') and o.get('price') is not None:seen[title(e),m['key']+('@'+m['period'] if m.get('period') else '')].setdefault((str(d.get('id')),o.get('description'),o.get('point')),{}).setdefault(b['key'],set()).add(o['name'])
[add(d) for d in bulk]
for e in soon:
  r=api(f"/sports/esports/events/{e['id']}/markets",ok404=True);M=r if isinstance(r,list) else (r or {}).get('markets') or (r or {}).get('bookmakers') or []
  for x in re.findall(r'"key": "([a-z0-9_]+)"',json.dumps(M)):allm[title(e),x]+=1
print('LKN market names on the next',len(soon),'matches:',{f'{t}: {k}':n for (t,k),n in sorted(allm.items())})
if not seen:print('LKN no player bets from anyone right now')
for (t,mk),P in sorted(seen.items()):
  bs=lambda v:[b for b,s in v.items() if len(s)==2 and b not in DFS];pl=collections.defaultdict(set);[pl[k[0],k[1]].update(bs(v)) for k,v in P.items()];c=collections.Counter(b+(' both' if len(s)==2 else ' one side') for v in P.values() for b,s in v.items())
  print(f'LKN {t} | {mk}: matches {len({k[0] for k in P})}, players {len(pl)}, players with 3+ sportsbooks two sided {sum(len(v)>=3 for v in pl.values())}, 2 {sum(len(v)==2 for v in pl.values())}, 1 {sum(len(v)==1 for v in pl.values())}, 3+ on the same number {sum(len(bs(v))>=3 for v in P.values())} | {dict(c)}')
print('LKN requests left',LEFT[0])
