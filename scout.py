import collections,scoutlib as L
from datetime import datetime
from common import api,LEFT
R=[x for x in api('/sports/esports/scores',days_from=2) or [] if x['tour']=='Dota 2' and x['status']=='final'];ts=lambda x:datetime.fromisoformat(x['commence_time'].replace('Z','+00:00')).timestamp()
M=L.dota_maps(min(map(ts,R)));print('Dota matches finished',len(R),'| maps on the free site',len(M),'| left',LEFT[0]);C=collections.Counter();ok=0
for x in R:
  s=L.series(M,x['away_team'],x['home_team'],ts(x));C[x['tournament'],bool(s)]+=1;ok+=bool(s)
print('PROBE found',ok);[print('PROBE',k,v) for k,v in C.most_common(14)]
print('PROBE leagues',collections.Counter(m.get('league_name') for m in M).most_common(12))
s=next((s for x in R for s in [L.series(M,x['away_team'],x['home_team'],ts(x))] if s),None)
if s:P=L.dota(f"/matches/{s[0]['match_id']}")['players'];print('PROBE players',len(P),'with pro names',sum(bool(p.get('name')) for p in P),'kills',all(isinstance(p.get('kills'),int) for p in P))
