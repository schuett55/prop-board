"""Live looks at NBA lines 12 hours and 5 minutes before the scheduled tip. Research only, nothing in the app reads this. Protocol draft 2 (NBA_Early_Move_New_Games.md).
A quote counts only when it is PROVEN up at the moment the answer was complete. Every request is written down BEFORE it is made, so a crash still counts it. No write, no request.
python earlylook.py trial 2027-01-02,2027-01-03   only the games of those dates (Eastern), saved apart as a trial, never part of the study. Starts itself again until they are done
python earlylook.py trial check   everything but the request
python earlylook.py report        counts only"""
import collections,gzip,hashlib,json,math,os,re,subprocess,sys,tempfile,time,urllib.request,urllib.parse
from datetime import datetime,timezone
DAYCAP=24;STUDYCAP=1000;RESERVE=1500;ALREADY=1;TRIALCAP=20;SLACK=700;PERHOUR=400;NIGHT=60  # ALREADY: the feasibility request. SLACK and PERHOUR: what the app may use at the same time, from its own logs Dec 26 to 31
H12=12*3600;WIN=dict(cutoff=(-H12-300,-H12+300),closing=(-420,-180));AIM=dict(cutoff=-H12-60,closing=-320);FRESH=300;SKEW=2;CLOCK=5;MOVED=300
MK='player_points,player_rebounds,player_assists,player_threes,player_steals,player_blocks,player_turnovers,player_points_rebounds_assists,player_points_rebounds,player_points_assists,player_rebounds_assists,player_blocks_steals'
BOOKS='underdog,pinnacle,fanduel,draftkings,betmgm,betrivers,fanatics,bovada,betonlineag,novig,hardrock,thescorebet';SAME={'ballybet':'betrivers','unibet':'betrivers','betparx':'betrivers','lowvig':'betonlineag'}
class Bad(Exception):pass
def ts(s):  # a full time with its zone, or None. Never a guess
  if type(s) is not str:return None
  try:t=datetime.fromisoformat(s.replace('Z','+00:00'))
  except ValueError:return None
  return t.timestamp() if t.tzinfo else None
real=lambda v:type(v) in(int,float) and abs(v)<1e9 and v==v
def why_not(m,o,end):  # why this quote is not proven up at `end`, or '' when it is
  s,u=ts(o.get('last_seen_at')),ts(m.get('last_update'))
  if s is None:return 'no last seen time'
  if u is None:return 'no market update time'
  if s>end+SKEW or u>end+SKEW:return 'a time in the future'
  if m.get('suspended_at') is not None:return 'suspended'
  if s<u-1:return "missed its market's latest delivery"
  if end-s>FRESH:return 'last seen over 5 minutes ago'
  return ''
def rows(game,end):  # one game of the answer -> its quotes: [book, stat, player, number, over, under, why not, hours since the last change, multipliers]
  R=[]
  for b in game.get('bookmakers') or []:
    for m in b.get('markets') or []:
      if m.get('period') or (m.get('line_type') or 'main')!='main' or m.get('key') not in MK.split(','):continue
      P=collections.defaultdict(lambda:collections.defaultdict(list))
      for o in m.get('outcomes') or []:
        if o.get('name') in('Over','Under') and type(o.get('description')) is str and o['description'].strip():
          k=o.get('point');P[o['description']][k if real(k) else None].append(o)
      for p,N in P.items():
        for pt,L in N.items():
          O=[o for o in L if o['name']=='Over'];U=[o for o in L if o['name']=='Under']
          if pt is None or not pt>0 or not float(2*pt).is_integer() or float(pt).is_integer():w='not a half number'
          elif len(O)!=1 or len(U)!=1:w='one side missing, or a side twice'
          elif not all(type(o.get('price')) is int and abs(o['price'])>=100 for o in(O[0],U[0])):w='a price that can not be read'
          else:w=why_not(m,O[0],end) or why_not(m,U[0],end)
          g=lambda o,k:o[0].get(k) if len(o)==1 else None;c=[ts(g(x,'last_change_at')) for x in(O,U)];R.append([SAME.get(b['key'],b['key']),m['key'],p,pt,g(O,'price'),g(U,'price'),w,round((end-max(c))/3600,2) if None not in c else None,[g(O,'payout_multiplier'),g(U,'payout_multiplier')] if b['key']=='underdog' else None])
  return R
