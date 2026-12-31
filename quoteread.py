"""The only door from the saved price looks to research. Private side only: it takes looks that were already unlocked. No network, no odds asked for.
It trusts no mark: every rule is worked out again here from what was saved, and a side goes through only when nothing is wrong with it. It never raises: whatever it can't read is refused and counted.
  sides, report = read({path: look, or None when it would not open})
sides: every usable side of every good look. 'fresh' is True the first time a price is seen and False when a later look only shows the same price again. A study counts prices(sides), never sides: one price seen in ten looks is one price.
  'age': seconds since the book was last seen with this side. 'update_age': seconds since it last sent the bet at all. When copies of one moment disagree on these, the older one counts and 'older_of' is True.
  A man is his number (player_id), never his name. 'names' lists every spelling that came with it.
report: what was refused and why, and the holes. A hole means nobody looked. It never means the price stood still.
  coverage(looks, games): the looks each game should have had in its last 100 minutes, and the ones that are missing.
  asof(looks, cutoff): what could still be bet at one moment, nothing later and nothing that was taken down before it. A price is what came, never turned into another kind."""
import collections,json,math,re
from datetime import datetime
from decimal import Decimal,InvalidOperation
V=4;SIDE=['price','payout','seen','changed','updated','book_time','bad'];HEAD=['book','market','line_type','player_id','player','team','line'];FIELDS=HEAD+[f'{a}_{b}' for a in('over','under') for b in SIDE]
MARKETS={'player_receptions','player_reception_yds','player_rush_attempts','player_rush_yds','player_rush_reception_yds','player_pass_attempts','player_pass_completions','player_pass_yds'}  # whole game only. Touchdowns, quarters and halves are not in these looks
KINDS={'main','alternate','standard','goblin','demon'};PICKEM={'underdog','prizepicks','betr','sleeper'};WHO=re.compile(r'(espn|nfl):[A-Za-z0-9_.-]+$')
def ts(s):
  try:t=datetime.fromisoformat(s.replace('Z','+00:00'));return t.timestamp() if t.tzinfo else None
  except (AttributeError,TypeError,ValueError,OverflowError):return None
def number(x):  # one way to write a number: 4.5, 4.50 and '4.5' are the same. None when it is not a finite number
  if isinstance(x,bool) or not isinstance(x,(int,float,str)):return None
  try:d=Decimal(str(x).strip())
  except InvalidOperation:return None
  return format(d.normalize()+0,'f') if d.is_finite() and abs(d)<=10**6 else None
fin=lambda x:number(x) is not None
def why(q,book,got):  # what is wrong with one side. Empty: usable. Here nothing may be later than the moment of the look, not by a second
  b={x if isinstance(x,str) else 'no mark' for x in q['bad']} if isinstance(q['bad'],list) else {'no mark'};a,c,u,w=(ts(q[k]) for k in('seen','changed','updated','book_time'))
  if a is None or u is None or any(q[k] is not None and t is None for k,t in(('changed',c),('book_time',w))):b.add('no_time')
  if any(t is not None and t>got for t in(a,c,u,w)):b.add('future')
  if a is not None and u is not None and a<u-1:b.add('gone')
  if a is not None and (c is not None and c>a+1 or u is not None and a>u+1):b.add('order')
  if book in PICKEM:n=number(q['payout']);ok=q['price'] is None and n is not None and Decimal(n)>0
  else:ok=q['payout'] is None and type(q['price']) is int and 100<=abs(q['price'])<=10**6
  if not ok:b.add('no_price')
  return b
def rows(g,R):  # the readable rows of one game, with the number written one way
  O=[]
  for r in g['rows'] if isinstance(g.get('rows'),list) else [None]:
    if not isinstance(r,list) or len(r)!=len(FIELDS):R['row: broken']+=1;continue
    d=dict(zip(FIELDS,r))
    if any(not isinstance(d[k],str) or not d[k] for k in('book','market','player')) or d['team'] is not None and not isinstance(d['team'],str):R['row: broken']+=1;continue
    if d['market'] not in MARKETS or d['line_type'] not in KINDS:R['row: not a bet we keep']+=1;continue
    if not isinstance(d['player_id'],str) or not WHO.match(d['player_id']):R['row: no player number']+=1;continue
    d['line']=number(d['line'])
    if d['line'] is None:R['row: no number']+=1;continue
    O.append(d)
  return O
