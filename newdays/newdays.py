"""New days test. The rules are in PLAN.md. python newdays.py collect | count | read | rehearse. No odds requests. Lives in the private archive, reads the boards the app already published, never writes to the app. Records are in ../records, see store.py."""
import os,sys,json,io,zipfile,tarfile,gzip,hashlib,subprocess,shutil,time,random,collections,statistics as st,urllib.request,platform
from datetime import datetime,timezone,timedelta
from zoneinfo import ZoneInfo
H=os.path.dirname(os.path.abspath(__file__));MODE=sys.argv[1];START,NEED='2026-12-31',60;TRIAL=bool(os.environ.get('ND_TRIAL'));START='2026-12-29' if TRIAL else START  # a trial can only write to a folder in /tmp
assert not TRIAL or os.environ.get('ND_STORE','').startswith('/tmp/')
sha=lambda b:hashlib.sha256(b).hexdigest()
import importlib.metadata as im
FILES=['PLAN.md','newdays.py','grade.py','truth.py','live_engine.py','page.html','common.py','store.py','requirements.txt','../.github/workflows/newdays.yml'];PK=['playwright','pandas','pyarrow','cryptography','numpy']
def prints():return dict(files={f:sha(open(H+'/'+f,'rb').read()) for f in FILES},python='.'.join(platform.python_version_tuple()[:2]),packages={p:im.version(p) for p in PK})
P=prints();FP=sha(json.dumps(P,sort_keys=True).encode())[:12]
if MODE=='print':print(json.dumps(P,indent=1));sys.exit()
FZ=json.load(open(H+'/FROZEN.json')) if os.path.exists(H+'/FROZEN.json') else None;print('ND fingerprint',FP,'frozen',FZ and FZ['fingerprint'])
if FZ and FZ['fingerprint']!=FP and not TRIAL:sys.exit('ND STOPPED: not the frozen code. Different: '+str([k for k in P['files'] if P['files'][k]!=FZ['parts']['files'].get(k)]+[k for k in PK if P['packages'][k]!=FZ['parts']['packages'].get(k)]+([] if P['python']==FZ['parts']['python'] else ['python'])))
if not FZ and MODE!='rehearse' and not TRIAL:sys.exit('ND STOPPED: not frozen yet')
sys.path.insert(0,H);from common import lock,unlock;from grade import slip,state,verdict;import store
R='schuett55/prop-board';TK=os.environ['GH_TOKEN'];HD={'Authorization':'Bearer '+TK,'Accept':'application/vnd.github+json'}
class NoAuth(urllib.request.HTTPRedirectHandler):
  def redirect_request(s,q,f,c,m,h,u):return urllib.request.Request(u)
g_=lambda u:urllib.request.build_opener(NoAuth).open(urllib.request.Request(u,headers=HD),timeout=120).read()
T_=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'));ET=ZoneInfo('America/New_York');NOW=datetime.now(timezone.utc);
def log():  # every saved day. A record made by other code stops everything
  D=store.load(unlock);x=sorted(d for d,v in D.items() if v['fp']!=FP)
  if x:sys.exit(f'ND STOPPED: {len(x)} records were made by other code')
  return dict(days=D,skipped=store.skipped())
def again(f,n=3):  # network hiccups: three tries, 10 then 30 seconds apart
  for i in range(n):
    try:return f()
    except Exception as e:
      if i==n-1:raise
      print('ND try',i+1,'failed:',type(e).__name__);time.sleep(10+20*i)
if TRIAL and os.environ.get('ND_BREAK'):
  def g_(u):raise ConnectionError('pretend')
def boards():  # every board the app published that GitHub still has: (made, sha, bytes)
  B={};p=1;bad=0
  while 1:
    A=json.loads(again(lambda:g_(f'https://api.github.com/repos/{R}/actions/artifacts?per_page=100&page={p}&name=github-pages')))['artifacts'];p+=1
    for a in A:
      if a['expired'] or a['workflow_run']['head_branch']!='main':continue
      try:
        z=zipfile.ZipFile(io.BytesIO(again(lambda:g_(a['archive_download_url']))));t=tarfile.open(fileobj=io.BytesIO(z.read(z.namelist()[0])));b=next(t.extractfile(m).read() for m in t.getmembers() if m.name.endswith('board.json'));B[json.loads(b)['at']]=(sha(b),b,a['workflow_run']['head_sha'])
      except Exception as e:bad+=1
    if len(A)<100:break
  return sorted((T_(k),*v) for k,v in B.items()),bad
