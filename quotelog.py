"""Keeps football prices WITH THEIR TIMES in the last 100 minutes before each kickoff, for research only. STAGING, December 31, 2026. Not on the live app.
It never asks for anything. It is handed the answer the alerts' own 5 minute price check already got, and nothing in the app reads what it saves.
One locked file a look on the `quotes` branch, made once and never replaced. It is locked the way the injury looks are: what is here can only lock, the key that opens it is in the private project.
What is kept: kickoff as it was listed, and for each book the number, both prices, when the book was last seen with it and when it changed. Prices stay as they came: American odds as whole numbers, a pick'em payout as exact text, never one turned into the other.
A side that was not offered stays empty. Games that had started when the answer came in are left out, and so is a bet whose number is missing or is not a number.
Version 4 (Dec 31, 2026, three outside reviews): every side carries what is wrong with it, see BAD. Nothing wrong is repaired, and quoteread.py, the only door to research, refuses every side with a mark. The book's own time is kept apart from the time the price changed.
Whatever goes wrong in here stays in here. Saving runs in the background. The public log shows counts only."""
import base64,hashlib,json,os,threading,time,urllib.error,urllib.parse
from datetime import datetime,timezone
from decimal import Decimal,InvalidOperation
import injlog,nbastatus
from common import LEFT
ON=os.environ.get('QUOTE_LOG')=='on' and injlog.PUB is not None;BRANCH=os.environ.get('QUOTE_BRANCH','quotes');AHEAD=100*60;MOST=60
WANT={'player_receptions','player_reception_yds','player_rush_attempts','player_rush_yds','player_rush_reception_yds','player_pass_attempts','player_pass_completions','player_pass_yds'}  # all of them are in the alerts' own price check already. Touchdowns are not
PICKEM={'underdog','prizepicks','betr','sleeper'}
SIDE=['price','payout','seen','changed','updated','book_time','bad'];FIELDS=['book','market','line_type','player_id','player','team','line']+[f'{a}_{b}' for a in('over','under') for b in SIDE]
# updated: when the book last sent this bet, whatever side it left out. changed: when PropLine saw this price change. book_time: the book's own clock on it, which says nothing about a change. Most books send none
BAD=dict(off='the book had taken the bet down',gone='the book sent the bet again without this side',twice='two prices for one side at once',no_time='no time, or one that can not be read',future='a time later than our own clock when the answer came',order='changed after it was last seen, or seen after the bet was last sent',no_price='no price we can use',no_id='no player number, so nobody can say who it is')
AHEAD_OK=5  # seconds two clocks may differ
M=threading.Lock();WAIT=[];N=dict(saved=0,failed=0,dropped=0,errors=0,refused=0);T=dict(n=0,job=None,stop=False);iso=injlog.iso
def num(x):  # American odds, a whole number of 100 or more either way. Else None, never an error
  if isinstance(x,bool) or not isinstance(x,(int,float)) or not 100<=abs(x)<=1000000 or x!=int(x):return None  # infinity and NaN fail the range
  return int(x)
def dec(x,least=None):  # a finite number as exact text. Else None
  if x is None or isinstance(x,bool):return None
  try:d=Decimal(str(x).strip())
  except InvalidOperation:return None
  if not d.is_finite() or abs(d)>10**6 or (least is not None and d<=least):return None
  return format(d.normalize()+0,'f')  # 4.50 and 4.5 are one number, written one way
def side(x,m,b,got):  # one side of a bet: what came, and what is wrong with it
  pk=b['key'] in PICKEM;S=nbastatus.ts;p=None if pk else num(x.get('price'));y=dec(x.get('payout_multiplier'),0) if pk else None
  seen,ch,bt=x.get('last_seen_at'),x.get('last_change_at'),x.get('book_updated_at');a,c,u,w=S(seen),S(ch),S(m.get('last_update')),S(bt);bad=set()
  if m.get('suspended_at') or m.get('suspended') or x.get('suspended_at') or x.get('suspended') or b.get('suspended_at'):bad.add('off')
  if a is None or u is None or (ch is not None and c is None) or (bt is not None and w is None):bad.add('no_time')  # without the bet's own last time nobody can say this side was still offered
  if a is not None and u is not None and a<u-1:bad.add('gone')  # PropLine's rule: a side last seen before the bet's last update is no longer offered
  if any(t is not None and t>got+AHEAD_OK for t in(a,c,u,w)):bad.add('future')
  if a is not None and (c is not None and c>a+1 or u is not None and a>u+1):bad.add('order')
  if not x.get('player_id') or not isinstance(x['player_id'],str):bad.add('no_id')
  if (y if pk else p) is None:bad.add('no_price')
  t=lambda v:v if isinstance(v,str) else None
  return dict(price=p,payout=y,seen=t(seen),changed=t(ch),updated=t(m.get('last_update')),book_time=t(bt),bad=bad)
