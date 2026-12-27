"""Can the paid plan give Underdog's closing lines from before the 30 days? Prints totals only."""
import json,collections
from common import api,LEFT
ids=sorted(json.load(open('pastids.json')),key=lambda x:x[1])
for i,t in (ids[5],ids[60],ids[120],ids[-8]):
  d=api(f'/sports/football_nfl/events/{i}/odds/closing',ok404=True,bookmakers='underdog',markets='player_receptions,player_reception_yds,player_rush_yds,player_receptions,player_anytime_td',period='all')
  if not d:print('CLOSE',t[:10],'nothing');continue
  o=[(m['key'],m.get('period'),z) for b in d['bookmakers'] for m in b['markets'] for z in m['outcomes']]
  print('CLOSE',t[:10],'outcomes',len(o),'hidden',sum(bool(z.get('redacted')) for _,_,z in o),'with closing price',sum((z.get('price') is not None) for _,_,z in o),'early',sum(bool(p) for _,p,_ in o),'age hours',sorted(round((z.get('closing_age_seconds') or 0)/3600,1) for _,_,z in o)[::max(1,len(o)//6)],'fields',sorted(o[0][2])[:30] if o else '','has multiplier',sum(z.get('payout_multiplier') is not None for _,_,z in o))
print('CLOSE left',LEFT)