HOOK='function start(BOARD){\n';SC="+(d.id.split('|')[1]=='nba'?.04*((s=='o'?d.h:1-d.h)-.5):0)+(.037*ease(d)-(d.ru||d.cu==1||d.cu&&s=='o'?.07:0))*(s=='o'?1:-1)"
JS=r'''(()=>{const whole=size=>{for(const P of pools())for(let more=0;more<=size;more++){let g=[];for(const x of P){if(g.length>=size)break;if(fits(g,x,size,more))g.push(x)}if(g.length<size)continue;
 const lv=x=>Math.log(Math.max(1e-6,pscore(x.d,x.s))),V=P.map(x=>({x,v:lv(x)})).sort((a,b)=>b.v-a.v);let B=g,bv=g.reduce((a,x)=>a+lv(x),0),n=0;
 const go=(L,i,v)=>{if(L.length==size){if(v>bv+1e-12){bv=v;B=L}return}const k=size-L.length;for(let j=i;j<=V.length-k;j++){let u=v;for(let q=0;q<k;q++)u+=V[j+q].v;if(u<=bv+1e-12)return;if(++n>400000)throw 'search too big';if(fits(L,V[j].x,size,more))go([...L,V[j].x],j+1,v+V[j].v)}};go([],0,0);return B}return []};
book('ud');AP='ud';S.ap='ud';S.sp='nba';S.g={};S.both=false;S.v='picks';S.fx='';S.bo='';S.own={};S.card=[];const O={day:'',slips:[]};
for(const sd of ['b','o']){S.side={...S.side,nba:sd};sides();OM={};O.day=day();for(const z of [3,4,5]){S.sz=z;const o={};for(const nb of [0,1])for(const w of [0,1]){window.__NB=nb;OM={};const L=w?whole(z):best(z);if(L.length==z)o['ABCD'[nb+2*w]]={W:worth(L,0,0).W,L:L.map(x=>({p:x.d.p,t:x.d.t,g:x.d.g,d:x.d.d,m:x.d.m,s:x.s,l:x.d.l,f:f(x.d,x.s),x:mu(x.d,x.s)}))}}
 if(Object.keys(o).length==4)O.slips.push({ss:sd+z,arms:o})}}window.__NB=0;OM={};return O})()'''
def build(b,made):  # the four builds, by the frozen page, opened at the minute the board was made
  from playwright.sync_api import sync_playwright
  d='/tmp/nds';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);t=open(H+'/page.html').read();assert t.count(HOOK)==1 and t.count(SC)==1
  open(d+'/index.html','w').write(t.replace(SC,'+(window.__NB?0:('+SC[1:]+'))').replace(HOOK,HOOK+'window.__ev=c=>eval(c);'));open(d+'/board.json','wb').write(b);s=subprocess.Popen([sys.executable,'-m','http.server','8966','-d',d,'--bind','127.0.0.1'],stderr=-3,stdout=-3);time.sleep(1);er=[]
  try:
    with sync_playwright() as p:
      w=p.chromium.launch();g=w.new_context(viewport=dict(width=390,height=844),timezone_id='America/Chicago').new_page();g.on('pageerror',lambda e:er.append(1));g.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url else r.abort());g.clock.install(time=made);g.add_init_script("localStorage.setItem('propboard-pass',"+json.dumps(os.environ['BOARD_PASS'])+")");g.goto('http://127.0.0.1:8966/');g.wait_for_selector('#nav button',timeout=60000);g.clock.run_for(1200);g.clock.set_fixed_time(made);O=g.evaluate('c=>window.__ev(c)',JS);v=w.version;w.close()
  finally:s.kill()
  if er:raise RuntimeError('page error')
  return O,v
