"""How often a card says Good price while the chance is under what it needs. Counts only. Reads the published board, no odds requests."""
import json,collections
from common import unlock
J=json.loads(unlock(json.load(open('/tmp/board.json'))));BE=.5373;print('QC board',J.get('at'))
for app,D in(('ud',J),('pp',J.get('pp') or {'sports':{}})):
  for sp,S in D['sports'].items():
    C=collections.Counter();be=BE if app=='ud' else .55
    for r in S['rows']:
      if r.get('td') or not r.get('n'):continue
      for s in('o','u'):
        m=r['om'] if s=='o' else r['um'];p=r['f'] if s=='o' else 1-r['f']
        if not m:continue
        k='team' if r.get('tm') else 'early' if r.get('pd') else 'full';v=p*m/be;C['sides']+=1
        if v>=.97:C['say Good price']+=1;C['say Good price, '+k]+=1;C['  under what the card says it needs']+=v<1;C['  under by the whole percent shown']+=round(100*p)<round(100*be/m)
        if r.get('mb'):C['chance uses a moved book']+=1;C['  under 3 books on the exact number, 3+ counted']+=r['n']>=3>r['n']-r['mb'];C['  all books moved']+=r['n']==r['mb']
        if s=='o':C['whole number lines']+=r['l']%1==0 and not r.get('tm')
    print('QC',app,sp,dict(C))
