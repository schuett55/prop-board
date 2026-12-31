"""Keeps football prices WITH THEIR TIMES in the last 100 minutes before each kickoff, for research only. STAGING, December 31, 2026. Not on the live app.
It never asks for anything. It is handed the answer the alerts' own 5 minute price check already got, and nothing in the app reads what it saves.
One locked file a look on the `quotes` branch, made once and never replaced. It is locked the way the injury looks are: what is here can only lock, the key that opens it is in the private project.
What is kept: kickoff as it was listed, and for each book the number, both prices, when the book was last seen with it and when it changed. Prices stay as they came: American odds as whole numbers, a pick'em payout as exact text, never one turned into the other.
A side that was not offered stays empty. A price without a time is kept without a time. Games that had started when the answer came in are left out.
Whatever goes wrong in here stays in here. Saving runs in the background. The public log shows counts only."""
import base64,json,os,threading,time,urllib.error
from datetime import datetime,timezone
from decimal import Decimal
import injlog,nbastatus
from common import LEFT
ON=os.environ.get('QUOTE_LOG')=='on' and injlog.PUB is not None;BRANCH=os.environ.get('QUOTE_BRANCH','quotes');AHEAD=100*60;MOST=60
WANT={'player_receptions','player_reception_yds','player_rush_attempts','player_rush_yds','player_rush_reception_yds','player_pass_attempts','player_pass_completions','player_pass_yds'}  # all of them are in the alerts' own price check already. Touchdowns are not
PICKEM={'underdog','prizepicks','betr','sleeper'}
FIELDS=['book','market','line_type','player_id','player','team','line','over','under','over_seen','under_seen','over_changed','under_changed','over_payout','under_payout','off']  # off: the book had taken the bet down
M=threading.Lock();WAIT=[];N=dict(saved=0,failed=0,dropped=0,errors=0,refused=0);T=dict(n=0,job=None,stop=False);iso=injlog.iso
num=lambda x:x if type(x) is int else int(x) if isinstance(x,float) and x==int(x) else None
txt=lambda x:None if x is None else format(Decimal(str(x)),'f')
def look(O,asked,got):  # the answer as it came, cut down to what is needed
  o=dict(v=1,kind='quotes',sport='nfl',asked=iso(asked),got=iso(got),fields=FIELDS,games=[],count=dict(events=0,rows=0,both=0,no_time=0,one_sided=0,odd=0))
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
          k=(b['key'],m['key'],m.get('line_type'),x.get('player_id'),who,x.get('player_team'),txt(x.get('point')));r=R.setdefault(k,dict(off=0))
          if s in r:C['odd']+=1;r['twice']=1;continue  # two prices for one side at once: marked, neither is chosen
          p=num(x.get('price'));r[s]=p if p is not None and abs(p)>=100 and b['key'] not in PICKEM else None
          r[s+'_payout']=txt(x.get('payout_multiplier')) if b['key'] in PICKEM else None
          r[s+'_seen']=x.get('last_seen_at');r[s+'_changed']=x.get('last_change_at') or x.get('book_updated_at');r['off']|=int(bool(m.get('suspended_at')))
          C['no_time']+=not x.get('last_seen_at')
    rows=[[*k,r.get('over'),r.get('under'),r.get('over_seen'),r.get('under_seen'),r.get('over_changed'),r.get('under_changed'),r.get('over_payout'),r.get('under_payout'),2 if r.get('twice') else r['off']] for k,r in sorted(R.items(),key=lambda z:str(z[0]))]
    o['games'].append(dict(event=str(d.get('id')),kickoff=iso(t),away=d.get('away_team'),home=d.get('home_team'),rows=rows));C['events']+=1;C['rows']+=len(rows);C['both']+=sum(r[7] is not None and r[8] is not None for r in rows)
  o['result']='ok' if o['games'] else 'no game close';return o
def saw(O,asked):  # right after the price check. Never raises, never waits
  if not ON:return
  try:
    got=time.time();o=look(O,asked,got)
    if o['result']=='no game close':return
    N['failed']+=o['result']=='failed';T['n']+=1;d=datetime.fromtimestamp(got,nbastatus.ET);o['run']=injlog.RUN;o['n']=T['n'];o['left']=LEFT[0]
    o['file']=f"{d:%Y/%m/%d}/nfl-{datetime.fromtimestamp(got,timezone.utc):%Y%m%dT%H%M%SZ}-{injlog.RUN}-{T['n']}.json"
    with M:
      if len(WAIT)>=MOST:N['dropped']+=1;return
      WAIT.append(dict(o=o,b=None,no=0))
    if T['job'] is None or not T['job'].is_alive():T['job']=threading.Thread(target=send,daemon=True);T['job'].start()
  except Exception:N['errors']+=1
def put(w):  # True only when the file is known to be there
  f=w['o']['file']
  try:injlog.urllib.request.urlopen(injlog.urllib.request.Request(f'https://api.github.com/repos/{injlog.REPO}/contents/{f}',data=json.dumps(dict(message='Price look',branch=BRANCH,content=base64.b64encode(w['b']).decode())).encode(),method='PUT',headers={'Authorization':'Bearer '+os.environ.get('GH_TOKEN',''),'Accept':'application/vnd.github+json','User-Agent':'prop-board'}),timeout=30).read();return True
  except urllib.error.HTTPError as e:
    if e.code==422:w['no']=9  # the name is taken or not liked. Nothing is ever written over
    raise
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
def done():
  if not ON:return
  try:
    j=T['job']
    if j is not None:j.join(60)
    if j is None or not j.is_alive():send(time.time()+120)
  except Exception:N['errors']+=1
  print('Price looks saved:',N['saved'],'| failed looks:',N['failed'],'| refused:',N['refused'],'| NOT SAVED:',len(WAIT)+N['dropped'],'| errors:',N['errors'])