def look(d,BB):  # one day: the last board made before its first game, all games still to come
  D=[(t,h,b,c,[T_(x['t']) for x in j['sports']['nba']['games'] if T_(x['t']).astimezone(ET).strftime('%Y-%m-%d')==d]) for t,h,b,c in BB if t.astimezone(ET).strftime('%Y-%m-%d')==d for j in [json.loads(unlock(json.loads(b)))]]
  T=[x for v in D for x in v[4]]
  if not T:return None,'no NBA games on a saved board'
  first=min(T)
  if NOW<first+timedelta(minutes=30):return None,'WAIT'
  C=[v for v in D if v[0]<first]
  if not C:return None,'no board from before the first game was still saved'
  t,h,b,c,G=C[-1];mins=round((first-t).total_seconds()/60)
  if mins>90:return None,f'the last board was {mins} minutes old at the first game'
  if len(G)<3:return None,'under 3 games'
  O,v=build(b,t)
  if O['day']!=d:return None,'the page was on another day'
  if not O['slips']:return None,'no slips could be built'
  return dict(made=t.isoformat(),first=first.isoformat(),mins=mins,games=len(G),board=h,app=c,chrome=v,slips=O['slips'],at=NOW.isoformat(),fp=FP),b
def grade(L,days):  # day -> list of (slip name, shared, {arm:(leg value, back)}), days that wait, slips not known
  for f in('nba_ask','nba_ans'):
    if os.path.exists(f'/tmp/{f}.json'):os.remove(f'/tmp/{f}.json')
  s=open(H+'/live_engine.py').read();i=s.index('\nLAB={');n={};exec(s[i:s.index('\nPNM=',i)],n);MK={v:k for k,v in n['LAB']['nba'].items()};e={};i=s.index('def key(x):');import re,unicodedata;e.update(re=re,unicodedata=unicodedata);exec(s[i:s.index('\n',s.index('return',i))],e);ID=lambda r:['nba',e['key'](r['p']),MK[r['m']],r['t'],r['d']]
  Q=sorted({tuple(ID(r)) for d in days for x in L['days'][d]['slips'] for a in x['arms'].values() for r in a['L']});json.dump(Q,open('/tmp/nba_ask.json','w'));r=subprocess.run([sys.executable,H+'/truth.py','/tmp/nba_ask.json','/tmp/nba_ans.json'],capture_output=True,text=True)
  if r.returncode or not os.path.exists('/tmp/nba_ans.json'):sys.exit('ND STOPPED: results could not be read. Nothing was graded. '+r.stderr[-200:])
  z=json.load(open('/tmp/nba_ans.json'));AN=dict(zip(Q,zip(z['final'],z['v'])));out={};wait=[];unk=0
  if len(z['v'])!=len(Q):sys.exit('ND STOPPED: answers missing. Nothing was graded.')
  for d in days:
    X=L['days'][d]['slips'];F=[AN[tuple(ID(r))][0] for x in X for a in x['arms'].values() for r in a['L']]
    if state(F)=='waits':wait.append(d);continue
    out[d]=[]
    for x in X:
      v={k:slip([(AN[tuple(ID(r))][1],r['s'],r['l'],r['x']) for r in a['L']]) for k,a in x['arms'].items()}
      if any(y is None for y in v.values()):unk+=1;continue
      out[d].append((x['ss'],any(len({r['g'] for r in a['L']})<len(a['L']) for a in x['arms'].values()),v))
  return out,wait,unk
def rng(G,seed=5):
  m=[st.mean(v) for v in G.values()];r=random.Random(seed);b=sorted(st.mean(r.choices(m,k=len(m))) for _ in range(4000));return st.mean(m),b[100],b[3899]
if MODE=='rehearse':
  BB,bad=boards();print('ND rehearsal, old days only, nothing saved. Boards still held',len(BB),'unreadable',bad);L=dict(days={})
  for d in sorted({t.astimezone(ET).strftime('%Y-%m-%d') for t,*_ in BB}):
    if d>=START:continue
    r,w=look(d,BB);print('ND',d,w if not r else f"ok: board {r['mins']} minutes before the first game, {r['games']} games, slips {len(r['slips'])}")
    if r:L['days'][d]=r
  if L['days']:G,w,u=grade(L,list(L['days']));print('ND grading works, counts only: days graded',len(G),'days that wait',len(w),'slips graded',sum(map(len,G.values())),'slips not known',u)
