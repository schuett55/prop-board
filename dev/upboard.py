"""The switch as the live board carries it, and that the live page only uses it in its days. Counts only."""
import sys,os,json;sys.path.insert(0,'.');os.environ.setdefault('PROPLINE_KEY','none')
from common import unlock
b=json.loads(unlock(json.load(open('/tmp/board.json'))));f=b.get('flex4');p=(b.get('pp') or {}).get('flex4');ok=f==dict(v=1,pay=7.2,start='2027-01-03',stop='') and not p
print('UP switch',f,'| PrizePicks switch',p,'| RESULT','PASS' if ok else 'FAIL');sys.exit(not ok)