def observe(fetch,now,look):  # one request -> the saved look. Raises Bad with the reason. The time that counts is when the whole answer was in
  start=now();r=fetch();end=now()
  if r.get('status')!=200:raise Bad(f"answer {r.get('status')}")
  h={k.lower():v for k,v in r['headers'].items()};b=r['body']
  if h.get('content-length','').isdigit() and int(h['content-length'])!=len(b):raise Bad('the answer was cut short')
  try:
    from email.utils import parsedate_to_datetime;srv=parsedate_to_datetime(h['date']).timestamp()
  except Exception:raise Bad('no server time to check the clock against')
  if not start-CLOCK<=srv<=end+CLOCK:raise Bad('our clock and the server differ')
  try:D=json.loads(gzip.decompress(b) if h.get('content-encoding')=='gzip' else b)
  except Exception:raise Bad('the answer could not be read')
  if not isinstance(D,list):raise Bad('not a list of games')
  G={str(e.get('id')):e for e in D if isinstance(e,dict)};out=dict(kind=look['kind'],tips=[look['tip']],start=start,end=end,server=srv,left=int(h['x-daily-remaining']) if h.get('x-daily-remaining','').isdigit() else None,games={},lost={})
  for i,tip in look['games'].items():
    a,z=WIN[look['kind']];e=G.get(i)
    if not tip+a<=start<=end<=tip+z:out['lost'][i]='outside the window'
    elif e is None:out['lost'][i]='game not in the answer'
    elif ts(e.get('commence_time')) is None or abs(ts(e['commence_time'])-tip)>1:out['lost'][i]='tip time changed';out.setdefault('newtip',{})[i]=e.get('commence_time')
    else:out['games'][i]=dict(tip=tip,h=e.get('home_team'),a=e.get('away_team'),q=rows(e,end))
  if not out['games'] and all(w=='outside the window' for w in out['lost'].values()):raise Bad('the answer came outside the window')
  return out
def plan(S,now,until,done=()):  # done: (kind, tip) of every look already saved or tried twice, so a restart never asks again.  S: {game: tip}. The looks whose window is still open and starts before `until`. Same tip, same look
  L=collections.defaultdict(dict)
  for i,t in S.items():
    for k,(a,z) in WIN.items():
      if now<t+z-5 and t+a<until and (k,t) not in done:L[k,t][i]=t
  return [dict(kind=k,tip=t,at=t+AIM[k],last=t+WIN[k][1],first=t+WIN[k][0],games=g) for (k,t),g in sorted(L.items(),key=lambda x:x[0][1]+AIM[x[0][0]])]
day=lambda t:datetime.fromtimestamp(t,timezone.utc).strftime('%Y-%m-%d')  # PropLine's day: it starts at midnight UTC
NIGHTS=[(datetime.fromisoformat(f'2027-01-0{d}T01:00:00-06:00').timestamp(),datetime.fromisoformat(f'2027-01-0{d}T08:00:00-06:00').timestamp()) for d in(3,4)]  # approved Jan 1, 2027 for the trial of January 3 and 4 only: 1 to 8 AM Central those two mornings. Any other night counts in full
def drift(a,b):  # the most the app may have used between two moments, to the second: the full rate, and the night rate only for the part inside those hours. Over seven nights, 10 PM to the first morning board, it used 297 at most
  n=sum(max(0.,min(b,y)-max(a,x)) for x,y in NIGHTS);return (PERHOUR*(max(0.,b-a)-n)+NIGHT*n)/3600