elif MODE=='collect':
  L=log();today=NOW.astimezone(ET).strftime('%Y-%m-%d');new=[];fail=[]
  try:BB,bad=boards()
  except Exception as e:store.note('ALL','failed','boards could not be listed: '+type(e).__name__);sys.exit('ND FAILED: boards could not be listed')
  for d in sorted({t.astimezone(ET).strftime('%Y-%m-%d') for t,*_ in BB}):
    if d<START or d>today or d in L['days'] or d in L['skipped']:continue
    try:r,w=again(lambda:look(d,BB),2)
    except Exception as e:fail.append(d);store.note(d,'failed','will be tried again: '+type(e).__name__);print('ND',d,'failed, will be tried again:',type(e).__name__);continue
    if r:store.add(d,r,w,lock);L['days'][d]=r;new.append(d);store.note(d,'saved',f"board {r['mins']} minutes before the first game, {r['games']} games")
    elif w=='WAIT' or d==today and w.startswith('no NBA'):continue
    elif bad:fail.append(d);store.note(d,'failed',f'{w}, but {bad} boards could not be read, will be tried again')
    else:store.skip(d,w);L['skipped'][d]=w;store.note(d,'skipped',w)
  y=(NOW.astimezone(ET)-timedelta(days=1)).strftime('%Y-%m-%d')
  if y>=START and y not in L['days'] and y not in L['skipped'] and y not in fail:fail.append(y);store.note(y,'failed','no board from yesterday was found')
  print('ND collected',new,'| days saved',len(L['days']),'of',NEED,'| skipped',L['skipped'],'| boards unreadable',bad,'| failed',fail)
if MODE in('collect','count','read'):
  if MODE!='collect':L=log()
  D=sorted(L['days'])
  if D:
    try:G,w,u=grade(L,D)
    except SystemExit as e:
      if MODE=='collect':store.note('ALL','warning','saved, but grading check could not run: '+str(e)[:80]);print('ND grading check could not run, records are safe')
      raise
    U=[d for d in sorted(G) if any(not s for _,s,_ in G[d])];print('ND days graded',len(G),'| days that wait',len(w),'| days with different-game slips',len(U),'of',NEED,'| slips not known',u,'| Chrome versions',sorted({L['days'][d]['chrome'] for d in D}),'| app versions',len({L['days'][d]['app'] for d in D}))
    if MODE=='read':
      if len(U)<NEED:sys.exit('ND no results before the checkpoint')
      Z=U[:NEED];w_=[d for d in w if d<Z[-1]]
      if w_:sys.exit(f'ND STOPPED: {len(w_)} earlier days still wait for a final score')
      G,_,u=grade(L,[d for d in D if d<=Z[-1]]);print('ND ===== CHECKPOINT, first',NEED,'days. Not an approval: nothing in the app changes because of it.')
      for tag,sh in(('DIFFERENT GAMES',False),('a shared game, full price so too high, no verdict',True)):
        q=[(d,ss,v) for d in G for ss,s,v in G[d] if s==sh]
        if not q:continue
        print('ND',tag,'pairs',len(q))
        for a in 'ABCD':print(f"ND   {a}: won {sum(v[a][1]>0 for *_,v in q)}, money back a slip {st.mean(v[a][1] for *_,v in q):.2f}, leg value {st.mean(v[a][0] for *_,v in q):.1f}")
        for a in 'BCD':
          for i,n in((0,'leg value'),(1,'whole slip money back per $1')):
            X=collections.defaultdict(list);[X[d].append(v[a][i]-v['A'][i]) for d,_,v in q];m,lo,hi=rng(X);print(f"ND   {a} against A, {n}: {m:+.2f} [{lo:+.2f} {hi:+.2f}]"+(f" -> {verdict(lo,hi,u,len(q),len(Z),NEED)}" if a=='D' and not sh else ''))
if MODE=='collect' and fail:sys.exit('ND FAILED days: '+', '.join(fail))
