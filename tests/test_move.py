"""Moving slips and settings to a freshly added copy of the app, on a made-up board. python tests/test_move.py [index.html]. ENGINE=webkit or chromium, EXE=path."""
import os,sys,json,base64,random,socket,subprocess,tempfile,time
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PASS='made-up-board-only';os.environ.update(PROPLINE_KEY='none',BOARD_PASS=PASS);sys.path.insert(0,HERE)
import common;from playwright.sync_api import sync_playwright
IDX=sys.argv[1] if len(sys.argv)>1 else HERE+'/index.html';bad=n=0
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else str(x)[:300],flush=True)
AT='2026-12-29T15:00:00Z';sp=lambda:dict(rows=[],games=[],gl=[[]],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None)
root=tempfile.mkdtemp();H='function start(BOARD){\n';t=open(IDX).read();assert H in t;open(root+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'))
json.dump(dict(common.lock(json.dumps(dict(lv=dict(nfl={},nba={}),lg=dict(nfl={},nba={}),asof=AT,sports=dict(nfl=sp(),nba=sp()))).encode()),ver='x',at=AT),open(root+'/board.json','w'))
s=socket.socket();s.bind(('',0));PORT=s.getsockname()[1];s.close();srv=subprocess.Popen([sys.executable,'-m','http.server',str(PORT),'-d',root],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
def slip(i,who):return dict(at=1798000000000+i*1000,day='2026-12-29',sp=['nfl','nba'][i%2],app='ud',key=f'{who}{i}',fx=i%3==0,kind='Auto',pays=30.5,put=5,est=6.1,up=0,f=.17,tie=0,L=[dict(p=f"{who} O'Man {j}",say=f'over {j}.5 points') for j in range(3)])
try:
 with sync_playwright() as p:
  E_=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if E_=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None,args=['--no-sandbox']);print('browser',E_,b.version)
  def opn(store):
    c=b.new_context(viewport=dict(width=390,height=760),timezone_id='America/Chicago');q=c.new_page();q.er=[];q.on('pageerror',lambda e:q.er.append(str(e)[:200]));q.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort())
    q.add_init_script("if(!localStorage.getItem('seeded')){for(const[k,v]of Object.entries(%s))localStorage.setItem(k,v);localStorage.setItem('seeded','1')}"%json.dumps({'propboard-pass':PASS,**store}));q.goto(f'http://localhost:{PORT}/');q.wait_for_function("window.__ev&&document.getElementById('mvt').textContent");return q
  ev=lambda q,c:q.evaluate('c=>window.__ev(c)',c);ls=lambda q:q.evaluate("()=>Object.fromEntries(['propboard3','pbslips','pbbeta'].map(k=>[k,localStorage.getItem(k)]))")
  def phone(who,k,set_):return opn({'pbslips':json.dumps([slip(i,who) for i in range(k)]),'propboard3':json.dumps(set_),'pbbeta':'1'})
  def into(q,code):
    if not q.is_visible('#mvp'):ev(q,"(S.v='record',draw(),1)")
    q.evaluate("()=>{document.getElementById('mvt').textContent='-'}");q.click('#mvp');q.fill('#mvx',code);q.click('#mvo')
  A=phone('Ann',14,dict(sz=4,w=5,side=dict(nfl='b',nba='o'),lsort='p'));B=phone('Bob',5,dict(sz=3,w=10,side=dict(nfl='o',nba='o')))
  # no board lines yet, early in the morning: no page may print a broken date (ChatGPT found one on Lines, Jan 1, 2027)
  Z=opn({});tabs=ev(Z,"[...document.querySelectorAll('nav [data-v],[data-v]')].map(b=>b.dataset.v).filter((v,i,a)=>v&&a.indexOf(v)==i)")
  for sp_ in('nfl','nba'):
    for v in tabs:
      ev(Z,f"(S.sp='{sp_}',S.both=false,S.v='{v}',sides(),draw(),1)");w=Z.evaluate("()=>document.body.innerText");ck(f'empty board, {sp_} {v}: no broken words',not any(x in w for x in('Invalid Date','undefined','NaN')),[w[max(0,w.find(x)-60):w.find(x)+40] for x in('Invalid Date','undefined','NaN') if x in w])
  ev(Z,"(S.v='lines',draw(),1)");print('     Lines says:',Z.text_content('#li')[:200])
  codes={}
  for nm,q in(('A',A),('B',B)):
    ev(q,"(S.v='record',draw(),1)");before=ls(q);ck(f'phone {nm}: the box shows under Record',q.is_visible('#mv'))
    q.click('#mvc');q.wait_for_function("document.getElementById('mvc').textContent=='Tap to copy'",timeout=60000);codes[nm]=ev(q,'MVC');ck(f'phone {nm}: copying changes nothing saved',ls(q)==before)
    plain=base64.b64decode(codes[nm][4:]).decode();ck(f'phone {nm}: no passcode, name or slip can be read in the code',PASS not in plain and "O'Man" not in plain and 'points' not in plain and set(json.loads(plain))=={'v','iter','salt','iv','data'})
    o=json.loads(common.unlock(json.loads(plain)));ck(f'phone {nm}: passcode and alert address are not inside either',PASS not in json.dumps(o) and set(o)=={'t','v','s','slips','beta'} and 'endpoint' not in json.dumps(o))
  for nm,q,k in(('A',A,14),('B',B,5)):
    N=opn({});ck(f'new copy {nm} starts empty',ev(N,'MYS.length')==0);into(N,codes[nm]);N.wait_for_function("window.__ev&&document.getElementById('mvt').textContent.startsWith('Done')",timeout=60000)
    ck(f'new copy {nm}: every slip came, exactly',ev(N,'JSON.stringify(MYS)')==ev(q,'JSON.stringify(MYS)') and ev(N,'MYS.length')==k)
    o,w=json.loads(ls(q)['propboard3']),json.loads(ls(N)['propboard3']);ck(f'new copy {nm}: settings match',all(w.get(x)==o[x] for x in('sz','w','side')),(o,w));ck(f'new copy {nm}: same football beta switch',ls(N)['pbbeta']=='1');ck(f'new copy {nm}: says so',N.text_content('#mvt').startswith(f'Done. {k} slips'),N.text_content('#mvt'))
    ev(N,"(S.v='record',draw(),1)");into(N,codes[nm]);N.wait_for_timeout(300);N.wait_for_function("window.__ev&&document.getElementById('mvt').textContent.startsWith('Done')",timeout=60000);ck(f'new copy {nm}: pasting twice adds nothing',ev(N,'MYS.length')==k)
    ck(f'new copy {nm}: no page errors',not N.er,N.er);N.context.close()
  ck('the other phone was never touched',ev(B,'MYS.length')==5 and ev(A,'MYS.length')==14)
  # a code that is not ours changes nothing
  N=phone('Cat',3,dict(sz=5));ev(N,"(S.v='record',draw(),1)");keep=ls(N);d=json.loads(base64.b64decode(codes['A'][4:]));x=bytearray(base64.b64decode(d['data']));x[40]^=1;pm=lambda o:'PM1.'+base64.b64encode(json.dumps(common.lock(json.dumps(o).encode())).encode()).decode();g=dict(t='move',v=1,s={},slips=[],beta=False)
  for nm,c in(('empty',''),('words','hello'),('cut short',codes['A'][:-40]),('one letter changed','PM1.'+base64.b64encode(json.dumps({**d,'data':base64.b64encode(bytes(x)).decode()}).encode()).decode()),('an alert code','PP1.'+codes['A'][4:]),('an alert code renamed',pm(dict(endpoint='https://x',keys={}))),('no settings',pm({**g,'s':None})),('a broken slip',pm({**g,'slips':[{}]})),('a slip with page code in it',pm({**g,'slips':[{**slip(0,'Z'),'kind':'<img src=x onerror=alert(1)>'}]}))):
    into(N,c);N.wait_for_function("document.getElementById('mvt').textContent.startsWith(\"That code didn't open\")",timeout=60000);ck('turned away, nothing changed: '+nm,ls(N)==keep)
  # no room left on the phone partway through
  N.evaluate("()=>{const f=Storage.prototype.setItem;let k=0;Storage.prototype.setItem=function(a,v){if(a=='propboard3'&&!k++)throw new Error('full');return f.call(this,a,v)}}");into(N,codes['A']);N.wait_for_function("document.getElementById('mvt').textContent.startsWith(\"That code didn't open\")",timeout=60000);ck('no room partway: everything is put back',ls(N)==keep)
  # a paste onto a phone with its own slips keeps both
  into(N,codes['B']);N.wait_for_function("window.__ev&&document.getElementById('mvt').textContent.startsWith('Done')",timeout=60000);ck('slips already there are kept',ev(N,'MYS.length')==8)
  W=codes['A'];N2=opn({});into(N2,'\n '.join(W[i:i+70] for i in range(0,len(W),70)));N2.wait_for_function("window.__ev&&document.getElementById('mvt').textContent.startsWith('Done')",timeout=60000);ck('line breaks from Notes or Messages are fine',ev(N2,'MYS.length')==14)
  for q in(A,B,N,N2):ck('no page errors',not q.er,q.er)
  ev(A,"(S.v='record',draw(),1)");A.evaluate("()=>document.getElementById('mv').scrollIntoView({block:'center'})");A.screenshot(path=os.environ.get('SHOT','/tmp/move.png'));b.close()
finally:srv.terminate()
print(f'{n} checks, {bad} bad');sys.exit(bad>0)
