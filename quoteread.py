"""The only door from the saved price looks to research. Private side only: it takes looks that were already unlocked. No network, no odds asked for.
It trusts no mark: every rule is worked out again here from what was saved, and a side goes through only when nothing is wrong with it. It never raises: whatever it can't read is refused and counted.
  sides, report = read({path: look, or None when it would not open})
sides: every usable side of every good look. 'fresh' is True the first time a price is seen and False when a later look only shows the same price again. A study counts prices(sides), never sides: one price seen in ten looks is one price.
  'age': seconds since the book was last seen with this side. 'update_age': seconds since it last sent the bet at all. A study sets its own limit on both.
report: what was refused and why, and the holes. A hole means nobody looked. It never means the price stood still."""
import collections,math
from datetime import datetime
from decimal import Decimal,InvalidOperation
V=3;SIDE=['price','payout','seen','changed','updated','book_time','bad'];HEAD=['book','market','line_type','player_id','player','team','line'];FIELDS=HEAD+[f'{a}_{b}' for a in('over','under') for b in SIDE]
PICKEM={'underdog','prizepicks','betr','sleeper'};AHEAD_OK=5
def ts(s):
  try:t=datetime.fromisoformat(s.replace('Z','+00:00'));return t.timestamp() if t.tzinfo else None
  except (AttributeError,TypeError,ValueError,OverflowError):return None
def number(x):  # one way to write a number: 4.5, 4.50 and '4.5' are the same. None when it is not a finite number
  if isinstance(x,bool) or not isinstance(x,(int,float,str)):return None
  try:d=Decimal(str(x).strip())
  except InvalidOperation:return None
  return format(d.normalize()+0,'f') if d.is_finite() and abs(d)<=10**6 else None
fin=lambda x:number(x) is not None
def why(q,book,got):  # what is wrong with one side. Empty: usable
  b={x if isinstance(x,str) else 'no mark' for x in q['bad']} if isinstance(q['bad'],list) else {'no mark'};a,c,u,w=(ts(q[k]) for k in('seen','changed','updated','book_time'))
  if a is None or u is None or (q['changed'] is not None and c is None):b.add('no_time')
  if any(t is not None and t>got+AHEAD_OK for t in(a,c,u,w)):b.add('future')
  if a is not None and u is not None and a<u-1:b.add('gone')
  if a is not None and c is not None and c>a+1:b.add('order')
  if book in PICKEM:n=number(q['payout']);ok=q['price'] is None and n is not None and Decimal(n)>0
  else:ok=q['payout'] is None and type(q['price']) is int and 100<=abs(q['price'])<=10**6
  if not ok:b.add('no_price')
  return b
def rows(g,R):  # the readable rows of one game, with the number written one way
  O=[]
  for r in g['rows'] if isinstance(g.get('rows'),list) else [None]:
    if not isinstance(r,list) or len(r)!=len(FIELDS):R['row: broken']+=1;continue
    d=dict(zip(FIELDS,r))
    if any(not isinstance(d[k],str) or not d[k] for k in('book','market','player')) or any(d[k] is not None and not isinstance(d[k],str) for k in('line_type','player_id','team')):R['row: broken']+=1;continue
    d['line']=number(d['line'])
    if d['line'] is None:R['row: no number']+=1;continue
    O.append(d)
  return O
def read(looks):
  R=collections.Counter();ran=collections.defaultdict(dict);ends={};good=[];seen=collections.defaultdict(list)
  for path,o in sorted(looks.items(),key=lambda z:str(z[0])):
    if not isinstance(o,dict):R['file: would not open']+=1;continue
    if o.get('file')!=path:R['file: not under its own name']+=1;continue
    if o.get('v')!=V:R['file: other version']+=1;continue
    u,n=o.get('run'),o.get('n')
    if not isinstance(u,str):R['file: not a price look']+=1;continue
    if o.get('kind')=='end':
      if type(o.get('looks')) is int and 0<=o['looks']<100000:ends[u]=max(ends.get(u,0),o['looks'])
      else:R['file: broken end']+=1
      continue
    if o.get('kind')!='quotes' or o.get('fields')!=FIELDS or type(n) is not int or not 0<n<100000:R['file: not a price look']+=1;continue
    if n in ran[u]:R['file: the same look twice']+=1;continue
    w=o.get('result') if isinstance(o.get('result'),str) else 'broken';got,asked=ts(o.get('got')),ts(o.get('asked'))
    if w=='ok' and not isinstance(o.get('games'),list):w='broken'
    if w=='ok' and (got is None or asked is None or asked>got):w='its own times are wrong'
    ran[u][n]=w
    if w!='ok':R['look: '+w]+=1;continue
    good.append((got,path,o))
  for got,path,o in good:
    ids=collections.Counter(str(g.get('event')) for g in o['games'] if isinstance(g,dict))
    for g in o['games']:
      if not isinstance(g,dict) or not isinstance(g.get('event'),str) or not g['event']:R['game: broken']+=1;continue
      if ids[g['event']]>1:R['game: twice in one look']+=1;continue
      t=ts(g.get('kickoff'))
      if t is None:R['game: broken']+=1;continue
      if t<=got:R['game: had started']+=1;continue
      D=rows(g,R);N=collections.Counter(tuple(d[k] for k in HEAD) for d in D)
      for d in D:
        h=tuple(d[k] for k in HEAD)
        if N[h]>1:R['row: twice in one look']+=1;continue  # also 4.5 next to 4.50. Neither is chosen
        for s in('over','under'):
          q={f:d[f'{s}_{f}'] for f in SIDE}
          if all(v is None for v in q.values()):R['side: not offered']+=1;continue
          b=why(q,d['book'],got)
          for x in b:R['side: '+x]+=1
          R['sides refused']+=bool(b)
          seen[(g['event'],*h,s),got].append((bool(b),q,t))  # a refused one still counts as an answer for that moment
  out=[];first={}
  for (k,got),L in sorted(seen.items(),key=lambda z:(z[0][1],str(z[0][0]))):  # by time, then by bet. The order the files came in never matters
    if all(x[0] for x in L):continue
    A={(x[0],x[1]['price'] if type(x[1]['price']) in(int,type(None)) else str(x[1]['price']),number(x[1]['payout']),str(x[1]['changed']),x[2]) for x in L}
    if len(A)>1:R['side: two answers for one moment']+=1;continue  # they disagree, so neither is used
    R['side: seen twice at one moment']+=len(L)-1;_,q,t=L[0];pay=number(q['payout']);v=(q['price'],pay,ts(q['changed']))
    e=dict(zip(('event',*HEAD,'side'),k),price=q['price'],payout=pay,got=got,age=round(got-ts(q['seen']),1),update_age=round(got-ts(q['updated']),1),changed=ts(q['changed']),mins=round((t-got)/60,1),fresh=first.get(k)!=v);first[k]=v;out.append(e)
  holes={u:dict(missing=sorted(set(range(1,max([*L,ends.get(u) or 0])+1))-set(L)),unusable=sorted(n for n,x in L.items() if x!='ok'),ended=u in ends) for u,L in {**{u:{} for u in ends},**ran}.items()}
  return out,dict(refused={k:v for k,v in R.items() if v},usable=len(out),prices=sum(e['fresh'] for e in out),holes=holes)
def prices(sides):return [e for e in sides if e['fresh']]
