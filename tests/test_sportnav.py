"""The sports row: fits every iPhone, slides, sports that are not on do nothing at all, All Sports only where it works, and every choice ends up where it did before. Made-up board, nothing asked for. python tests/test_sportnav.py [OLD index.html]. ENGINE=webkit or chromium, EXE, FONTS as in the other tests."""
import os,sys,json,shutil,subprocess,tempfile,time,base64
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PASS='made-up-board-only';os.environ.update(PROPLINE_KEY='none',BOARD_PASS=PASS);sys.path.insert(0,HERE)
import common;from playwright.sync_api import sync_playwright
OLD=sys.argv[1] if len(sys.argv)>1 else None;bad=n=0;FONTS=os.environ.get('FONTS')
CSS=''.join(f"@font-face{{font-family:'{f}';font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(open(f'{FONTS}/node_modules/@fontsource/{d}/files/{d}-latin-{w}-normal.woff2','rb').read()).decode()})}}" for f,d,W in(('Barlow','barlow',(400,600)),('Barlow Condensed','barlow-condensed',(700,))) for w in W) if FONTS else ''
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else str(x)[:700],flush=True)
sp=lambda:dict(rows=[],games=[],gl=[],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None,star=None)
B=dict(lv=dict(nfl={},nba={}),lg=dict(nfl={},nba={}),asof='2026-12-31T23:40:00Z',sports=dict(nfl=sp(),nba=sp(),mlb=sp()));root=tempfile.mkdtemp();H='function start(BOARD){\n'
for nm,f in(('new',HERE+'/index.html'),('old',OLD)):
  if not f:continue
  os.makedirs(root+'/'+nm);t=open(f).read();assert H in t;open(f'{root}/{nm}/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'));json.dump(dict(common.lock(json.dumps(B).encode()),ver='x',at=B['asof']),open(f'{root}/{nm}/board.json','w'))