def balance(book,now,left):  # what is surely left, or None. The last reading, less EVERY request tried since, failed ones too, less what the app may have used. A reading from before the reset is no reading
  if not left or not real(left[0]) or type(left[1]) not in(int,float) or not 0<left[1]<4e9 or day(left[1])!=day(now) or left[1]>now+CLOCK:return None
  return left[0]-sum(c['t']>=left[1]-60 for c in book)-SLACK-drift(left[1],now)
def allowed(book,now,left):  # may one more request be made? left: (requests left, when read) or None. Not known means no, right after the reset too
  n=sum(day(c['t'])==day(now) for c in book)
  if n>=DAYCAP:return False,f'day cap of {DAYCAP} reached'
  if len(book)>=TRIALCAP:return False,f'trial cap of {TRIALCAP} reached'  # approved: two days, about 20. Goes when the study is approved
  if len(book)+ALREADY>=STUDYCAP:return False,f'study cap of {STUDYCAP} reached'
  x=balance(book,now,left)
  if x is None:return False,'requests left not known'
  return (True,'') if x-1>=RESERVE else (False,f'under the reserve of {RESERVE}')
def follow(S,hours,now,sleep,fetch,book,claim,save,reading,done=(),say=print):  # book: every claim so far. claim(c): writes it down, False when that failed
  own=None;N=collections.Counter();T0=now()
  for k in plan(S,T0,T0+hours*3600,done):
    for go in range(1+sum((c.get('kind'),c.get('tip'))==(k['kind'],k['tip']) for c in book),3):
      t=now()
      if t<k['at']:sleep(k['at']-t);t=now()
      if t<k['first']:sleep(k['first']-t);t=now()
      if t>k['last']-5:N['missed: too late']+=go==1;break
      L=max((x for x in(own,reading(t)) if balance(book,t,x) is not None),key=lambda x:x[1],default=None);ok,w=allowed(book,t,L)
      if not ok:N['not asked: '+w]+=1;break
      c=dict(t=t,kind=k['kind'],tip=k['tip'],games=sorted(k['games']),try_=go)
      if not claim(c):N['not asked: could not write it down first']+=1;break
      book.append(c);N['requests']+=1
      if not k['first']<=now()<=k['last']-5:N['not asked: the window closed while it was written down']+=1;N['requests']-=1;break  # the last check before it goes out. It stays written down and counts as a try
      try:r=observe(fetch,now,k)
      except Bad as x:N['failed: '+str(x)]+=1;r=None
      except Exception as x:N['failed: '+type(x).__name__]+=1;r=None
      if r:
        if r['left'] is not None:own=(r['left'],r['end'])
        save(r);N['looks saved']+=1;N['games seen']+=len(r['games']);[N.update({'game lost: '+w:1}) for w in r['lost'].values()];break
      sleep(20)
  say('EL',dict(N));return N
def dates(S,D):  # only the games of these Eastern dates
  from zoneinfo import ZoneInfo;return {i:t for i,t in S.items() if datetime.fromtimestamp(t,ZoneInfo('America/New_York')).strftime('%Y-%m-%d') in D}
def finished(looks,book):  # looks: (kind, tip) of the saved ones
  n=collections.Counter((c.get('kind'),c.get('tip')) for c in book);return set(looks)|{k for k,x in n.items() if x>1}
def nap(S,T0,now,limit,done=()):  # -> (seconds to wait before starting again, looks still to come). Never a busy loop: it waits for the next look or the end of this job
  L=plan(S,now,now+4*86400,done)
  return (max(60,min(T0+limit-now,L[0]['at']-900-now)) if L else 0),len(L)
