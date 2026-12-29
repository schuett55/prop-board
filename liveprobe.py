"""Does PropLine still hold in-game numbers for finished games? Counts only. python liveprobe.py"""
import json,collections,os
from datetime import datetime,timezone,timedelta
from common import api,LEFT
import hist
S=hist.load()['g'];now=datetime.now(timezone.utc);T=hist.T
W=sorted(S,key=lambda i:T(S[i]['t']),reverse=True);W=[W[1],W[20],W[-8]]
api('/sports/football_nfl/scores',ok404=True,days_from=1);print('LK requests left',LEFT[0])
for i in W:
  for bk in('underdog','draftkings,fanduel,betmgm,novig,hardrock,betrivers,bovada'):
    d=api(f'/sports/football_nfl/events/{i}/odds/history',ok404=True,bookmakers=bk,markets='player_reception_yds,player_receptions,player_rush_yds,player_pass_yds,player_pass_attempts,totals,spreads,h2h',period='all',changes_only='true')
    if not d:print('LK none');continue
    t0=T(d['commence_time']);C=collections.Counter();H=collections.Counter();K=set()
    for b in d.get('bookmakers') or []:
      for m in b['markets']:
        for o in m['outcomes']:
          for s in o.get('snapshots') or []:
            K|=set(s);h=(T(s['recorded_at'])-t0).total_seconds()/3600
            if h>0.02:C[b['key'],m['key'],m.get('period') or 'game',m.get('line_type') or 'main']+=1;H[round(h*2)/2]+=1
    print('LK game',(now-t0).days,'days ago |',bk[:9],'| after kickoff',sum(C.values()),'| by half hour',dict(sorted(H.items())),'| keys',sorted(K));print('LK   ',[(k,v) for k,v in C.most_common(14)])
print('LK requests left',LEFT[0])
