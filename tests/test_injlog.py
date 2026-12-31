"""The saved injury looks: right, private, only from before the tip, and unable to touch the alerts. Made up players, a fake clock, nothing asked for or sent.
python tests/test_injlog.py OLDFOLDER ARCHIVEFOLDER   (OLDFOLDER: the live news.py and its files. ARCHIVEFOLDER: pregame.py and collect.py)"""
import builtins,copy,gzip,base64,importlib.util,io,json,os,random,sys,time,urllib.error,datetime as dt,hashlib
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));OLD,ARC=sys.argv[1:3]
os.environ.update(PROPLINE_KEY='none',BOARD_PASS='test-only-words-here',GH_TOKEN='x',INJ_LOG='on',GITHUB_RUN_ID='77',GITHUB_RUN_ATTEMPT='1',PP_PHONES='1');sys.path[:0]=[HERE,ARC]
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives import serialization as SR
def pair():k=X25519PrivateKey.generate();return base64.b64encode(k.private_bytes(SR.Encoding.Raw,SR.PrivateFormat.Raw,SR.NoEncryption())).decode(),base64.b64encode(k.public_key().public_bytes(SR.Encoding.Raw,SR.PublicFormat.Raw)).decode()
SEC,os.environ['INJ_PUB']=pair()  # made for this test, thrown away after it
import common,alerts,nbastatus,injlog as J,pregame,collect,unseal
OPEN=unseal.opener(SEC)
bad=n=0;say=builtins.print
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;say('ok  ' if ok else 'FAIL',name,'' if ok else str(x)[:600])
U=lambda y,mo,d,h,m=0:dt.datetime(y,mo,d,h,m,tzinfo=dt.timezone.utc).timestamp();iso=lambda t:dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
D=U(2026,12,31,0);NOW=[D+22*3600];TIP=D+25*3600;LATE=D+27*3600.;
FILES={};MODE=['ok'];CALLS=[];PUTS=[];REF=lambda p:False
def web(req,timeout=0):
  u=getattr(req,'full_url',str(req));CALLS.append((u,timeout))
  if '/contents/' not in u:raise OSError('only the archive is allowed here')
  if MODE[0]=='down':raise OSError('down')
  if MODE[0]=='hang':HOLD.wait(8);raise TimeoutError
  if MODE[0]=='slow':NOW[0]+=timeout;raise TimeoutError
  if MODE[0] in('401','500'):raise urllib.error.HTTPError(u,int(MODE[0]),'x',{},None)
  p=u.split('/contents/')[1].split('?')[0]
  if req.get_method()=='GET':
    if p not in FILES:raise urllib.error.HTTPError(u,404,'none',{},None)
    return io.BytesIO(json.dumps(dict(type='file',sha=collect.blob(FILES[p]))).encode())
  q=json.loads(req.data);PUTS.append(p)
  if MODE[0]=='refuse' or REF(p):raise urllib.error.HTTPError(u,422,'not valid',{},None)
  if p in FILES:raise urllib.error.HTTPError(u,422,'taken',{},None)
  ck_branch.add(q['branch']);FILES[p]=base64.b64decode(q['content']);return io.BytesIO(b'{}')
GO=J.go;J.go=lambda f:f();import threading;HOLD=threading.Event();ck_branch=set();J.urllib.request.urlopen=web
def row(name,team='Utah Jazz',e='Out',o=None,pub=-.25,game=None,**k):return dict(dict(player_name=name,team=team,status=e or o,status_code=(e or o or '').lower(),status_source='espn' if e else 'nba_official',source='espn',status_since=iso(NOW[0]-7200),source_updated_at=iso(NOW[0]-7200),official_status=o,official_reason='Injury/Illness - Left Knee Soreness' if o else None,official_report_at=iso(NOW[0]+pub*3600) if o else None,official_game_at=iso(game or TIP) if o else None,injury_type='Knee'),**k)
def board(sp_games=None):
  g=sp_games or [dict(k='UTA@PHX',n='Jazz at Suns',t=iso(TIP)),dict(k='LAL@LAC',n='Lakers at Clippers',t=iso(LATE))];z=lambda G:dict(games=G,rows=[],rec=dict(slips=[]))
  return dict(at=iso(NOW[0]-600),asof=iso(NOW[0]-600),sports=dict(nba=z(g),nfl=z([dict(k='BAL@CIN',n='Ravens at Bengals',t=iso(D+24.25*3600))])))
def fresh():
  FILES.clear();PUTS.clear();J.STOP.clear();J.WAIT.clear();J.SAW.clear();J.T.update(tried=0,paused=0,n=0);J.N.update({k:0 for k in J.N});MODE[0]='ok';common.LEFT[0]=4000
S0=dict(rel={});opened=lambda:{p:OPEN(p,b) for p,b in FILES.items()};looks=lambda:[o for o in opened().values() if o['kind']=='look']
def one(P,B=None,S=None,R=None,sp='nba',took=2,**k):
  if not k.get('more'):fresh()
  t=NOW[0];time.time=lambda:NOW[0];NOW[0]=t+took;J.saw(sp,P,t);J.keep(S or S0,B if B is not None else board(),t,R and {sp:R});r=looks();NOW[0]=t;return r[-1] if r else None