def files(looks,R):  # -> good looks, what became of every look by run and number, ends
  ran=collections.defaultdict(dict);ends={};same=collections.defaultdict(list);good=[]
  for path,o in sorted(looks.items(),key=lambda z:str(z[0])):
    if not isinstance(o,dict):R['file: would not open']+=1;continue
    if o.get('file')!=path:R['file: not under its own name']+=1;continue
    if o.get('v')!=V:R['file: other version']+=1;continue
    if o.get('sport')!='nfl':R['file: other sport']+=1;continue
    u,n=o.get('run'),o.get('n')
    if not isinstance(u,str) or not u:R['file: not a price look']+=1;continue
    if o.get('kind')=='end':
      if type(o.get('looks')) is int and 0<=o['looks']<100000:ends[u]=max(ends.get(u,0),o['looks'])
      else:R['file: broken end']+=1
      continue
    if o.get('kind')!='quotes' or o.get('fields')!=FIELDS or type(n) is not int or not 0<n<100000:R['file: not a price look']+=1;continue
    same[u,n].append((path,o))
  for (u,n),L in same.items():
    try:T={json.dumps({k:v for k,v in o.items() if k!='file'},sort_keys=True) for _,o in L}
    except (TypeError,ValueError):T={1,2}
    if len(T)>1:R['file: one look, two contents']+=len(L);ran[u][n]='two contents';continue  # nobody can say which is right, so none is used
    R['file: the same look twice']+=len(L)-1;path,o=L[0];w=o.get('result') if isinstance(o.get('result'),str) else 'broken';got,asked=ts(o.get('got')),ts(o.get('asked'))
    if w=='ok' and not isinstance(o.get('games'),list):w='broken'
    if w=='ok' and (got is None or asked is None or asked>got):w='its own times are wrong'
    ran[u][n]=w
    if w!='ok':R['look: '+w]+=1;continue
    good.append((got,path,o))
  return good,ran,ends
def read(looks):
  R=collections.Counter();good,ran,ends=files(looks,R);seen=collections.defaultdict(list);ids_=collections.defaultdict(set)
  for got,path,o in good:
    ids=collections.Counter(str(g.get('event')) for g in o['games'] if isinstance(g,dict))
    for g in o['games']:
      if not isinstance(g,dict) or not isinstance(g.get('event'),str) or not g['event']:R['game: broken']+=1;continue
      t=ts(g.get('kickoff'))
      if t is None:R['game: broken']+=1;continue
      if t<=got:R['game: had started']+=1;continue
      D=rows(g,R);key=lambda d:tuple(d[k] for k in('book','market','line_type','player_id','line'));N=collections.Counter(map(key,D));twin=ids[g['event']]>1
      R['game: twice in one look']+=twin
      for d in D:ids_[g['event'],d['player'].strip().lower(),d['team']].add(d['player_id'])
      for d in D:
        two=twin or N[key(d)]>1;R['row: twice in one look']+=N[key(d)]>1
        for s in('over','under'):
          q={f:d[f'{s}_{f}'] for f in SIDE};k=(g['event'],*key(d),s)
          if all(v is None for v in q.values()):R['side: not offered']+=1;b={'not offered'}
          else:
            b=why(q,d['book'],got)
            for x in b:R['side: '+x]+=1
            R['sides refused']+=bool(b)
          seen[k,got].append((bool(b) or two,q,t,(d['player'],d['team'])))  # refused, doubled and missing sides stay in as evidence, so another file can't hide them
  mixed={(ev,i) for (ev,_,_),I in ids_.items() if len(I)>1 for i in I};out=[];first={}  # one name on one team with two numbers: could be one man, so nothing of either is used
  for (k,got),L in sorted(seen.items(),key=lambda z:(z[0][1],str(z[0][0]))):  # by time, then by bet. The order the files came in never matters
    if all(x[0] for x in L):continue
    if (k[0],k[4]) in mixed:R['side: one name, two player numbers']+=1;continue
    A={(x[0],x[1]['price'] if type(x[1]['price']) in(int,type(None)) else str(x[1]['price']),number(x[1]['payout']),str(ts(x[1]['changed'])),x[2]) for x in L}
    if len(A)>1:R['side: two answers for one moment']+=1;continue  # they disagree, so neither is used
    R['side: seen twice at one moment']+=len(L)-1;q,t=L[0][1:3];pay=number(q['payout']);v=(q['price'],pay,ts(q['changed']));S,U=[ts(x[1]['seen']) for x in L],[ts(x[1]['updated']) for x in L]
    e=dict(zip(('event','book','market','line_type','player_id','line','side'),k),names=sorted({x[3][0] for x in L}),team=L[0][3][1] if len({x[3][1] for x in L})==1 else None,price=q['price'],payout=pay,got=got,age=round(got-min(S),1),update_age=round(got-min(U),1),older_of=len({*S})>1 or len({*U})>1,changed=v[2],mins=round((t-got)/60,1),fresh=first.get(k)!=v);first[k]=v;out.append(e)
  holes={u:dict(missing=sorted(set(range(1,max([*L,ends.get(u) or 0])+1))-set(L)),unusable=sorted(n for n,x in L.items() if x!='ok'),ended=u in ends) for u,L in {**{u:{} for u in ends},**ran}.items()}
  return out,dict(refused={k:v for k,v in R.items() if v},usable=len(out),prices=sum(e['fresh'] for e in out),holes=holes)
