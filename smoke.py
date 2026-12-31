"""The board that is up: whole, readable, no blank or infinite number in it. Counts only."""
import json,math,sys
from common import unlock
def no(x):raise ValueError('not a number on the board: '+x)
J=json.loads(unlock(json.load(open('/tmp/board.json'))),parse_constant=no);bad=0
for app,D in(('underdog',J),('prizepicks',J.get('pp') or {'sports':{}})):
  if app=='prizepicks' and not J.get('pp'):bad+=1;print('SMOKE no PrizePicks board')
  for sp,S in D['sports'].items():
    R=S['rows'];e=sum(any(v is None or not math.isfinite(v) for v in (r.get('v') or [])) for r in R);g=sum(r.get('gi') is not None and len(S['gl'][r['gi']])!=len(r['v']) for r in R if 'v' in r);t=sum(bool(r.get('v') and r.get('se') and r['se'][1]!=len(r['v'])) for r in R);bad+=e+g+t;print('SMOKE',app,sp,'games',len(S['games']),'lines',len(R),'charts with a bad number',e,'bars and dates that do not match',g,'counts that do not match',t)
print('SMOKE RESULT','PASS' if not bad else 'FAIL');sys.exit(bool(bad))
