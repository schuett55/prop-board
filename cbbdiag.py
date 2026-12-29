import collections,re,json
from datetime import datetime,timezone
from common import api,LEFT
from cbbrecon import MK
now=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M')
def shape(n,R):
  c=collections.defaultdict(collections.Counter)
  for g in R:
    for b in g['bookmakers']:
      for m in b['markets']:
        if m['key'] not in MK:continue
        O=m['outcomes'];nm=sorted({re.sub(r'\d+(\.\d+)?','#',o['name']) if o['name'] in('Over','Under') or re.match(r'^\d',o['name']) else 'other name' for o in O});c[b['key']][(tuple(nm),'line_type='+str(m.get('line_type')),'point' if any(o.get('point') is not None for o in O) else 'no point','suspended' if m.get('suspended_at') else 'open','half' if any(o.get('point') is not None and o['point']%1 for o in O) else 'whole')]+=len(O)
  for b,v in c.items():print('LKN',n,b,dict(v.most_common(4)))
R=[g for g in api('/sports/basketball_ncaab/odds',ok404=True,markets=','.join(MK)) or [] if g['commence_time']>now];shape('no book named:',R)
B='draftkings,thescorebet,courtside,onyx,fliff,fanduel,betmgm,fanatics,hardrock,heritage,jazzsports,unibet_ro,unibet,betrivers,bovada,betonlineag,pinnacle,novig,caesars,underdog'
Q=[g for g in api('/sports/basketball_ncaab/odds',ok404=True,markets=','.join(MK),bookmakers=B) or [] if g['commence_time']>now];shape('books named:',Q);print('LKN games',len(R),len(Q),LEFT[0])