srv=subprocess.Popen([sys.executable,'-m','http.server','8974','-d',root],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
SEE="""(()=>{const R=e=>{const r=e.getBoundingClientRect();return{l:r.left,r:r.right,t:r.top,b:r.bottom,w:r.width,h:r.height,m:(r.left+r.right)/2}},q=s=>document.querySelector(s),e=q('#sp');return{w:document.documentElement.clientWidth,sw:document.documentElement.scrollWidth,head:R(q('header')),h1:R(q('header h1')),h1lines:Math.round(R(q('header h1')).h/parseFloat(getComputedStyle(q('header h1')).fontSize)),btn:R(q('.hb')),when:R(q('.when')),row:R(e),can:e.scrollWidth-e.clientWidth,more:e.parentNode.classList.contains('more'),hb:[...document.querySelectorAll('.hb button')].map(R),b:[...e.children].map(b=>({k:b.dataset.sp||'',off:b.disabled,on:b.getAttribute('aria-pressed')=='true',name:b.querySelector('span').textContent,say:b.getAttribute('aria-label')||'',bg:getComputedStyle(b).backgroundImage,...R(b),i:R(b.querySelector('svg')),s:R(b.querySelector('span')),e:b.querySelector('.lk')?R(b.querySelector('.lk')):null,soon:b.querySelector('.lk')?'Soon':''}))}})()"""
ST="JSON.stringify([S.sp,S.v,S.pg,S.sz,S.side,S.g,S.ap,document.body.className,document.querySelector('meta[name=theme-color]').content])"
try:
 with sync_playwright() as p:
  E_=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if E_=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None,args=['--no-sandbox']);print('browser',E_,b.version)
  def opn(nm='new',w=393,h=760,dark=0,saved=None,inset=None):
    c=b.new_context(viewport=dict(width=w,height=h),color_scheme='dark' if dark else 'light',timezone_id='America/Chicago',device_scale_factor=3,has_touch=True);q=c.new_page();q.er=[];q.rq=[];q.on('pageerror',lambda e:q.er.append(str(e)))
    def go(r):
      u=r.request.url
      if 'googleapis' in u and FONTS:return r.fulfill(content_type='text/css',body=CSS)
      if 'localhost' in u:return r.continue_()
      if 'fonts.' not in u:q.rq.append(u.split('?')[0])
      return r.continue_() if 'fonts.' in u else r.abort()
    q.route('**/*',go);q.add_init_script(f"localStorage.setItem('propboard-pass','{PASS}');"+(f"if(!sessionStorage.x){{sessionStorage.x=1;localStorage.setItem('propboard3',{json.dumps(json.dumps(saved))})}}" if saved else ''))
    if inset and E_!='webkit':c.new_cdp_session(q).send('Emulation.setSafeAreaInsetsOverride',{'insets':dict(top=inset[0],bottom=inset[1])})
    q.goto(f'http://localhost:8974/{nm}/');q.wait_for_selector('#sp button',timeout=60000);q.evaluate('document.fonts.ready.then(()=>1)');return q,(lambda x:q.evaluate('c=>window.__ev(c)',x))
  for w,h in((320,568),(360,740),(375,667),(390,760),(393,760),(402,780),(430,850),(440,870),(852,393)):
    for dark in(0,1):
      q,E=opn(w=w,h=h,dark=dark);at=f'{w}x{h} {"dark" if dark else "light"}'
      for k in('nfl','nba','both'):
        q.tap(f'#sp [data-sp={k}]');x=q.evaluate(SEE);T=x['b'];A=[y for y in T if not y['off']]
        ck(f'{at} {k}: page is not wider than the phone, title on one line, clear of the buttons',x['sw']<=x['w'] and x['h1lines']==1 and x['h1']['r']<=x['btn']['l'] and x['btn']['r']<=x['w']-15,(x['sw'],x['h1'],x['btn']))
        ck(f'{at} {k}: tiles and buttons are 44 or more',all(y['w']>=44 and y['h']>=44 for y in T) and all(q.evaluate("()=>['lvb','rl'].map(i=>{const b=document.getElementById(i),r=b.getBoundingClientRect(),m=r.left+r.width/2,y=(r.top+r.bottom)/2;return r.width>=44&&[y-21,y+21].every(v=>document.elementFromPoint(m,v)?.closest('button')==b)})")));ck(f'{at} {k}: icons 46, names under them, centered',all(abs(y['i']['w']-46)<.6 and y['s']['t']>=y['i']['b'] and abs(y['i']['m']-y['m'])<1 and abs(y['s']['m']-y['m'])<1 and y['s']['l']>=y['l']-.5 and y['s']['r']<=y['r']+.5 for y in T),[y['name'] for y in T])
        ck(f'{at} {k}: every sport that is on is in full view without sliding',all(y['l']>=0 and y['r']<=x['w'] for y in A),[(y['name'],y['r']) for y in A]);ck(f'{at} {k}: one bright tile, the right one',[y['k'] for y in T if y['on']]==[k] and [y['k'] for y in T if y['bg']!='none']==[k])
        ck(f'{at} {k}: the lock does not run into the next tile',all(y['e']['r']<=y['r']+4 for y in T if y['e']),[(y['name'],y['e']['r']-y['r']) for y in T if y['e']])
      ck(at+': no errors',not q.er,q.er);head=x['head']['h'];q.context.close()
    print('   header',w,round(head))
  q,E=opn();x=q.evaluate(SEE);T=x['b'];ck('the order: All Sports, what is on, then the rest',[y['name'] for y in T]==['All','NFL','NBA','MLB','NHL','PGA','College FB','College BB','Soccer','UFC/MMA','Tennis','WNBA'],[y['name'] for y in T]);ck('nine are quiet, locked and say so to a screen reader',sum(y['off'] for y in T)==9 and all(y['soon']=='Soon' and y['say'].endswith(', coming soon') and not y['k'] for y in T if y['off']) and not any(y['soon'] for y in T if not y['off']) and T[0]['say']=='All Sports')
  ck('there is more to slide to, and it shows',x['can']>100 and x['more'],x['can']);q.evaluate("document.getElementById('sp').scrollLeft=9999");q.wait_for_timeout(150);y=q.evaluate(SEE);ck('at the end the last one is in full view and the fade is gone',y['b'][-1]['r']<=y['w'] and not y['more'],y['b'][-1]);s0=E("$('sp').scrollLeft");E('draw()');ck('a redraw does not throw the row back',E("$('sp').scrollLeft")==s0)
  # a sport that is not on does nothing, however it is touched
  before=E("JSON.stringify([S,Object.keys(DATA),document.querySelector('main').innerHTML.length])");rq=len(q.rq);E("document.querySelectorAll('#sp button:disabled').forEach(b=>{b.click();b.dispatchEvent(new MouseEvent('click',{bubbles:true}));b.querySelector('svg').dispatchEvent(new MouseEvent('click',{bubbles:true}))})");z=q.locator('#sp button:disabled').last.bounding_box();q.touchscreen.tap(z['x']+30,z['y']+30);q.wait_for_timeout(200)
  ck('tapping the quiet ones changes nothing and asks for nothing',E("JSON.stringify([S,Object.keys(DATA),document.querySelector('main').innerHTML.length])")==before and len(q.rq)==rq);ck('a board that carries a sport that is off: still off',E("DATA.mlb=B0.sports.mlb;draw();have().join()")=='nfl,nba' and q.locator('#sp [data-sp=mlb]').count()==0);ck('on, but not on the board: does not show',E("SPORT.nhl.on=1;const a=have().join();SPORT.nhl.on=0;a")=='nfl,nba')
  ck('one line turns a sport on, and it joins the ones that are on',E("SPORT.mlb.on=1;const a=have().join()+'|'+soon().length;SPORT.mlb.on=0;delete DATA.mlb;draw();a")=='nfl,nba,mlb|8')
  # All Sports only where it works
  q.tap('#sp [data-sp=both]')
  for i,v in enumerate(E("[...document.querySelectorAll('#nav button')].map(b=>b.dataset.view)")):
    q.tap(f'#nav [data-view={v}]');y=q.evaluate(SEE);ck(f'{v}: All Sports is there, one sport is picked',y['b'][0]['k']=='both' and sum(t['on'] for t in y['b'])==1);q.evaluate("document.getElementById('sp').scrollLeft=0");q.tap('#sp [data-sp=both]');ck(f'{v}: All Sports opens both on Picks, in its own look',E("[S.v,S.both,S.sp!='',allon(),document.body.hasAttribute('data-all')].join()")=='picks,true,true,true,true');q.tap(f'#nav [data-view={v}]');ck(f'{v}: the All look only where both show',E("document.body.hasAttribute('data-all')")==(v=='picks'))
  # Live now
  LV="LJ={at:new Date().toISOString(),games:[{id:'a',s:'nfl',n:'X at Y',a:'X',h:'Y',st:{a:7,h:3,ck:'1:00',per:'2nd'},every:2},{id:'b',s:'nba',n:'P at Q',a:'P',h:'Q',st:{a:50,h:51},half:true,every:2},{id:'c',s:'mlb',n:'M at N',a:'M',h:'N',st:{a:1,h:0},every:2}]};lf=Date.now();"
  E(LV+"S.both=false;S.v='picks';S.sp='nba';draw(1)");q.tap('#lvb');ck('Live now opens in the sport he was in',E("S.v+S.sp+allon()")=='livenbafalse' and E("$('lall').hidden&&!$('lone').hidden"));q.tap('#sp [data-sp=both]');t=E("$('lall').innerText");ck('Live now, All Sports: both sports, halftime said, nothing of a sport that is off',all(k in t for k in('NFL','NBA','X 7, Y 3','P 50, Q 51','Halftime')) and 'M 1' not in t and 'MLB' not in t,t);ck('and the one-sport part is away',E("$('lone').hidden&&$('lz').hidden"))
  q.tap('[data-la=a]');ck('a tap opens that game in its own sport',E("[S.sp,S.both,S.lg,S.v].join()")=='nfl,false,a,live' and E("!$('lone').hidden&&$('lall').hidden"));q.tap('#sp [data-sp=nba]');ck('NBA from there: NBA only',E("S.sp+lgames().map(g=>g.id).join()")=='nbab');E("LJ=null;S.both=true;draw()");ck('no live games: says so, no error',E("$('lall').innerText").count('No live games right now')==2 and not q.er,q.er);ck('the row asks for nothing by itself',all('live' in u for u in q.rq),q.rq)
  q.context.close();q,E=opn(saved=dict(sp='nba',v='picks',both=True,sz=4,g={},side=dict(nfl='b',nba='o')));ck('his saved Both opens as All Sports, size and sides kept',E("[allon(),S.sz,S.side.nba,S.sp].join()")=='true,4,o,nba');q.context.close()
  if E_!='webkit':
    for top,bot in((59,34),(47,34),(20,0)):q,E=opn(inset=(top,bot));x=q.evaluate(SEE);ck(f'Home Screen app, {top} on top: title, buttons and row are under the clock',min(x['h1']['t'],x['btn']['t'])>=top and x['row']['t']>x['when']['b']-1,(x['h1'],x['btn']));ck(f'and the tabs clear the bar at the bottom ({bot})',q.evaluate("parseFloat(getComputedStyle(document.getElementById('nav')).paddingBottom)")==bot);q.context.close()
  q,E=opn();q.tap('#rl');q.wait_for_timeout(100);ck('the round arrow refreshes and says so',E("$('pt').textContent")!='' and q.locator('#rl').get_attribute('aria-label')=='Refresh');q.context.close()
  if OLD:
    def walk(nm): # the same words, wherever they sit on the page
      q,E=opn(nm);o=[]
      for s in('nfl','nba','both','nba','nfl'):q.tap(f'#sp [data-sp={s}]');o.append((s,json.loads(E(ST))[:8 if s=='both' else 9],E('!!S.both')))
      for v in E("[...document.querySelectorAll('#nav button')].map(b=>b.dataset.view)"):
        q.tap(f'#nav [data-view={v}]')
        for s in('nba','nfl'):q.tap(f'#sp [data-sp={s}]');o.append((v,s,E(ST),sorted(x for x in E("document.querySelector('main').innerText").split('\n') if x)))
      q.tap('#nav [data-view=picks]');q.tap('#lvb');o.append(E(ST));r=sorted(set(q.rq));e=q.er;q.context.close();return o,r,e
    a,b_=walk('old'),walk('new');ck('every choice and every tab ends up as it did before, same words on the page',a[0]==b_[0],[(x,y) for x,y in zip(a[0],b_[0]) if x!=y][:1]);ck('it asks the same addresses as before',a[1]==b_[1],(a[1],b_[1]))
  # one card, Review slip, and All Sports says what the slip says
  q,E=opn();ck('no slip: no Review button, no boost row',E("$('rv').hidden&&$('bb').hidden"));E("RV=false;slip()");ck('closed to start',E("!$('slip').classList.contains('rv')&&$('rv').getAttribute('aria-pressed')=='false'"));E("$('rv').click()");ck('one tap opens it, the next closes it',E("$('slip').classList.contains('rv')&&$('rv').textContent=='Done'") and E("$('rv').click(),!$('slip').classList.contains('rv')&&$('rv').textContent=='Review slip'"))
  src=open(HERE+'/index.html').read();ck('the slip and All Sports use the same leg warnings',src.count('${lwarn(x)}')==2);ck('and All Sports takes its price and shared game words from the slip itself',"esc($('vd').textContent)" in src and "$('pn').querySelector('.be')?.outerHTML" in src);ck('nothing the page asks for names a sport that is off',not any(k in u.lower() for u in q.rq for k in('mlb','nhl','pga','golf','soccer','mma','tennis','wnba')) and not q.er,q.er);q.context.close()
  # jerseys: one place for a team's colors, rows up close, matchup cards whole
  q,E=opn();r=E("JSON.stringify((()=>{const bad=[];let n=0;for(const sp of ['nfl','nba'])for(const t in TC[sp]){n++;S.sp=sp;const[a,b]=jkit(sp,t),A=jy(t),B=jy(t,54,1);for(const x of[A,B]){if(!x.includes('='+String.fromCharCode(34)+a)||!x.includes(b))bad.push(t+' color');if(!x.includes('>'+t+'</text>')||!x.includes('textLength'))bad.push(t+' letters')}if(jcon(a,jink(a,b))<4.3)bad.push(t+' hard to read')}return[n,bad]})())");n_,bad_=json.loads(r);ck('every team: same colors in both jerseys, letters always fit and can be read',n_==62 and not bad_,r);ck('NFL and NBA jerseys are the same size',E("(S.sp='nfl',jy('KC').match(/width=\"\\d+\"/)[0])==(S.sp='nba',jy('BOS').match(/width=\"\\d+\"/)[0])"));q.context.close()
finally:srv.terminate();shutil.rmtree(root,ignore_errors=True)
print('SPORT ROW TESTS',n,'failed',bad);sys.exit(bool(bad))
