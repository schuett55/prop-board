"""The order of things for the payout test. An append only log: every line holds its time and the fingerprint of the line before, so nothing can be moved, changed or slipped in later without showing. Every verdict is worked out by walking the log from the top, each step seeing only what is above it.
VERSION 4, FROZEN Dec 29, 2026, before any alternate checkout. Version 2 looked at all entries at once, so standard checks added at the end counted as if they came first (found by the outside audit).
EVENTS
 sitting     entries of one sport captured together, checkouts included. Its standard entries are looked at first.
 chosen      written by the program at once when stage 1 is met: formula, entry IDs, time, fingerprints of the rules. Never rewritten.
 prediction  a blind entry WITHOUT a checkout: page prices in, the chosen formula's payout saved.
 checkout    the payout for one prediction, with the time on the phone's screen.
 void        a prediction dropped before its checkout, with a reason. 3 a sport at most.
STAGE 1, each sport on its own. In a sitting, alternates count only if that sitting has a standard entry and every standard entry in it is right by FEED. They need 3, 4 or 5 picks from different games, and no alternate pick in more than two entries of the log. CHOSEN after a sitting when, from that line and above: 5+ counted entries, sizes 3, 4 and 5, a mixed one, an all alternates one, 2+ days, the newest standard check of 3, of 4 and of 5 picks each right, and exactly one formula right on every counted entry. A tie means more entries. None left: NO FORMULA, for good.
STAGE 2. Alternates can only come in as predictions. A prediction needs a chosen formula and a right standard check of the same sport and day above it, the newest of that day. One of each size, 3, 4 and 5. A checkout needs its prediction above it, and a screen time not before the minute of the prediction. Right on all 3: ACCEPTED. The first wrong one: REJECTED, for good.
SAME SLIP TWICE: a pick is player + stat + direction + exact line + game with its date. The same set of picks with an alternate among them are refused for that sport anywhere in the log, whatever the entry ID, the order, the spelling or the day, dropped predictions too.
PUBLISHED: the log's fingerprint is on the public branch (anchors.txt) after every step. Before anything is added or any verdict is given, every published fingerprint must match this log at its line, and the last one must be the whole log. No match, no going on. A new log cannot start while one is published."""
import json,os,hashlib,collections
from datetime import datetime,timezone,timedelta
import entry
H=lambda s:hashlib.sha256(s.encode()).hexdigest();HERE=os.path.dirname(os.path.abspath(__file__))
rules=lambda:{f:hashlib.sha256(open(os.path.join(HERE,f),'rb').read()).hexdigest() for f in('entry.py','ledger.py','compare.py')}
T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'))
class Stop(Exception):pass
def need(ok,why):
  if not ok:raise Stop(why)