say('-- what is kept')
o=one(dict(players=[row('Al Man',e='Out',o='Questionable'),row('Bo Fine',e='Day-To-Day',o='Available'),row('Cy Late','LA Clippers',o='Out',game=LATE),row('Di Off','Miami Heat')]));R={r['key']:r for r in o['rows']}
ck('both sources, word for word',R['al man' if 'al man' in R else 'alman']['raw']==row('Al Man',e='Out',o='Questionable'));A=[r for r in o['rows'] if r['raw']['player_name']=='Al Man'][0]
ck('status worked out by the same rule as the app, with its source and publication time',A['resolved']==dict(c='q',by='league',word='questionable',published=o and dt.datetime.fromtimestamp(NOW[0]-900,dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')),A['resolved'])
ck('asked, answered and published are three different times',o['asked']<o['got'] and A['resolved']['published']<o['asked'] and len({o['asked'],o['got'],A['resolved']['published']})==3,o['asked']);ck('game: league, Eastern date, teams and tip',A['game']=='nba|2026-12-31|UTA@PHX' and o['games'][1]==dict(id='nba|2026-12-31|UTA@PHX',n='Jazz at Suns',tip=iso(TIP)),o['games'])
ck('Clippers under both names, and a team that is not playing is left out by name',any(r['raw']['team']=='LA Clippers' and r['game'].endswith('LAL@LAC') for r in o['rows']) and o['not_playing']==['Miami Heat'] and o['count']['no_game']==1,o['count']);ck('which version of the rule was used',o['rule']==hashlib.sha256(open(nbastatus.__file__,'rb').read()).hexdigest()[:12])
f=one(dict(players=[row('Q Back','Cincinnati Bengals',e='Questionable')]),R={J.key('Q Back'):['q','','','QUESTIONABLE','']},sp='nfl');ck('football: raw row and the status the alerts used',f['rows'][0]['resolved']['c']=='q' and f['games'][0]['id']=='nfl|2026-12-31|BAL@CIN',f['rows'])
say('-- nothing from after the tip');T=NOW[0]
NOW[0]=TIP+60;o=one(dict(players=[row('Al Man'),row('Cy Late','LA Clippers')]));ck('a game that started: its rows are not kept, the late game is',[r['raw']['player_name'] for r in o['rows']]==['Cy Late'] and o['count']['started']==1 and all('UTA' not in g['id'] for g in o['games']),o['count'])
NOW[0]=TIP-1;o=one(dict(players=[row('Al Man')]),took=2);ck('asked before the tip, answered after it: not kept',o['rows']==[] and o['count']['started']==1,o['count']);NOW[0]=TIP;o=one(dict(players=[row('Al Man')]),took=0);ck('answered in the very second of the tip: not kept',o['rows']==[]);NOW[0]=LATE+9999;o=one(dict(players=[row('Al Man')]));ck('all games started: nothing kept',o['rows']==[] and o['games']==[]);NOW[0]=T
say('-- missing is not healthy')
for nm,d,B,w in(('no answer',None,None,'failed'),('empty list',dict(players=[]),None,'empty'),('not a list',dict(players='x'),None,'empty'),('something else',['x'],None,'empty'),('no board to tell the games',dict(players=[row('Al Man')]),{},'no board')):o=one(d,B);ck(f'{nm}: written down as "{w}", no players',o['result']==w and o['rows']==[],o)
L=lambda:pregame.Looks(opened());G='nba|2026-12-31|UTA@PHX';K=J.key
def seq(*st):
  fresh();NOW[0]=T
  for h,P in st:NOW[0]=T+h*3600;one(P,more=1)
  NOW[0]=T;return L()
ok_=lambda e='Out':dict(players=[row('Al Man',e=e)])
x=seq((0,None),(.2,None)).at(G,K('Al Man'),'UTA',T+3600);ck('only failed looks: unknown',x['state']=='unknown' and x['missed']==2,x)
x=seq((0,ok_()),(.2,None),(.4,None)).at(G,K('Al Man'),'UTA',T+3600);ck('a good look, then two failed: the good one with its age, and 2 missed',x['state']=='listed' and x['c']=='out' and x['missed']==2 and x['age']==3598,x)
x=seq((0,ok_())).at(G,K('Bo Fine'),'UTA',T+3600);ck('his team covered, he is not on it: "not listed", never "healthy"',x['state']=='not listed' and 'c' not in x,x);x=seq((0,ok_())).at('nba|2026-12-31|MIA@BOS',K('Al Man'),'MIA',T+3600);ck('a game nobody covered: unknown',x['state']=='unknown',x)
x=seq((0,dict(players=[row('Al Man'),dict(team='Utah Jazz')]))).at(G,K('Bo Fine'),'UTA',T+3600);ck('a row without a name in that look: unknown, not "not listed"',x['state']=='unknown',x);x=seq((0,dict(players=[row('Al Man',e='Reconditioning')]))).at(G,K('Al Man'),'UTA',T+3600);ck('a status word nobody knows: unknown, no status given out',x['state']=='unknown' and 'c' not in x,x)
say('-- the research door');l=seq((0,ok_('Questionable')),(1,ok_('Out')),(2.9,ok_('Day-To-Day')))
ck('at each minute only what was known then',[l.at(G,K('Al Man'),'UTA',T+h*3600)['word'] for h in(.5,1.5,2.95)]==['questionable','out','day-to-day'])
def late(f):
  try:f();return False
  except pregame.TooLate:return True
ck('a minute at or after the tip is refused',late(lambda:l.at(G,K('Al Man'),'UTA',TIP)) and late(lambda:l.at(G,K('Al Man'),'UTA',TIP+1)));ck('the game really started earlier than planned: the real tip counts',late(lambda:l.at(G,K('Al Man'),'UTA',TIP-600,real=TIP-1200)));ck('the tip was moved later: the earlier one still counts',late(lambda:(l.tips[G].add(TIP+3600),l.at(G,K('Al Man'),'UTA',TIP+60))))
fresh();NOW[0]=T;one(dict(players=[row('Al Man',o='Out',pub=2)]),more=1);x=L().at(G,K('Al Man'),'UTA',T+60);ck('a report dated after we fetched it is not used as league news',x['by']=='espn',x);NOW[0]=T
q=seq((0,ok_()));p=[f for f in FILES if 'nba' in f][0];Z=opened();ck('a file under another name is not used',pregame.Looks({'x.json':Z[p]}).bad==1)
say('-- private, and never changed');one(ok_());b=b''.join(FILES.values());ck('locked: no name, team or status can be read, in the file or its name',all(w not in b''.join(base64.b64decode(json.loads(v)['data']) for v in FILES.values())+''.join(FILES).encode() for w in(b'Al Man',b'Jazz',b'Utah',b'alman',b'UTA@')) and all(set(json.loads(v))=={'v','once','iv','data'} for v in FILES.values()));ck('only the injuries branch is written to',ck_branch=={'injuries'})
O=dict(FILES);p=[f for f in O if 'nba' in f][0];o2=dict(opened()[p],rows=[]);J.WAIT[:]=[dict(o=o2,b=None,no=0)];J.send(NOW[0]);w=len(J.WAIT);same_=FILES==O;J.send(NOW[0]+300);ck('another file has that name: it is not touched, ours stays in line and is saved under a new name',same_ and w==1 and not J.WAIT and all(FILES[k]==v for k,v in O.items()) and len(FILES)==len(O)+1 and J.N['renamed']==1,(w,J.N,list(FILES)))
out=[];builtins.print=lambda *a,**k:out.append(' '.join(map(str,a)));J.done(NOW[0]);builtins.print=say;ck('the public log: one line of counts',len(out)==1 and 'Al Man' not in out[0] and 'Jazz' not in out[0],out)
say('-- the lock');fresh();NOW[0]=T;one(ok_());one(ok_(),more=1,took=2.5);V=list(FILES.items())
def shut_(p,b,op=None):
  try:(op or OPEN)(p,b);return False
  except Exception:return True
p,b=V[-1];v=json.loads(b);src_=open(HERE+'/injlog.py').read()
ck('opens with the private key, and only with it',not shut_(p,b) and shut_(p,b,unseal.opener(pair()[0])));ck('knowing the board passcode and everything in the public project does not open it','PASS' not in src_ and 'lock' not in [x.strip() for x in src_.split('from common import ')[1].split(chr(10))[0].split(',')] and SEC not in src_ and shut_(p,b,lambda n,x:common.unlock(json.loads(x))))
E_=[json.loads(J.shut(dict(a=1,file='x'))) for _ in range(300)];ck('300 locks of the same words: key, nonce and text never repeat',all(len({x[k] for x in E_})==300 for k in('once','iv','data')))
flip=lambda k,z:json.dumps({**v,k:base64.b64encode(bytes(x^(i==z%len(base64.b64decode(v[k]))) for i,x in enumerate(base64.b64decode(v[k])))).decode()}).encode()
ck('one changed bit anywhere, a cut off file, or a file put under another name: refused, never half read',all(shut_(p,flip(k,z)) for k in('data','iv','once') for z in range(0,400,7)) and shut_(p,json.dumps({**v,'data':v['data'][:-8]}).encode()) and shut_(V[0][0],b))
ck('a short and a long list have the same size',len(J.shut(dict(file='x',r=[1])))==len(J.shut(dict(file='x',r=[os.urandom(9).hex() for _ in range(300)]))))
ck('no private key or passcode in a file',all(SEC.encode() not in f and common.PASS.encode() not in f for f in FILES.values()));ck('the token goes only into the request header and is never printed',src_.count("os.environ['GH_TOKEN']")==1 and src_.count('print(')==1)
ck('no key to lock with, a cut one, or one of zeros: nothing is saved, and it never falls back to the passcode',all(J.pub(x) is None for x in(None,'','abc','!!',os.environ['INJ_PUB'][:-6],base64.b64encode(bytes(32)).decode())))
say('-- trouble at GitHub')
for m in('down','slow','401','500'):
  fresh();NOW[0]=T;MODE[0]=m;t=T;J.SAW['nba']=(ok_(),t,t);J.keep(S0,board(),t);w=len(J.WAIT);took=NOW[0]-t;c=len(CALLS);J.keep(S0,board(),t+30);c2=len(CALLS)-c;MODE[0]='ok';J.keep(S0,board(),t+300);ck(f'{m}: no error, {took:.0f} seconds lost at most, not hammered, saved later',w==2 and took<=12 and c2==0 and len(FILES)==2 and not J.WAIT and J.N['errors']==0,(w,took,c2,len(FILES),J.N))
fresh();NOW[0]=T;x=J.look;J.look=lambda *a:1/0;J.SAW['nba']=(ok_(),T,T);J.keep(S0,board(),T);J.look=x;r=looks()[0];ck('a mistake in our own code: written down as a failed look, alerts not touched',r['result']=='failed' and r['why']=='ZeroDivisionError' and J.N['errors']==1,r)
fresh();NOW[0]=T;MODE[0]='down'
for z in range(400):NOW[0]=T+z*60;J.SAW['nba']=(ok_(),NOW[0],NOW[0]);J.keep(S0,board(),NOW[0])
w,d=len(J.WAIT),J.N['dropped'];MODE[0]='ok';J.LEFT[0]=4000;first=J.WAIT[0]['o']['kind'];out=[];builtins.print=lambda *a,**k:out.append(' '.join(map(str,a)));J.done(NOW[0]);builtins.print=say;O=opened();e=[o for o in O.values() if o['kind']=='end'][0]
ck('GitHub away for 400 looks: 150 wait, the rest let go and counted, all 150 saved when it is back, the last file says so',(w,d,first)==(150,251,'start') and len(O)==151 and not J.WAIT and e['counts']['dropped']==251 and 'NOT SAVED: 251' in out[0],(w,d,first,len(O),out))
fresh();NOW[0]=T;MODE[0]='down'
for z in range(20):NOW[0]=T+z*600;J.SAW['nba']=(ok_(),NOW[0],NOW[0]);J.keep(S0,board(),NOW[0])
MODE[0]='ok';c=[]
for z in range(60):NOW[0]+=30;J.keep(S0,board(),NOW[0]);c.append(len(J.WAIT))
G_=[o['n'] for o in sorted(opened().values(),key=lambda o:o['n'])];ck(f'away for 20 looks, then back: all saved within {30*(c.index(0)+1)//60} minutes, in order, none twice',c[-1]==0 and G_==list(range(1,22)),(c,G_));NOW[0]=T
fresh();J.SAW['nba']=(dict(players=[row('Al Man',odd=float('nan'))]),T,T);J.keep(S0,board(),T);NOW[0]=T+600;J.SAW['nba']=(ok_(),T+600,T+600);J.keep(S0,board(),T+600);NOW[0]=T;r=looks();ck('a look that can never be locked: replaced by a bare "failed" one, the next is saved',J.N['unlockable']==1 and [x['result'] for x in r]==['failed','ok'] and not J.WAIT,([x['result'] for x in r],J.N))
fresh();real_=J.urllib.request.urlopen
def lost(req,timeout=0):real_(req,timeout);raise TimeoutError
J.urllib.request.urlopen=lost;J.SAW['nba']=(ok_(),T,T);J.keep(S0,board(),T);J.urllib.request.urlopen=real_;f1=dict(FILES);NOW[0]=T+300;J.keep(S0,board(),T+300);NOW[0]=T;ck('the save worked but its answer got lost: not saved twice, not changed, the queue moves on',len(FILES)==2 and all(FILES[k]==v for k,v in f1.items()) and not J.WAIT and J.N['already']==1 and J.N['refused']==0,(len(FILES),J.N))
fresh();NOW[0]=T;J.SAW['nba']=(ok_(),T,T);J.keep(S0,board(),T);MODE[0]='down';J.SAW['nba']=(ok_(),T+600,T+600);J.keep(S0,board(),T+600);J.WAIT.clear();MODE[0]='ok';J.T.update(n=0,tried=0);J.RUN='78-1';NOW[0]=T+1800;J.SAW['nba']=(ok_('Questionable'),T+1800,T+1800);J.keep(S0,board(),T+1800);J.RUN='77-1';NOW[0]=T;l=L();a,b_=l.at(G,K('Al Man'),'UTA',T+1700),l.at(G,K('Al Man'),'UTA',T+2000);ck('the watcher is killed with a look waiting and a new one starts: that look is lost, nothing else, and its age shows',len(looks())==2 and a['c']=='out' and a['age']==1700 and b_['c']=='q' and len(l.start)==2,(len(looks()),a,b_))
fresh();common.LEFT[0]=10;J.keep(S0,board(),T);J.keep(S0,board(),T+60);ck('requests nearly gone: noted once, so the gap is explained',sum(o['kind']=='low' for o in opened().values())==1);J.ON=False;fresh();J.SAW['nba']=(ok_(),T,T);J.keep(S0,board(),T);J.done(T);ck('switched off: writes nothing',not FILES and not J.WAIT);J.ON=True
JK=[None,5,'',[],{},'x',True,{'players':[None]},1e99]
rnd=random.Random(4);boom=0
def spots(x,o):
  if isinstance(x,dict):
    for k in list(x):o.append((x,k));spots(x[k],o)
  elif isinstance(x,list):
    for k in range(len(x)):o.append((x,k));spots(x[k],o)
  return o
leak=0;fresh();MODE[0]='down'
for z in range(6000):
  d=dict(players=[row('Al Man',o=rnd.choice([None,'Out'])),row('Cy Late','LA Clippers')]);B=board()
  for _ in range(rnd.randint(1,4)):
    c,k=rnd.choice(spots(rnd.choice([d,B]),[]));c[k]=copy.deepcopy(rnd.choice(JK))
  g=rnd.choice([T,TIP-1,TIP,TIP+5,LATE+5])
  try:
    o=J.look('nba',d,g-1,g,S0,B,g-1);json.dumps(o)
    leak+=any(nbastatus.ts(x['tip'])<=g for x in o['games']) or any(r['game'] not in {x['id'] for x in o['games']} for r in o['rows'])
  except Exception as e:boom+=1;J.SAW['nba']=(d,g-1,g);J.keep(S0,B,g);J.WAIT.clear()
ck(f'6,000 damaged lists and boards: nothing from after a tip, no error gets out ({boom} caught and written down as failed)',leak==0,leak)
say("-- the four things ChatGPT reproduced")
fresh();NOW[0]=T;J.go=GO;IN=threading.Event();LET=threading.Event();BUSY=[0,0];plain=J.urllib.request.urlopen
def held(req,timeout=0):  # GitHub is slow on the first file
  BUSY[0]+=1;BUSY[1]=max(BUSY)
  try:
    if req.get_method()=='PUT' and not IN.is_set():IN.set();LET.wait(10)
    return plain(req,timeout)
  finally:BUSY[0]-=1
J.urllib.request.urlopen=held;J.add(dict(v=2,kind='look',sport='nba',result='ok',A=1),T);J.add(dict(v=2,kind='look',sport='nba',result='ok',B=1),T);J.go(lambda:J.send(T));IN.wait(10);threading.Timer(.4,LET.set).start();builtins.print=lambda *a,**k:None;J.done(T);builtins.print=say;J.T['job'].join()
O=opened().values();ck('1. the end comes while A is still being sent: A once, B once, the end file, never two at a time',sum('A' in o for o in O)==1 and sum('B' in o for o in O)==1 and len(O)==3 and len(PUTS)==3 and BUSY[1]==1 and not J.WAIT,(PUTS,BUSY,len(J.WAIT)))
fresh();IN.clear();LET.clear();J.add(dict(v=2,kind='look',sport='nba',result='ok',A=1),T);J.add(dict(v=2,kind='look',sport='nba',result='ok',B=1),T);J.go(lambda:J.send(T));IN.wait(10);out=[];builtins.print=lambda *a,**k:out.append(' '.join(map(str,a)));J.done(T,wait=.2);builtins.print=say;LET.set();J.T['job'].join();ck('1. it never lets go: no second sender starts, and what was not saved is counted out loud',len(PUTS)==1 and 'NOT SAVED: 3' in out[0],(PUTS,out))
bad_=0;J.urllib.request.urlopen=plain
for z in range(150):
  fresh();rz=random.Random(z)
  def jit(req,timeout=0,rz=rz):
    __import__('threading').Event().wait(rz.random()*.004)
    if rz.random()<.15:
      if rz.random()<.5:plain(req,timeout)
      raise TimeoutError
    return plain(req,timeout)
  J.urllib.request.urlopen=jit;k=0
  for i in range(rz.randint(2,12)):
    J.add(dict(v=2,kind='look',sport='nba',result='ok',i=i),T+i);k+=1
    if rz.random()<.6:J.go(lambda:J.send(T))
    threading.Event().wait(rz.random()*.003)
  J.urllib.request.urlopen=jit;builtins.print=lambda *a,**k:None;J.done(T);J.T['job'] and J.T['job'].join();J.urllib.request.urlopen=plain;J.send(T,99,end=True) if J.ONE.acquire(blocking=False) else 0;J.ONE.release();builtins.print=say
  got=sorted(o['i'] for o in opened().values() if 'i' in o);bad_+=got!=list(range(k)) or bool(J.WAIT) or len(FILES)!=k+1
J.go=lambda f:f();ck('1. 150 random endings with slow, failed and lost answers: every look saved exactly once',bad_==0,bad_)
fresh();MODE[0]='refuse';J.SAW['nba']=(ok_(),T,T);J.keep(S0,board(),T);w=len(J.WAIT);MODE[0]='ok';J.send(T+300);ck('2. GitHub says 422 and the file is NOT there: nothing leaves the line, saved when it works again',w==2 and len(FILES)==2 and not J.WAIT and J.N['refused']==2 and J.N['already']==0,(w,len(FILES),J.N))
fresh();seen_=[];REF=lambda p:p==(seen_ or [seen_.append(p),p][1:] )[0]
for z in range(6):J.add(dict(v=2,kind='look',sport='nba',result='ok',i=z),T+z)
for z in range(5):J.send(T+300*z)
w=[x['o']['i'] for x in J.WAIT];builtins.print=lambda *a,**k:out.append(' '.join(map(str,a)));out.clear();J.done(T);builtins.print=say;REF=lambda p:False;ck('2. one file GitHub never likes: the others are saved, it stays in line and is reported as not saved',w==[0] and sorted(o['i'] for o in opened().values() if 'i' in o)==[1,2,3,4,5] and 'NOT SAVED: 1' in out[0],(w,out))
fresh();MODE[0]='ok'
def half(req,timeout=0):
  if req.get_method()=='GET':raise TimeoutError
  raise urllib.error.HTTPError('u',422,'x',{},None)
J.urllib.request.urlopen=half;J.add(dict(v=2,kind='look',sport='nba',result='ok'),T);J.send(T);J.urllib.request.urlopen=plain;ck('2. 422, and the look at the file fails too: not proven, so it stays in line',len(J.WAIT)==1)
fresh();one(ok_('Out'));p=[f for f in FILES if 'nba' in f][0];Z=opened()
def door(ch):x=copy.deepcopy(Z);ch(x[p]);return pregame.Looks(x).at(G,K('Al Man'),'UTA',T+3600)
x=door(lambda o:o['rows'][0]['resolved'].update(published=iso(T+1800)));ck('3. a status dated after our look: unknown, and neither the status, its words nor the untouched row come out',x['state']=='unknown' and not {'c','word','by','raw','published'}&set(x) and 'out' not in json.dumps(x).lower().replace('our look',''),x)
x=door(lambda o:o['rows'][0]['resolved'].update(published=dt.datetime.fromtimestamp(T+3,dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')));ck('3. even one second late',x['state']=='unknown',x);x=door(lambda o:None);ck('3. a proper one still comes out, without the untouched row',x['c']=='out' and 'raw' not in x,x)
PRE=T-22*3600;prev=dict(rel={'nba|'+K('Al Man'):dict(t0=PRE)});o=one(dict(players=[row('Al Man',e=None,o='Out',pub=-24,game=PRE)]),S=prev);ck("4. out for LAST night's game, and the alerts still remember that tip: nothing for tonight",o['rows'][0]['game']==G and o['rows'][0]['tip']==iso(TIP) and (o['rows'][0]['resolved'] or {}).get('c') in('',None) and not (o['rows'][0]['resolved'] or {}).get('by'),o['rows'][0]['resolved'])
o=one(dict(players=[row('Al Man',e=None,o='Out',pub=-24,game=PRE),row('Al Man',e=None,o='Questionable',pub=-1)]),S=prev);ck("4. both reports there: tonight's is the one used",o['rows'][0]['resolved']['word']=='questionable',o['rows'][0]['resolved'])
t=NOW[0];J.SAW.clear();fresh();J.SAW['nba']=(dict(players=[row('Al Man',e='Questionable',o='Out',pub=.01)]),t,t+2);J.keep(S0,board(),t+900);o=looks()[0];ck('4. saved 15 minutes later: worked out for the minute it came in, so the report of 36 seconds later is not used',o['got']<o['rows'][0]['resolved']['published'] or o['rows'][0]['resolved']['word']=='questionable',o['rows'][0]['resolved'])
x=door(lambda o:o['rows'][0].update(tip=iso(PRE)));ck('4. a row worked out for another tip is refused by the reader',x['state']=='unknown',x)
o=one(dict(players=[row('Al Man',o='Out'),row('Al Man','LA Clippers',e='Probable',o=None)]));ck('4. two men with one name on two teams: each his own answer',[r['resolved']['c'] for r in sorted(o['rows'],key=lambda r:r['game'],reverse=True)]==['out',''],[(r['game'],r['resolved']) for r in o['rows']])
say('-- the two ChatGPT found in version 3')
fut=dict(status_since=iso(T+3600),source_updated_at=iso(T+3600))
for nm,k_ in(('both ESPN times in the future',fut),('no ESPN time at all',dict(status_since=None,source_updated_at=None)),('ESPN times that are not times',dict(status_since='soon',source_updated_at=7))):
  fresh();NOW[0]=T;o=one(dict(players=[row('Al Man',e='Out',o=None,**k_)]),more=1);x=L().at(G,K('Al Man'),'UTA',T+3600);ck(f'5. Out with {nm}: unknown, nothing handed out',o['rows'][0]['resolved'] is None and x['state']=='unknown' and not {'c','word','by','published'}&set(x),(o['rows'][0]['resolved'],x))
fresh();NOW[0]=T;one(dict(players=[row('Al Man',e='Out',o=None,status_since=iso(T-3600),source_updated_at=iso(T+3600))]),more=1);x=L().at(G,K('Al Man'),'UTA',T+3600);ck('5. one time wrong, the other good: the good one is used',x['state']=='listed' and x['c']=='out' and x['published'].startswith(iso(T-3600)[:19]),x)
fresh();NOW[0]=T;one(dict(players=[row('Al Man',e='Out',o='Out',pub=-1,**fut)]),more=1);x=L().at(G,K('Al Man'),'UTA',T+3600);ck("5. ESPN's times are wrong but the league's report is good: the league's is used",x['c']=='out' and x['by']=='league',x)
fresh();x=dict(players=[row('Q Back','Cincinnati Bengals',e='Out',source_updated_at=iso(T+3600))]);o=one(x,R={J.key('Q Back'):['out','','','OUT','']},sp='nfl');ck('5. football, time in the future: no status either',o['rows'][0]['resolved'] is None,o['rows'])
LATER=TIP+20*3600;B2=board([dict(k='UTA@PHX',n='Jazz at Suns',t=iso(TIP)),dict(k='UTA@DEN',n='Jazz at Nuggets',t=iso(LATER))]);G2=[g for g in [f"nba|{nbastatus.day(LATER)}|UTA@DEN"]][0]
fresh();NOW[0]=T;o=one(dict(players=[row('Al Man',o='Out')]),B=B2,more=1);l=L();a=l.at(G2,K('Al Man'),'UTA',T+3600);b_=l.at(G2,K('Al Man'),'DEN',T+3600);c=l.at(G,K('Al Man'),'UTA',T+3600)
ck("6. his team plays an earlier game first: for the later game his team is NOT covered, so unknown, never 'not listed'",a['state']=='unknown' and c['state']=='listed' and c['c']=='out',(a,c));ck('6. the opponent of that later game IS covered: not listed is right for him',b_['state']=='not listed',b_);ck('6. what is covered is written as game and team',o['cover']==sorted([[G,'UTA'],[G,'PHX'],[G2,'DEN']]),o['cover'])
NOW[0]=TIP+4*3600;one(dict(players=[row('Al Man',o='Out',game=LATER,pub=-.5)]),B=B2,more=1);NOW[0]=T;x=L().at(G2,K('Al Man'),'UTA',TIP+5*3600);ck('6. after the first game started the later one is covered for him too',x['state']=='listed' and x['c']=='out',x)
fresh();one(ok_(),more=1);x=L().at(G,K('Al Man'),'BOS',T+3600);ck('6. asked with a team that is not in that game: unknown',x['state']=='unknown',x)
fresh();NOW[0]=T;one(dict(players=[row('Al Man'),row('Bo Fine','Utah Somethings')]),more=1);x=L().at(G,K('Bo Fine'),'UTA',T+3600);ck("6. a team name we can't place on that list: nobody is called 'not listed'",x['state']=='unknown',x)
say('-- the three ChatGPT found in version 4')
EARLY=T-4*3600;two=board([dict(k='UTA@PHX',n='Jazz at Suns',t=iso(EARLY)),dict(k='UTA@DEN',n='Jazz at Nuggets',t=iso(TIP))]);gd=f"nba|{nbastatus.day(TIP)}|UTA@DEN"
fresh();NOW[0]=T;o=one(dict(players=[row('Al Man',e=None,o='Out',game=EARLY,pub=-5)]),B=two,more=1);x=L().at(gd,K('Al Man'),'UTA',T+60);ck('7. out for the earlier game of the SAME day: nothing for the later one',nbastatus.day(EARLY)==nbastatus.day(TIP) and x['state']=='unknown' and 'c' not in x,x)
fresh();NOW[0]=T;o=one(dict(players=[row('Al Man',e=None,o='Out',game=EARLY,pub=-5)]),more=1);x=L().at(G,K('Al Man'),'UTA',T+60);ck('7. the same when the board no longer shows the earlier game',x['state']=='unknown',x)
fresh();NOW[0]=T;o=one(dict(players=[row('Al Man',e=None,o='Out',game=EARLY,pub=-5),row('Al Man',e=None,o='Questionable',game=TIP,pub=-1)]),B=two,more=1);x=L().at(gd,K('Al Man'),'UTA',T+60);ck("7. both games' reports there: the later game's is used",x.get('word')=='questionable',x)
fresh();NOW[0]=T;o=one(dict(players=[row('Al Man',e=None,o='Out',game=TIP+1800,pub=-1)]),more=1);x=L().at(G,K('Al Man'),'UTA',T+60);ck('7. his only game that day, start moved by half an hour: still used',x.get('c')=='out',x)
fresh();NOW[0]=T;o=one(dict(players=[row('Al Man',o='Out')]),more=1);ck('7. the untouched row still holds everything the source said',o['rows'][0]['raw']['official_status']=='Out')
fresh();NOW[0]=T;one(ok_('Questionable'),more=1);NOW[0]=T+1800;one(ok_('Out'),more=1);l=L()
def shuts(f):
  try:return f().get('state')=='unknown'
  except (ValueError,TypeError):return True
bads=(float('nan'),float('inf'),-float('inf'),None,'soon',True);ck('8. a minute that is not a moment: refused, also as the real tip',all(shuts(lambda:l.at(G,K('Al Man'),'UTA',b)) for b in bads) and all(shuts(lambda:l.at(G,K('Al Man'),'UTA',T+60,real=b)) for b in bads if b is not None))
ck('8. two looks: the later one never leaks into the earlier minute',l.at(G,K('Al Man'),'UTA',T+600)['c']=='q' and l.at(G,K('Al Man'),'UTA',T+3600)['c']=='out')
Z=opened();p=sorted(f for f in Z if 'nba' in f)
for nm,ch in(('tip',lambda o:[g.update(tip='nan') for g in o['games']]),('tip gone',lambda o:[g.update(tip=None) for g in o['games']]),('time of the look',lambda o:o.update(got='nan')),('time of the look gone',lambda o:o.update(got=None))):
  x=copy.deepcopy(Z);[ch(x[f]) for f in p];l=pregame.Looks(x);ck(f'8. a saved {nm} that can not be read: shut, not open',shuts(lambda:l.at(G,K('Al Man'),'UTA',T+3600)))
for w_,c_ in(('unknown',None),('',None),(None,None),('something new',None),('Out','out'),('injured-reserve','out'),('questionable','q'),('probable','')):
  fresh();NOW[0]=T;o=one(dict(players=[row('Q Back','Cincinnati Bengals',status_code=w_)]),R={J.key('Q Back'):['out','','','OUT','']},sp='nfl');r_=o['rows'][0]['resolved'];ck(f'9. football, status {w_!r}: '+('no status, the untouched row is kept' if c_ is None else 'read as '+(c_ or 'playing')),(r_ is None if c_ is None else r_['c']==c_) and o['rows'][0]['raw']['status_code']==w_,r_)
say('-- the real workflow')
yw=open(HERE+'/.github/workflows/news.yml').read();pw=__import__('re').findall(r'^ +INJ_PUB: (\S+)',yw,8);ck('news.yml hands over one public key, and the collector takes it',len(pw)==1 and J.pub(pw[0]) is not None);ck('it stands in the same step that runs news.py, next to INJ_LOG',yw.index('INJ_LOG')<yw.index('INJ_PUB')<yw.index('run: python -u news.py') and yw[yw.index('INJ_LOG'):].count('- name')==0);ck('nothing public asks for the private half','INJ_KEY' not in yw and 'INJ_KEY' not in src_ and 'X25519PrivateKey.from_private' not in src_)
say('-- the private copy');fresh();one(ok_());TREE=lambda:dict(tree=[dict(path=p,type='blob',sha=collect.blob(b)) for p,b in FILES.items()])
import tempfile;collect.OUT=tempfile.mkdtemp();BAD=[None]
def get(u):
  if 'api.github' in u:return json.dumps(TREE()).encode()
  b=FILES[u.split('/injuries/')[1]];return b[:-5] if BAD[0] else b
builtins.print=lambda *a,**k:None;r=[collect.main(get,OPEN),collect.main(get,OPEN)];l=pregame.folder(collect.OUT,OPEN);ck('copied once, then nothing new, and readable there',r==[(2,0,0),(0,2,0)] and l.at(G,K('Al Man'),'UTA',T+3600)['c']=='out',r)
one(ok_(),more=1,took=3);NOW[0]=T+900;one(ok_(),more=1);NOW[0]=T;BAD[0]=1;a=collect.main(get,OPEN);BAD[0]=None;b_=collect.main(get,OPEN);ck('a cut off download is not saved, and comes next time',a[0]==0 and a[2]>0 and b_[0]==a[2] and b_[2]==0,(a,b_))
p=[f for f in FILES][0];keep_=open(os.path.join(collect.OUT,p),'rb').read();FILES[p]=b'{}'
try:collect.main(get,OPEN);st=False
except SystemExit:st=True
builtins.print=say;ck('an old file changed on the branch: stops, our copy stays',st and open(os.path.join(collect.OUT,p),'rb').read()==keep_)
say('-- the watcher, whole days, live version against test copy')
def mod(d,nm):
  s=importlib.util.spec_from_file_location(nm,d+'/news.py');sys.path.insert(0,d);M=importlib.util.module_from_spec(s);s.loader.exec_module(M);sys.path.pop(0);return M
MO,MN=mod(OLD,'old_news'),mod(HERE,'new_news');SENT=[];alerts.send=lambda path,t,b,tag='',url='./',ttl=3600,only=None:SENT.append((round(NOW[0]),t,b,tag,url,sorted(only) if only else None)) or 1
class DT(dt.datetime):
  @classmethod
  def now(c,tz=None):return dt.datetime.fromtimestamp(NOW[0],tz)
def day(M,seed,mode):
  rnd=random.Random(seed);SENT.clear();fresh();MODE[0]=mode;NOW[0]=D+rnd.choice([14.2,17,20])*3600;t0=NOW[0];M.STOP=NOW[0]+5.3*3600;M.datetime=DT;API=[];ASK=[];SV=[]
  sl=[];names=[(f'Man {chr(65+i)}x',rnd.choice(['Utah Jazz','LA Clippers','Los Angeles Lakers']),'nba') for i in range(12)]+[(f'Foot {chr(65+i)}x',rnd.choice(['Baltimore Ravens','Cincinnati Bengals']),'nfl') for i in range(8)];turn={a:(t0+rnd.random()*5*3600,rnd.choice(['Out','Questionable','Day-To-Day','Probable']),rnd.choice([None,'Out','Questionable'])) for a,_,_ in names}
  gk={'Utah Jazz':'UTA@PHX','LA Clippers':'LAL@LAC','Los Angeles Lakers':'LAL@LAC'};B=board();B['iv']='1';TT={k:rnd.randint(0,3) for k in range(4)}
  for sp in('nba','nfl'):B['sports'][sp]['rows']=[dict(p=a,t='X',g=gk.get(tm,'BAL@CIN'),m='Points',l=5.5,f=.5,om=1.,um=1.) for a,tm,s in names if s==sp]
  B['sports']['nba']['rec']['slips']=[dict(z=3,res='',legs=[[a] for a,_,s in names[:4]])];B['sports']['nfl']['rec']['slips']=[dict(z=3,res='',legs=[[a] for a,_,s in names[-3:]])]
  fails={rnd.randint(0,30) for _ in range(6)}
  def api(path,ok404=False,**q):
    API.append((round(NOW[0]),path,tuple(sorted(q))));common.LEFT[0]-=1 if seed%5 else 190;common.LEFT[0]=max(common.LEFT[0],5)
    if len(API) in fails:return None
    if path.endswith('/injuries'):
      s='nba' if 'nba' in path else 'nfl';P=[]
      for a,tm,x in names:
        tt,e,of=turn[a]
        if x==s and NOW[0]>tt:P.append(dict(player_name=a,team=tm,status=e,status_code=e.lower().replace('-','_'),status_source='espn',source='espn',status_since=iso(tt),source_updated_at=iso(tt),injury_type='Knee',official_status=of if s=='nba' else None,official_report_at=iso(tt+1800 if NOW[0]>tt+1800 else tt),official_game_at=iso(TIP if tm=='Utah Jazz' else LATE)))
      return dict(players=P or [dict(player_name='Zed Other',team='Miami Heat',status='Out',status_code='out')])
    return {} if 'lineups' in path else []
  M.api=api;M.board=lambda old=None:dict(B,at=iso(NOW[0]-rnd2(NOW[0])));rnd2=lambda t:int(t)%3000;M.start=lambda now:ASK.append(round(now)) or True;M.load=lambda:M.fresh();M.save=lambda S:SV.append((round(NOW[0]),json.dumps(S,sort_keys=True)));real=time.time,time.sleep;time.time=lambda:NOW[0];time.sleep=lambda s:NOW.__setitem__(0,NOW[0]+s)
  builtins.print=lambda *a,**k:None
  try:M.main()
  finally:builtins.print=say;time.time,time.sleep=real
  return list(SENT),API,ASK,SV
diff=al=lk=0;ap=0
for seed in range(60):
  mode=['ok','down','500'][seed%3];a=day(MO,seed,'ok');b=day(MN,seed,mode);diff+=a!=b;al+=len(a[0]);ap+=len(a[1]);lk+=sum(o['kind']=='look' for o in opened().values())
ck(f'60 days, {al} alerts, {ap} requests, archive up and down: same alerts, words, phones, times, requests, boards asked for and notes',diff==0 and al>100 and lk>100,(diff,al,ap,lk))
J.go=GO;w=[]
for seed in(1,4,8):
  HOLD.clear();a=day(MO,seed,'ok');J.T['job']=None;x=MN.injlog.done;MN.injlog.done=lambda now:w.append((J.T['job'] is not None and J.T['job'].is_alive(),len(J.WAIT)));b=day(MN,seed,'hang');MN.injlog.done=x;HOLD.set();J.STOP.set();J.T['job'].join();w[-1]+=(a==b,)
ck('archive hanging the whole day, saving in the background: alerts the same to the second',all(z[0] and z[1]>5 and z[2] for z in w),w)
HOLD.clear();a=day(MO,2,'ok');J.T['job']=None;b=day(MN,2,'ok');ck('in the background and working: same alerts, looks saved, nothing left over',a==b and len(looks())>5 and not J.WAIT and J.N['errors']==0,(a==b,len(FILES),J.WAIT and len(J.WAIT),J.N))
say('INJURY LOOK TESTS',n,'failed',bad);sys.exit(bool(bad))