two=lambda q:{(b,m,p):pt for b,m,p,pt,o,u,w,*_ in q if not w and b!='underdog'}
def report(LK,S=None,now=float('inf'),say=print):  # looks -> coverage at both moments, reasons, and what happened to the panel. No direction of any move
  # S: every game that was planned, {game: tip}. A look that was missed counts AGAINST the coverage, it is never left out
  A={};Z={};W=collections.defaultdict(collections.Counter);LOST=collections.defaultdict(dict)
  for r in LK:
    for i,w in r['lost'].items():LOST[r['kind']][i]=w
  for r in LK:
    for i,g in r['games'].items():(A if r['kind']=='cutoff' else Z)[i]=(g,r['end']);[W[r['kind']].update({q[6] or 'proven up':1}) for q in g['q'] if q[0]!='underdog'];[W[r['kind']+', underdog'].update({q[6] or 'proven up':1}) for q in g['q'] if q[0]=='underdog']
  for k,c in W.items():
    if sum(c.values()):say(f'EL {k}: quotes {sum(c.values())}, proven {100*c["proven up"]/sum(c.values()):.1f}%',{a:n for a,n in c.items() if a!='proven up'})
  C=collections.Counter();S={**{i:g['tip'] for i,(g,_) in A.items()},**(S or {})};due=lambda i,k:i in(A if k=='cutoff' else Z) or S[i]+WIN[k][1]<now;miss=lambda i,k:LOST[k].get(i,'no look was saved')
  for k,X in(('cutoff',A),('closing',Z)):
    d=[i for i in S if due(i,k)];C[k+' games due']=len(d);C[k+' games seen']=sum(i in X for i in d);say(f'EL {k} looks: games due {len(d)}, seen',C[k+' games seen'],dict(collections.Counter(miss(i,k) for i in d if i not in X)))
  c=W['cutoff']
  if C['cutoff games seen']:C['cutoff proven, missed games as zero']=x=c['proven up']/sum(c.values())*C['cutoff games seen']/C['cutoff games due'] if sum(c.values()) else 0.;say(f'EL cutoff, a missed game counted as nothing proven: {100*x:.1f}%')
  for i in A:
    if not due(i,'closing'):C['games not due yet']+=1;continue
    if i not in Z or A[i][0]['tip']!=Z[i][0]['tip']:
      m=len(two(A[i][0]['q']));w=miss(i,'closing') if i not in Z else 'tip time changed';C['games without a good closing look']+=1;C['panel quotes']+=m;C['panel lost: '+w]+=m;continue
    C['games with both']+=1;a,z=two(A[i][0]['q']),two(Z[i][0]['q']);why={}
    for b,m,p,pt,o,u,w,*_ in Z[i][0]['q']:
      if w:why[b,m,p]=w
    C['panel quotes']+=len(a);C['panel still proven']+=sum(k in z for k in a)
    for k in a:
      if k not in z:C['panel lost: '+(why.get(k) or 'not there any more')]+=1
    C['joined later, never used']+=sum(k not in a for k in z);L=collections.defaultdict(collections.Counter);[L[k[1:]].update([pt]) for k,pt in a.items()];C['lines with 3+ proven books on a number at the cutoff']+=sum(max(c.values())>=3 for c in L.values())
  if C['panel quotes']:say(f"EL panel at the closing look: {100*C['panel still proven']/C['panel quotes']:.1f}% still proven",dict(C))
  elif C:say('EL',dict(C))
  return W,C
def study(LK):  # what the real study would read. A trial can never get in
  if any(r.get('trial') is not False for r in LK):raise Bad('a trial look is not part of the study')
  return LK