def fresh():return dict(use=[],live=list(entry.F),std={},day={},n=collections.Counter(),chosen=None,pred={},done=[],void=0,verdict=None,ids=set(),due=None,seen=[],combo=set())
def step(S,e):
  """one line of the log on top of what is above it"""
  s=S.setdefault(e['sport'],fresh());k=e['kind'];need(s['due'] is None or k=='chosen','the choice must be saved before anything else');need(s['verdict'] is None,f"{e['sport']} is finished: {s['verdict']}")
  if k in('sitting','prediction'):need(all(entry.game(r) for r in e['rows']),'write the game as Pelicans at Pistons 2026-12-30')
  if k=='sitting':
    D=entry.work(e['rows']);need(D and all(d['actual'] for d in D),'a sitting needs its checkouts');need(len({d['date'] for d in D})==1 and all(d['sport']==e['sport'] for d in D),'one sport and one day a sitting')
    ids=[d['entry'] for d in D];need(len(set(ids))==len(ids) and not set(ids)&s['ids'],'an entry ID was used before')
    A=[d for d in D if not d['alts']];B=[d for d in D if d['alts']];need(not(s['chosen'] and B),'after the choice alternates only come in as predictions');s['ids'].update(ids)
    C=[d['combo'] for d in B];need(len(set(C))==len(C) and not set(C)&s['combo'],'the same slip is in the log already');s['combo'].update(C)
    for d in A:
      need(d['apart'],'standard checks need different games')
    ok=bool(A) and all('FEED' in d['right'] for d in A)
    for d in A:s['std'][d['picks']]='FEED' in d['right']
    if A:s['day'][D[0]['date']]=ok
    for d in B:
      if ok and d['apart'] and d['picks'] in(3,4,5) and all(s['n'][i]<2 for i in d['ids']):s['n'].update(d['ids']);s['use'].append(d);s['live']=[h for h in s['live'] if h in d['right']]
    U=s['use'];W=[]
    if s['chosen']:return
    if U and not s['live']:s['verdict']='NO FORMULA';return
    if len(U)<5:W.append(f'{5-len(U)} more entries')
    if not {3,4,5}<={d['picks'] for d in U}:W.append('sizes 3, 4 and 5')
    if not any(d['alts']<d['picks'] for d in U):W.append('a mixed one')
    if not any(d['alts']==d['picks'] for d in U):W.append('an all alternates one')
    if len({d['date'] for d in U})<2:W.append('a second day')
    if not all(s['std'].get(z) for z in(3,4,5)):W.append('right standard checks of 3, 4 and 5')
    if len(s['live'])>1:W.append('a tie broken between '+' and '.join(s['live']))
    s['seen']=W
    if not W:s['due']=dict(formula=s['live'][0],entries=[d['date']+' '+d['entry'] for d in U])
  elif k=='chosen':
    need(s['due'] is not None,'nothing to choose yet');need(dict(formula=e['formula'],entries=e['entries'])==s['due'],'the saved choice is not what the log above it gives');s['chosen']=e['formula'];s['due']=None
  elif k=='prediction':
    need(s['chosen'],'no formula chosen yet');need(all(not r.get('actual_x') for r in e['rows']),'a prediction must come before its checkout');D=entry.work(e['rows']);need(len(D)==1,'one entry a prediction');d=D[0]
    need(d['sport']==e['sport'] and d['apart'] and d['alts'] and d['picks'] in(3,4,5),'different games, with an alternate, 3 to 5 picks');need(d['entry'] not in s['ids'],'an entry ID was used before');need(s['day'].get(d['date']),'a right standard check of that day must come first');need(all(s['n'][i]<2 for i in d['ids']),'an alternate pick was used twice already')
    need(d['picks'] not in {p['picks'] for p in s['pred'].values()}|{x['picks'] for x in s['done']},'that size is taken');need(abs(e['pred_x']-round(d['f'][s['chosen']][0],2))<1e-9,"the payout is not the chosen formula's");need(d['combo'] not in s['combo'],'the same slip is in the log already');s['combo'].add(d['combo']);s['ids'].add(d['entry']);s['n'].update(d['ids']);s['pred'][d['entry']]=dict(d,rows=e['rows'],t=e['time'],pred_x=e['pred_x'])
  elif k=='checkout':
    p=s['pred'].get(e['entry']);need(p,'no prediction above it');need(T(e['screen'])>=T(p['t']).replace(second=0,microsecond=0),'the screen is older than the prediction');need(T(e['screen'])<=T(e['time'])+timedelta(minutes=1),'the screen is later than the log')
    d=entry.work([dict(r,actual_x=str(e['actual_x'])) for r in p['rows']])[0];del s['pred'][e['entry']];s['done'].append(dict(d,pred_x=p['pred_x']))
    if s['chosen'] not in d['right']:s['verdict']='REJECTED '+s['chosen']
    elif len(s['done'])==3:s['verdict']='ACCEPTED '+s['chosen']
  elif k=='void':need(e['entry'] in s['pred'],'no open prediction');need(s['void']<3,'3 voids used');need(e.get('why'),'say why');s['void']+=1;del s['pred'][e['entry']]
  else:need(False,'unknown line')
