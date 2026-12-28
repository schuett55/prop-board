"""Which PropLine page still has the pick'em apps' lines on finished games. Counts only."""
import past,collections
from common import api,LEFT
S=past.load();W=sorted((g['t'],i) for i,g in S['g'].items() if g['r']);M='player_receptions,player_rush_yds'
for t,i in(W[-3],W[len(W)//2]):
  for p,kw in(('odds/closing',{}),('odds/history',dict(changes_only='true'))):
    d=api(f'/sports/football_nfl/events/{i}/{p}',ok404=True,markets=M,bookmakers='prizepicks,sleeper,dabble,parlayplay,pick6,underdog',**kw)
    print('PROBE',t[:10],p,None if d is None else list(d)[:9],'left',LEFT[0])
    if d:
      B=d.get('bookmakers') or [];print('PROBE  ',{b['key']:sum(len(m['outcomes']) for m in b['markets']) for b in B})
      for b in B[:1]:
        m=b['markets'][0];print('PROBE   market keys',list(m));z=m['outcomes'][0];print('PROBE   outcome keys',list(z),'kinds',{k:type(v).__name__ for k,v in z.items()})