def look(O,asked,got):  # the answer as it came, cut down to what is needed
  o=dict(v=4,kind='quotes',sport='nfl',asked=iso(asked),got=iso(got),fields=FIELDS,games=[],count=dict(events=0,rows=0,both=0,marked=0,no_number=0,one_sided=0,odd=0))
  if O is None:o['result']='failed';return o
  C=o['count']
  for d in O:
    t=nbastatus.ts(d.get('commence_time'))
    if t is None or not got<t<=got+AHEAD:continue
    R={}
    for b in d.get('bookmakers') or []:
      for m in b.get('markets') or []:
        if m.get('key') not in WANT or m.get('period'):continue
        if m.get('line_type')=='milestone':C['one_sided']+=len(m.get('outcomes') or []);continue  # '150+ yards' bets have no other side
        for x in m.get('outcomes') or []:
          s={'over':'over','under':'under'}.get(str(x.get('name')).lower())
          if s is None:C['odd']+=1;continue
          who=x.get('description')
          if not who:C['odd']+=1;continue
          ln=dec(x.get('point'))
          if ln is None:C['no_number']+=1;continue
          k=(b['key'],m['key'],m.get('line_type'),x.get('player_id'),who,x.get('player_team'),ln);r=R.setdefault(k,{})
          if s in r:C['odd']+=1;r[s]['bad'].add('twice');continue  # neither one is chosen
          r[s]=side(x,m,b,got)
    rows=[]
    for k,r in sorted(R.items(),key=lambda z:str(z[0])):
      e=[*k]
      for a in('over','under'):
        q=r.get(a) or dict.fromkeys(SIDE);b_=sorted(q['bad']) if q['bad'] is not None else None;C['marked']+=bool(b_);e+=[q[f] if f!='bad' else b_ for f in SIDE]
      rows.append(e)
    o['games'].append(dict(event=str(d.get('id')),kickoff=iso(t),away=d.get('away_team'),home=d.get('home_team'),rows=rows));C['events']+=1;C['rows']+=len(rows);C['both']+=sum(r[13]==[] and r[20]==[] for r in rows)
  o['result']='ok' if o['games'] else 'no game close';return o
def saw(O,asked):  # right after the price check. Never raises, never waits
  if not ON:return
  try:
    got=time.time()
    try:o=look(O,asked,got)
    except Exception:N['errors']+=1;o=dict(v=4,kind='quotes',sport='nfl',asked=iso(asked),got=iso(got),fields=FIELDS,games=[],count={},result='broken')  # an answer we can't read is written down as that, so it is a known gap
    if o['result']=='no game close':return
    N['failed']+=o['result']=='failed';T['n']+=1;d=datetime.fromtimestamp(got,nbastatus.ET);o['run']=injlog.RUN;o['n']=T['n'];o['left']=LEFT[0]
    o['file']=f"{d:%Y/%m/%d}/nfl-{datetime.fromtimestamp(got,timezone.utc):%Y%m%dT%H%M%SZ}-{injlog.RUN}-{T['n']}.json"
    with M:
      if len(WAIT)>=MOST:N['dropped']+=1;return
      WAIT.append(dict(o=o,b=None,no=0))
    if T['job'] is None or not T['job'].is_alive():T['job']=threading.Thread(target=send,daemon=True);T['job'].start()
  except Exception:N['errors']+=1
def ask(file,data=None):return injlog.urllib.request.urlopen(injlog.urllib.request.Request(f'https://api.github.com/repos/{injlog.REPO}/contents/{file}'+('' if data else '?ref='+urllib.parse.quote(BRANCH)),data=data,method='PUT' if data else 'GET',headers={'Authorization':'Bearer '+os.environ.get('GH_TOKEN',''),'Accept':'application/vnd.github+json','User-Agent':'prop-board'}),timeout=30).read()
def put(w):  # returns only when the file is known to be there, byte for byte. Anything else is an error, and never counts as saved
  f,b=w['o']['file'],w['b'];sha=hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
  try:x=json.loads(ask(f,json.dumps(dict(message='Price look',branch=BRANCH,content=base64.b64encode(b).decode())).encode()));x=x.get('content')
  except urllib.error.HTTPError as e:
    if e.code not in(409,422):raise
    x=json.loads(ask(f))  # the name is taken. Ours from a try whose answer got lost, or something else. Nothing is ever written over
    if x.get('sha')!=sha:w['no']=9
  if not isinstance(x,dict) or x.get('sha')!=sha:raise ValueError('not known to be saved')
def send(until=None):  # oldest first. Stops at the first trouble, the next look tries again
  while not (until and time.time()>until):
    with M:w=next((w for w in WAIT if w['no']<5),None)
    if not w:return
    try:
      if w['b'] is None:w['b']=injlog.shut(w['o'])
      put(w)
    except Exception:
      w['no']+=1
      if w['no']<5:return
      N['refused']+=1
      with M:WAIT[:]=[x for x in WAIT if x is not w]
      continue
    N['saved']+=1
    with M:WAIT[:]=[x for x in WAIT if x is not w]
def end():  # the last file of a run says how many looks there were, so a look that was lost at the end is missed too
  now=time.time();o=dict(v=4,kind='end',sport='nfl',got=iso(now),run=injlog.RUN,looks=T['n'],saved=N['saved']);d=datetime.fromtimestamp(now,nbastatus.ET);o['file']=f"{d:%Y/%m/%d}/nfl-end-{injlog.RUN}.json"
  w=dict(o=o,no=0);w['b']=injlog.shut(o);put(w)
def done():
  if not ON:return
  try:
    j=T['job']
    if j is not None:j.join(60)
    if j is None or not j.is_alive():send(time.time()+120)
    if T['n'] and (j is None or not j.is_alive()):end()
  except Exception:N['errors']+=1
  print('Price looks saved:',N['saved'],'| failed looks:',N['failed'],'| refused:',N['refused'],'| NOT SAVED:',len(WAIT)+N['dropped'],'| errors:',N['errors'])