# --- outside world
def main():
  import common as K
  D=tempfile.mkdtemp();U=f"https://x-access-token:{os.environ['GH_TOKEN']}@github.com/{os.environ.get('GITHUB_REPOSITORY','schuett55/prop-board')}.git";g=lambda *a,ok=True:subprocess.run(['git',*a],cwd=D,capture_output=True,check=ok,text=True)
  g('init','-q','-b','earlylook');g('config','user.name','board');g('config','user.email','board@users.noreply.github.com');g('remote','add','o',U)
  has=bool(subprocess.run(['git','ls-remote',U,'refs/heads/earlylook'],capture_output=True,text=True,check=True).stdout.strip())  # a read that fails stops everything here
  if has:g('fetch','-q','o','earlylook');g('reset','-q','--hard','FETCH_HEAD')
  for x in('claims','trial','planned'):os.makedirs(D+'/'+x,exist_ok=True)
  book=[json.load(open(f'{D}/claims/{f}')) for f in sorted(os.listdir(D+'/claims')) if not f.startswith('.')];seal=lambda x:K.lock(gzip.compress(json.dumps(x,separators=(',',':')).encode()));opn=lambda f:json.loads(gzip.decompress(K.unlock(json.load(open(f)))))
  def put(f,x):
    p=f'{D}/{f}'
    if os.path.exists(p):return False
    json.dump(x,open(p,'w'));g('add',f);g('commit','-qm','look');r=g('push','-q','o','HEAD:refs/heads/earlylook',ok=False)
    if r.returncode:g('reset','-q','--hard','HEAD~1',ok=False)
    return r.returncode==0
  if sys.argv[1]=='report':
    LK=[opn(f'{D}/trial/{f}') for f in sorted(os.listdir(D+'/trial'))];print('EL trial looks',len(LK),'requests written down',len(book),'by day',dict(collections.Counter(day(c['t']) for c in book)));F=sorted(os.listdir(D+'/planned'));report(LK,{i:t for f in F for i,t in json.load(open(f'{D}/planned/{f}')).items()},time.time());return
  if sys.argv[1]!='trial':sys.exit('EL only the trial exists. The study is not active')
  want=sys.argv[2].split(',');F=f'planned/{"_".join(want)}.json';old=json.load(open(f'{D}/{F}')) if want!=['check'] and re.fullmatch(r'[\d_-]+',F[8:-5]) and os.path.exists(f'{D}/{F}') else None
  B=dict(sch=dict(nba=dict(at=time.time(),g=[(i,datetime.fromtimestamp(t,timezone.utc).isoformat(),'') for i,t in old.items()]))) if old else json.loads(K.unlock(json.loads(urllib.request.urlopen('https://schuett55.github.io/prop-board/board.json',timeout=60).read())));n=(B.get('sch') or {}).get('nba') or {};S={str(i):ts(t) for i,t,_ in n.get('g') or [] if ts(t)}
  if not S or time.time()-n.get('at',0)>30*3600:sys.exit('EL STOPPED: no fresh list of games')
  def reading(t):  # what the app's last board said was left. Public log, no request to PropLine
    try:
      class Stop(urllib.request.HTTPRedirectHandler):
        def redirect_request(s,*a,**k):return None
      def a(p):  # GitHub sends logs from another address, which must not get our token
        q=urllib.request.Request('https://api.github.com/'+p,headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'User-Agent':'prop-board'})
        try:b=urllib.request.build_opener(Stop).open(q,timeout=60).read()
        except urllib.error.HTTPError as e:
          if e.code not in(301,302,307):raise
          b=urllib.request.urlopen(e.headers['Location'],timeout=60).read()
        return b.decode('utf-8','replace')
      R=[r for r in json.loads(a('repos/schuett55/prop-board/actions/workflows/refresh.yml/runs?per_page=5&branch=main&status=success'))['workflow_runs']][0];j=json.loads(a(f"repos/schuett55/prop-board/actions/runs/{R['id']}/jobs"))['jobs'][0]['id'];m=re.findall(r'(\S+Z) Board built with \d+ games\. Requests left today: (\d+) resets (\d+)',a(f'repos/schuett55/prop-board/actions/jobs/{j}/logs'))[-1];return (int(m[1]),ts(re.sub(r'(\.\d{6})\d*Z','\\1Z',m[0]))) if int(m[2])>t else None
    except Exception as x:print('EL reading failed:',type(x).__name__,(getattr(x,'stderr','') or str(x)).strip()[:160].replace(K.KEY,'***'),flush=True);return None
  if sys.argv[2]=='check':  # everything but the request
    if sys.argv[3:]==['again']:subprocess.run(['gh','workflow','run','rulecheck.yml','-R','schuett55/prop-board','--ref','early-look','-f','run=earlylook.py trial check'],check=True);print('EL started again')
    t=time.time();L=plan(S,t,t+48*3600);x=reading(t);print('EL check: games known',len(S),'| looks in the next 48 hours',len(L),dict(collections.Counter(k['kind'] for k in L)),'| by Eastern date, Central times',{d:[k['kind'][:3]+datetime.fromtimestamp(k['at'],__import__('zoneinfo').ZoneInfo('America/Chicago')).strftime(' %a %H:%M') for k in plan(dates(S,[d]),t,t+5*86400)] for d in('2027-01-02','2027-01-03','2027-01-04')},'| most in one PropLine day',max(collections.Counter(day(k['at']) for k in L).values(),default=0),'| requests left known',bool(x),'| read',round((t-x[1])/60) if x else None,'minutes ago | surely left',x and round(balance(book,t,x) or 0),'| may ask now',allowed(book,t,x),'| can write',put('claims/.check-'+str(int(t)),{}) );return
  if not 1<=len(want)<=2 or not all(re.fullmatch(r'2027-01-\d\d',x) for x in want):sys.exit('EL one or two trial dates')
  S=old or dates(S,want);T0=time.time();JOB=5.3*3600
  if S and not old and not put(F,S):sys.exit('EL STOPPED: the list of games could not be written down')  # fixed at the first start, so a missed look can't disappear
  SAVED={(r['kind'],t) for f in os.listdir(D+'/trial') for r in [opn(D+'/trial/'+f)] for t in r['tips']}
  def save(r):
    SAVED.update((r['kind'],t) for t in r['tips']);x=seal(dict(r,trial=True));f='trial/'+nm(r['end'],r['kind']);ok=False
    for w in(5,10,20,0):  # the answer is paid for, so a hiccup at GitHub gets a few tries
      ok=put(f,x)
      if ok:break
      os.path.exists(D+'/'+f) and os.remove(D+'/'+f);time.sleep(w)
    print('EL saved',r['kind'],ok,'seconds the answer took',round(r['end']-r['start'],1),flush=True)
  url=K.API+'/sports/basketball_nba/odds?'+urllib.parse.urlencode(dict(markets=MK,bookmakers=BOOKS))
  def fetch():
    try:
      with urllib.request.urlopen(urllib.request.Request(url,headers={'X-API-Key':K.KEY,'Accept-Encoding':'gzip','User-Agent':'prop-board/1.0'}),timeout=60) as r:return dict(status=r.status,headers=dict(r.headers),body=r.read())
    except urllib.error.HTTPError as e:return dict(status=e.code,headers=dict(e.headers),body=b'')
  nm=lambda t,k:datetime.fromtimestamp(t,timezone.utc).strftime('%Y%m%dT%H%M%S')+'-'+k+'.json'
  print('EL games known',len(S),'requests written down so far',len(book),'looks ahead',len(plan(S,T0,T0+4*86400)),flush=True)
  follow(S,JOB/3600,time.time,time.sleep,fetch,book,lambda c:put('claims/'+nm(c['t'],c['kind']),c),save,reading,finished(SAVED,book))
  w,m=nap(S,T0,time.time(),JOB,finished(SAVED,book));print('EL looks still to come',m,flush=True)
  if m:
    time.sleep(w);subprocess.run(['gh','workflow','run','rulecheck.yml','-R','schuett55/prop-board','--ref','early-look','-f','run=earlylook.py trial '+sys.argv[2]],check=True);print('EL started again')
if __name__=='__main__':main()
