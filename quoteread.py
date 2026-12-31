"""The only door from the saved price looks to research. Private side only: it takes looks that were already unlocked. No network, no odds asked for.
It trusts no mark: every rule is worked out again here from what was saved, and a side goes through only when nothing is wrong with it.
  sides, report = read({path: look, or None when it would not open})
sides: every usable side of every good look. 'fresh' is True the first time a price is seen and False when a later look only shows the same price again. A study counts prices(sides), never sides: one price seen in ten looks is one price.
report: what was refused and why, and the holes. A hole means nobody looked. It never means the price stood still."""
import collections,math
from datetime import datetime
from decimal import Decimal,InvalidOperation
SIDE=['price','payout','seen','changed','book_time','bad'];FIELDS=['book','market','line_type','player_id','player','team','line']+[f'{a}_{b}' for a in('over','under') for b in SIDE]
PICKEM={'underdog','prizepicks','betr','sleeper'};AHEAD_OK=5
def ts(s):
  try:t=datetime.fromisoformat(s.replace('Z','+00:00'));return t.timestamp() if t.tzinfo else None
  except (AttributeError,ValueError,OverflowError):return None
def fin(x):
  try:return not isinstance(x,bool) and Decimal(str(x)).is_finite()
  except InvalidOperation:return False
def why(q,book,got):  # what is wrong with one side. Empty: usable
  b=set(q['bad']) if isinstance(q['bad'],list) else {'no mark'};a,c,w=ts(q['seen']),ts(q['changed']),ts(q['book_time'])
  if a is None or (q['changed'] is not None and c is None):b.add('no_time')
  if any(t is not None and t>got+AHEAD_OK for t in(a,c,w)):b.add('future')
  if a is not None and c is not None and c>a+1:b.add('order')
  if book in PICKEM:ok=q['price'] is None and q['payout'] is not None and fin(q['payout']) and Decimal(str(q['payout']))>0
  else:ok=q['payout'] is None and type(q['price']) is int and abs(q['price'])>=100
  if not ok:b.add('no_price')
  return b
def read(looks):
  R=collections.Counter();out=[];ran=collections.defaultdict(dict);ends={};twin=set();good=[]
  for path,o in sorted(looks.items()):
    if not isinstance(o,dict):R['file: would not open']+=1;continue
    if o.get('file')!=path:R['file: not under its own name']+=1;continue
    if o.get('v')!=2:R['file: other version']+=1;continue
    if o.get('kind')=='end':ends[o.get('run')]=o.get('looks');continue
    if o.get('kind')!='quotes' or o.get('fields')!=FIELDS or type(o.get('n')) is not int or not isinstance(o.get('run'),str):R['file: not a price look']+=1;continue
    if o['n'] in ran[o['run']]:R['file: the same look twice']+=1;continue
    ran[o['run']][o['n']]=o.get('result')
    if o.get('result')!='ok':R['look: '+str(o.get('result'))]+=1;continue
    got,asked=ts(o.get('got')),ts(o.get('asked'))
    if got is None or asked is None or asked>got:R['look: its own times are wrong']+=1;ran[o['run']][o['n']]='times';continue
    good.append((got,path,o))
  first={}
  for got,path,o in sorted(good,key=lambda z:z[:2]):
    for g in o['games']:
      t=ts(g.get('kickoff'))
      if t is None or t<=got:R['game: had started']+=1;continue
      N=collections.Counter(tuple(r[:7]) for r in g['rows'])
      for r in g['rows']:
        if len(r)!=len(FIELDS):R['row: broken']+=1;continue
        if N[tuple(r[:7])]>1:R['row: twice in one look']+=1;continue
        d=dict(zip(FIELDS,r))
        if d['line'] is None or not fin(d['line']):R['row: no number']+=1;continue
        for s in('over','under'):
          q={f:d[f'{s}_{f}'] for f in SIDE}
          if all(v is None for v in q.values()):R['side: not offered']+=1;continue
          b=why(q,d['book'],got)
          if b:
            for x in b:R['side: '+x]+=1
            R['sides refused']+=1;continue
          k=(g['event'],d['book'],d['market'],d['line_type'],d['player_id'],d['player'],d['team'],d['line'],s)
          if (k,got) in twin:R['side: seen twice at one moment']+=1;continue
          twin.add((k,got));v=(q['price'],q['payout'],q['changed']);e=dict(zip(('event','book','market','line_type','player_id','player','team','line','side'),k),price=q['price'],payout=q['payout'],got=got,age=round(got-ts(q['seen']),1),changed=ts(q['changed']),mins=round((t-got)/60,1),fresh=first.get(k)!=v);first[k]=v;out.append(e)
  holes={u:dict(missing=sorted(set(range(1,max([*L,ends.get(u) or 0])+1))-set(L)),unusable=sorted(n for n,x in L.items() if x!='ok'),ended=u in ends) for u,L in {**{u:{} for u in ends},**ran}.items()}
  return out,dict(refused=dict(R),usable=len(out),prices=sum(e['fresh'] for e in out),holes=holes)
def prices(sides):return [e for e in sides if e['fresh']]
