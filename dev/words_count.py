"""How many sides are called a good price before and after, on the published board. Counts only, no names or prices. python dev/words_count.py BOARD.json"""
import json,sys,collections
from common import unlock
J=json.loads(unlock(json.load(open(sys.argv[1]))));pc=lambda x:int(100*x+.5+1e-9)
for app,D,be,p4 in(('Underdog',J,.5373,12**-.25),('PrizePicks',J.get('pp') or {'sports':{}},.55,10**-.25)):
  for sp,S in D['sports'].items():
    C=collections.Counter()
    for r in S['rows']:
      if not r.get('n'):continue
      for s in 'ou':
        m=r['om'] if s=='o' else r['um'];p=r['f'] if s=='o' else 1-r['f']
        if not m:continue
        C['sides']+=1;old=p*m/be>=.97;v=p*m/p4;new=v>1 and pc(p)>pc(p4/m);C['said good before']+=old;C['of those, under what they need']+=old and v<1;C['say good now']+=new;C['good now but under']+=new and v<=1;C['say close to fair now']+=not new and v>=.97;C['warned: under 3 books on the exact number']+=r['n']-(r.get('mb') or 0)<3
    print('WORDS',app,sp,dict(C))