REPO,BRANCH='schuett55/prop-board','altlines-trial'
class GitHub:
  """anchors.txt on the public branch: time, lines, fingerprint. Never the log itself"""
  def read(s):
    import subprocess
    r=subprocess.run(['gh','api','-H','Accept: application/vnd.github.raw',f'repos/{REPO}/contents/anchors.txt?ref={BRANCH}'],capture_output=True,text=True);need(r.returncode==0 or '404' in r.stderr+r.stdout,'GitHub could not be read, so nothing goes on');return r.stdout.splitlines() if r.returncode==0 else []
  def add(s,x):
    import subprocess
    g=lambda *a:subprocess.run(['git','-C',HERE,*a],capture_output=True,text=True);f=os.path.join(HERE,'anchors.txt');L=s.read();open(f,'w').write('\n'.join(L+[x])+'\n');g('add','anchors.txt');g('commit','-qm','Log fingerprint','--','anchors.txt');g('push','-q','origin','HEAD:refs/heads/'+BRANCH)
    import time
    for i in range(8):
      if s.read()==L+[x]:return
      time.sleep(3)
    need(False,'the fingerprint did not reach GitHub, publish again before going on')
class Log:
  def __init__(s,f,clock=lambda:datetime.now(timezone.utc),pub=None):s.f=f;s.clock=clock;s.pub=pub or GitHub()
  def lines(s):return open(s.f).read().splitlines() if os.path.exists(s.f) else []
  def check(s,whole=True):
    """the published fingerprints against this log"""
    L=s.lines();A=[(int(a.split()[2]),a.split()[3]) for a in s.pub.read()];last=0
    for n,h in A:need(last<n<=len(L) and H(L[n-1])==h,'this log is not the published one');last=n
    need(not whole or last==len(L),'the newest lines are not published yet')
    return L,last
  def publish(s):
    L,last=s.check(False);s.walk()
    if last<len(L):s.pub.add(f"{s.clock().isoformat(timespec='seconds')} lines {len(L)} {H(L[-1])}")
    s.check()
  def walk(s,L=None):
    S={};prev='start';t=None
    for i,x in enumerate(s.lines() if L is None else L):
      w=json.loads(x);need(w['prev']==prev,f'line {i+1}: something above it was moved, changed or removed');e=w['event'];need(t is None or T(e['time'])>=t,f'line {i+1}: earlier than the line above it');need(e['rules']==rules(),f'line {i+1}: written under other rules');t=T(e['time']);step(S,e);prev=H(x)
    return S,prev,t
  def add(s,**e):
    s.check();L=s.lines();_,prev,_=s.walk(L);mk=lambda e,p:json.dumps(dict(prev=p,event=dict(e,time=s.clock().isoformat(timespec='seconds'),rules=rules())),separators=(',',':'),sort_keys=True);N=[mk(e,prev)];S=s.walk(L+N)[0]  # tried first, written only if it holds
    d=S[e['sport']]['due']
    if d:N.append(mk(dict(kind='chosen',sport=e['sport'],**d),H(N[0])));s.walk(L+N)
    with open(s.f,'a') as g:g.write('\n'.join(N)+'\n');g.flush();os.fsync(g.fileno())
    s.publish()
  def sitting(s,sport,rows):s.add(kind='sitting',sport=sport,rows=rows);return s.say(sport)
  def predict(s,sport,rows):
    s.check();S,_,_=s.walk();need(S.get(sport,fresh())['chosen'],'no formula chosen yet');v=round(entry.work(rows)[0]['f'][S[sport]['chosen']][0],2);s.add(kind='prediction',sport=sport,rows=rows,pred_x=v);return v
  def checkout(s,sport,entry_,x,screen):s.add(kind='checkout',sport=sport,entry=entry_,actual_x=x,screen=screen);return s.say(sport)
  def void(s,sport,entry_,why):s.add(kind='void',sport=sport,entry=entry_,why=why)
  def say(s,sport):
    s.check();d=s.walk()[0].get(sport,fresh());return d['verdict'] or (f"CHOSEN {d['chosen']}, {3-len(d['done'])} blind to go" if d['chosen'] else 'CHOOSING, needs '+', '.join(d['seen'] or ['entries']))
  def head(s):return s.walk()[1]
if __name__=='__main__':
  import sys;L=Log(sys.argv[1]);[print(k,L.say(k),'|',len(L.walk()[0][k]['use']),'entries counted, standing',L.walk()[0][k]['live']) for k in L.walk()[0]];print('fingerprint of the log',L.head())