def prices(sides):return [e for e in sides if e['fresh']]
def asof(looks,cutoff,most=600):  # what could still be bet at one moment -> (sides, report). It starts from the looks themselves, because the usable sides alone don't show when a price was taken down
  # For every game only the last word before the moment counts. That is the newest good look that covers the game: a bet that is refused, taken down, doubled or simply not in it any more is gone, however good its older price was
  # most: a last look older than this many seconds says nothing about the moment. So does a moment at or after kickoff, by any look's kickoff time up to then
  C=collections.Counter();R=collections.Counter();good,_,_=files(looks,R);last={};kick=collections.defaultdict(set)
  sides,_=read(looks)
  for got,path,o in good:
    if got>cutoff:continue
    for g in o['games']:
      if isinstance(g,dict) and isinstance(g.get('event'),str) and g['event']:
        last[g['event']]=max(last.get(g['event'],0),got);t=ts(g.get('kickoff'));kick[g['event']].add(t)
  newest=max([got for got,_,_ in good if got<=cutoff],default=0);out=[]
  for ev in last:
    if None in kick[ev] or min(kick[ev])<=cutoff:C['games: started, or no kickoff time']+=1;last[ev]=None
    elif newest>last[ev]:C['games: not in the newest look any more']+=1;last[ev]=None
    elif cutoff-last[ev]>most:C['games: last look too old']+=1;last[ev]=None
  for e in sides:
    if e['got']>cutoff:continue
    if last.get(e['event'])==e['got']:out.append(dict(e,look_age=round(cutoff-e['got'],1)))
  C['sides']=len(out);return out,dict(C)
def coverage(looks,games,first=100,every=5,slack=2.5):  # games: {event: kickoff in seconds}, from the schedule, not from the looks. The watcher should look every 5 minutes in the last 100
  R=collections.Counter();good,ran,_=files(looks,R);O={}
  for ev,t in games.items():
    G=sorted((t-got)/60 for got,_,o in good if 0<t-got<=first*60 and any(isinstance(g,dict) and g.get('event')==ev for g in o['games']))[::-1];absent=sum(0<t-got<=first*60 for got,_,o in good)-len(G)
    P=[first,*G,0];gap=[(round(a,1),round(b,1)) for a,b in zip(P,P[1:]) if a-b>every+slack]
    O[ev]=dict(looks=len(G),expected=int(first/every),holes=gap,longest=round(max(a-b for a,b in zip(P,P[1:])),1),looks_without_this_game=absent,last_look_minutes_before=round(G[-1],1) if G else None,complete=bool(G) and not gap)
  return O
