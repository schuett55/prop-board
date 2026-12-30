"""A slip left open while games start. The page's real clock moves, nobody touches the screen: a locked player whose game starts has to lose his lock, leave the slip and be named, at every start time, box open and closed. python dev/clock.py INDEX.html BOARD.json. Counts only."""
import sys,os,json,time;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import shutil,subprocess,datetime
from playwright.sync_api import sync_playwright
idx,board=sys.argv[1:3]
os.environ.setdefault('PROPLINE_KEY','none');import common;box=json.load(open(board));plain=common.unlock(box)
if box.get('z'):import gzip;plain=gzip.decompress(plain)
plain=json.loads(plain);d='/tmp/clsite';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);H='function start(BOARD){\n';t=open(idx).read();open(d+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'));shutil.copy(board,d+'/board.json');at=json.load(open(board))['at'];srv=subprocess.Popen([sys.executable,'-m','http.server','8963','-d',d],stderr=-3,stdout=-3);time.sleep(1);bad=[];n=0;T0=time.time();passed=0;aways=0;outs=0;fresh=0
def ck(name,ok,x=''):
  global n;n+=1
  if not ok:bad.append(name+(' '+str(x)[:300] if os.environ.get('LOCAL') else ''))
# every game gets its own start time, 25 minutes apart from an hour after the board, so a slip lives through several of them
T1=datetime.datetime.fromisoformat(at.replace('Z','+00:00'))+datetime.timedelta(hours=1)
for s in plain['sports'].values():
  for i,q in enumerate(sorted(s['games'],key=lambda q:(q['t'],q['k']))):q['t']=(T1+datetime.timedelta(minutes=25*i)).strftime('%Y-%m-%dT%H:%M:%SZ')
def wrapped(q):return json.dumps({**{a:v for a,v in box.items() if a not in('data','iv','salt','iter','v','z')},**common.lock(json.dumps(q).encode())})
open(d+'/board.json','w').write(wrapped(plain))
def without(i):  # the same board a little later: this player is out
  q=json.loads(json.dumps(plain));k=0
  for s in q['sports'].values():
    for r in s['rows']:
      if r['p']==i:r['q']=1;k+=1
  return wrapped(q),k
HID="Object.defineProperty(document,'hidden',{configurable:true,get:()=>window.__h||false});"
try:
  with sync_playwright() as p:
    eng=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if eng=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None)
    for sp in('nba','nfl'):
      for z in(3,4,5):
        for box_,dark in((True,0),(False,1)):
          o=dict(p.devices['iPhone 15']);o.pop('default_browser_type',None);o.update(color_scheme='dark' if dark else 'light',timezone_id='America/Chicago');c=b.new_context(**o);g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:200]));g.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());g.clock.install(time=at);g.add_init_script("localStorage.setItem('propboard-pass',"+json.dumps(os.environ['BOARD_PASS'])+");localStorage.setItem('pbbeta','1')");g.goto('http://localhost:8963/');g.wait_for_selector('#nav button',timeout=60000);g.clock.run_for(1500)
          E=lambda q:g.evaluate('c=>window.__ev(c)',q);E(f"S.sp='{sp}';S.both=false;S.v='picks';S.pg='slip';S.sz={z};S.bt='5';sides();draw(1)")
          if not E('czok()&&cur().length'):c.close();continue
          def settle(must=0):  # let a reload, if there is one, finish
            for _ in range(80 if must else 12):
              try:
                g.clock.run_for(500);time.sleep(.1)
                if g.evaluate("!window.__old&&!!document.querySelector('#nav button')&&!!window.__ev"):break
              except Exception:pass
            g.wait_for_selector('#nav button',timeout=60000);g.clock.run_for(1500)
          E(f"Object.assign(cz(),{{m:'h',h:20,open:{str(box_).lower()}}});draw(1)");steps=0
          while steps<2:
            if not E('czon()&&cur().length==S.sz'):break
            # lock whoever plays first, plus one more
            E("(()=>{const L=[...cur()].sort((a,b)=>Date.parse(a.d.G.t)-Date.parse(b.d.G.t));cz().lk=L.slice(0,2).map(x=>({id:x.d.id,s:x.s,p:x.d.p,m:x.d.m}));cz().nt='';cz().hd=cur().map(x=>x.d.id+x.s);draw()})()")
            who=E("(()=>{const l=cz().lk[0],d=all[l.id];return[l.id,lnm(l.p),Date.parse(d.G.t)-Date.now()]})()");before=E("cur().map(x=>x.d.id)")
            if who[2]<=0:ck(f'{sp} {z} a started player was in the slip',False);break
            g.clock.fast_forward(max(0,who[2]-40000));g.clock.run_for(20000);ck(f'{sp} {z} still locked 20 seconds before',E("cz().lk.some(l=>l.id=="+json.dumps(who[0])+")"))
            g.clock.run_for(20000+90000)  # a minute and a half after the start, nobody touched anything
            dom=g.evaluate("[...document.querySelectorAll('#legs .leg')].map(e=>e.dataset.pc)");txt=g.evaluate("['czn','vd'].map(i=>document.getElementById(i)).filter(e=>e.offsetParent).map(e=>e.textContent).join(' ')");w=f'{sp} {z} box '+('open' if box_ else 'closed')
            ck(w+' the started player is gone from the screen by itself',who[0] not in dom,dom);ck(w+' his lock is gone',not E("cz().lk.some(l=>l.id=="+json.dumps(who[0])+")"));ck(w+' nobody in a started game is on the slip',E("cur().every(x=>!live(x.d))") and all(E("!live(all["+json.dumps(i)+"])") for i in dom))
            if E('czon()'):ck(w+' it says why',who[1] in txt and 'started' in txt,txt)
            if E('czon()&&!czp()&&cur().length'):ck(w+' the numbers are the slip on the screen',E("$('od').textContent=='1 in '+Math.round(1/worth(cur(),0,0).p)&&[...$('legs').querySelectorAll('.leg')].map(e=>e.dataset.pc).sort().join()==cur().map(x=>x.d.id).sort().join()&&new Set(cur().map(x=>x.d.g)).size==S.sz"))
            passed+=1;steps+=1
          # the app goes to the background, two games start while it is away, he comes back. What is on the screen the moment he is back has to be right
          if E("(()=>{S.g={};Object.assign(cz(),CZ0(),{m:'p',p:6,open:"+str(box_).lower()+",hd:null});draw(1);return czon()&&cur().length==S.sz})()"):
            g.evaluate(HID+"window.__h=true;document.dispatchEvent(new Event('visibilitychange'))");E("(()=>{const L=[...cur()].sort((a,b)=>Date.parse(a.d.G.t)-Date.parse(b.d.G.t));cz().lk=L.slice(0,2).map(x=>({id:x.d.id,s:x.s,p:x.d.p,m:x.d.m}));cz().hd=cur().map(x=>x.d.id+x.s);draw()})()");who=E("(()=>{const l=cz().lk[0],d=all[l.id];return[l.id,lnm(l.p),Date.parse(d.G.t)-Date.now()]})()");w=f'{sp} {z} background, box '+('open' if box_ else 'closed')
            g.clock.fast_forward(max(0,who[2])+30000);g.clock.run_for(30000);still=g.evaluate("[...document.querySelectorAll('#legs .leg')].map(e=>e.dataset.pc)");ck(w+' nothing is redrawn while away',who[0] in still)
            try:g.evaluate("window.__old=1;window.__h=false;document.dispatchEvent(new Event('visibilitychange'));sessionStorage.setItem('__r',JSON.stringify({dom:[...document.querySelectorAll('#legs .leg')].map(e=>e.dataset.pc),od:document.getElementById('od').textContent,txt:['czn','vd'].map(i=>document.getElementById(i)).filter(e=>e.offsetParent).map(e=>e.textContent).join(' '),...window.__ev(\"({ok:cur().every(x=>!live(x.d))&&cz().lk.every(l=>!live(all[l.id])),on:czon(),num:czon()&&!czp()&&cur().length?'1 in '+Math.round(1/worth(cur(),0,0).p):'',two:!czon()||czp()||new Set(cur().map(x=>x.d.g)).size==cur().length})\")}))")
            except Exception:pass
            settle();now=json.loads(g.evaluate("sessionStorage.getItem('__r')"))
            ck(w+' the started player is gone at once',who[0] not in now['dom'],now['dom']);ck(w+' lock gone, no started game, one a game',now['ok'] and now['two'])
            if now['on']:ck(w+' it says why',who[1] in now['txt'] and 'started' in now['txt'],now['txt'])
            if now['num']:ck(w+' the chance is for the new slip',now['od']==now['num'],now['od'])
            if g.evaluate('!window.__old'):  # away over 15 minutes the app opens fresh, and Customize comes along
              E(f"S.sp='{sp}';S.v='picks';S.pg='slip';S.both=false;S.sz={z};draw(1)");ck(w+' Customize is kept when it opens fresh',E("cz().m=='p'"));ck(w+' still nobody in a started game',E("cur().every(x=>!live(x.d))"));fresh+=1
            aways+=1
          g.clock.run_for(3000);settle()
          # away 5 minutes, and the newer board has a locked player out
          if E("(()=>{S.g={};Object.assign(cz(),CZ0(),{m:'h',h:15,open:true,hd:null});draw(1);return czon()&&!czp()&&cur().length==S.sz})()"):
            E("(()=>{const L=cur();cz().lk=L.slice(0,2).map(x=>({id:x.d.id,s:x.s,p:x.d.p,m:x.d.m}));cz().hd=L.map(x=>x.d.id+x.s);draw()})()");pl=E('cz().lk.map(l=>l.p)');nb,k=without(pl[0]);g.route('**/board.json*',lambda r:r.fulfill(status=200,content_type='application/json',body=nb));g.evaluate(HID+"window.__h=true;document.dispatchEvent(new Event('visibilitychange'))");g.clock.fast_forward(290000);g.clock.run_for(10000)
            
            try:g.evaluate("window.__old=1;window.__h=false;document.dispatchEvent(new Event('visibilitychange'))")
            except Exception:pass
            settle(1)
            g.wait_for_selector('#nav button',timeout=60000);g.clock.run_for(1500);w=f'{sp} {z} ruled out while away'
            ck(w+' the new board opened',E('!window.__old'));E(f"S.sp='{sp}';S.v='picks';S.pg='slip';S.both=false;draw(1)");ck(w+' Customize is kept',E('czon()'));ck(w+' his lock and his picks are gone',E("!cz().lk.some(l=>l.p=="+json.dumps(pl[0])+")&&!cur().some(x=>x.d.p=="+json.dumps(pl[0])+")"));ck(w+' the other lock stays',E("cz().lk.some(l=>l.p=="+json.dumps(pl[1])+")&&cur().some(x=>x.d.p=="+json.dumps(pl[1])+")"));ck(w+' it says why',E("/unlocked/.test($('czn').textContent)"),E("$('czn').textContent"));ck(w+' the chance is for the slip shown',E("!cur().length||$('od').textContent=='1 in '+Math.round(1/worth(cur(),0,0).p)"));outs+=1
          ck(f'{sp} {z} no page errors',not er,er);c.close();print("CLOCK so far",sp,z,dark,passed,aways,outs,len(bad),round(time.time()-T0),flush=True)
finally:srv.kill()
print("CLOCK end");print('CLOCK start times passed with a slip open',passed,'| came back from the background',aways,'| of those opened fresh',fresh,'| came back to a player ruled out',outs,'| checks',n,'failed',len(bad));[print('CLOCK FAIL',x) for x in sorted(set(bad))[:20]];print('CLOCK RESULT','PASS' if not bad else 'FAIL');sys.exit(bool(bad))
