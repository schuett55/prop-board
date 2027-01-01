"""The balls over NFL, NBA and Both: centered, fits every iPhone, light and dark, and choosing a sport works exactly as before. Made-up board, nothing asked for. python tests/test_sporttabs.py [OLD index.html]"""
import os,sys,json,shutil,subprocess,tempfile
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PASS='made-up-board-only';os.environ.update(PROPLINE_KEY='none',BOARD_PASS=PASS);sys.path.insert(0,HERE)
import common;from playwright.sync_api import sync_playwright
OLD=sys.argv[1] if len(sys.argv)>1 else None;SH=os.environ.get('SHOTS');bad=n=0
# The real fonts, when this machine can't reach Google: npm i @fontsource/barlow @fontsource/barlow-condensed, then FONTS=that folder
FONTS=os.environ.get('FONTS');import base64
CSS=''.join(f"@font-face{{font-family:'{f}';font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(open(f'{FONTS}/node_modules/@fontsource/{d}/files/{d}-latin-{w}-normal.woff2','rb').read()).decode()})}}" for f,d,W in(('Barlow','barlow',(400,600)),('Barlow Condensed','barlow-condensed',(700,))) for w in W) if FONTS else ''
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else str(x)[:600],flush=True)
sp=lambda:dict(rows=[],games=[],gl=[],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None,star=None)
B=dict(lv=dict(nfl={},nba={}),lg=dict(nfl={},nba={}),asof='2026-12-31T23:40:00Z',sports=dict(nfl=sp(),nba=sp()));root=tempfile.mkdtemp();H='function start(BOARD){\n'
for nm,f in(('new',HERE+'/index.html'),('old',OLD)):
  if not f:continue
  os.makedirs(root+'/'+nm);t=open(f).read();assert H in t;open(f'{root}/{nm}/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'));json.dump(dict(common.lock(json.dumps(B).encode()),ver='x',at=B['asof']),open(f'{root}/{nm}/board.json','w'))
srv=subprocess.Popen([sys.executable,'-m','http.server','8973','-d',root],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
SEE="""(()=>{const R=e=>e.getBoundingClientRect(),h=document.querySelector('header'),m=R(document.querySelector('header h1')),w=document.documentElement.clientWidth;return{sw:document.documentElement.scrollWidth,w,hh:Math.round(R(h).height),h1:[m.left,m.right,m.top,m.bottom,Math.round(m.height)],b:[...document.querySelectorAll('#sp button')].map(b=>{const r=R(b),g=b.querySelector('.balls'),s=[...b.querySelectorAll('svg')].map(R),l=b.lastElementChild&&R(b.lastElementChild),c=getComputedStyle(b);return{k:b.dataset.sp,on:b.getAttribute('aria-pressed'),name:b.textContent.trim(),l:r.left,r:r.right,h:r.height,w:r.width,t:r.top,mid:(r.left+r.right)/2,bg:c.backgroundColor,co:c.color,n:s.length,im:s.length?(s[0].left+s.at(-1).right)/2:null,lm:l?(l.left+l.right)/2:null,over:l&&s.length?l.top-s[0].bottom:null,in:s.every(x=>x.left>=r.left&&x.right<=r.right&&x.top>=r.top),vm:l&&s.length?((s[0].top+l.bottom)/2-(r.top+r.bottom)/2):0}})}})()"""
try:
 import time;time.sleep(1)
 with sync_playwright() as p:
  E_=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if E_=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None,args=['--no-sandbox'])
  def opn(nm,w,dark):
    c=b.new_context(viewport=dict(width=w,height=700),color_scheme='dark' if dark else 'light',timezone_id='America/Chicago',device_scale_factor=3);q=c.new_page();q.er=[];FONTS and q.route('**/fonts.googleapis.com/**',lambda z:z.fulfill(content_type='text/css',body=CSS));q.on('pageerror',lambda e:q.er.append(str(e)));q.add_init_script(f"localStorage.setItem('propboard-pass','{PASS}')");q.goto(f'http://localhost:8973/{nm}/');q.wait_for_selector('#sp button',timeout=30000);q.evaluate('document.fonts.ready.then(()=>1)');return c,q
  def walk(nm,w,dark,shot=False):
    c,q=opn(nm,w,dark);E=lambda x:q.evaluate('c=>window.__ev(c)',x);o=[]
    for k in('nfl','nba','both','nba','both','nfl'):
      q.click(f'#sp [data-sp={k}]');o.append((k,q.evaluate(SEE),E('JSON.stringify([S.sp,S.both,S.v,S.pg,S.sz,document.body.className])')))
      if shot and SH and len(o)<4:q.screenshot(path=f'{SH}/tabs_{w}_{"dark" if dark else "light"}_{k}.png',clip=dict(x=0,y=0,width=w,height=250))
    q.click('#nav button:nth-child(4)');o.append(('lines',q.evaluate(SEE),E('JSON.stringify([S.sp,S.both,S.v,S.pg])')));er=q.er;c.close();return o,er
  for w in(320,360,375,390,393,402,430,440):
    for dark in(0,1):
      o,er=walk('new',w,dark,w in(320,390));at=f'{w} wide {"dark" if dark else "light"}';A=[(k,x) for k,x,_ in o]
      ck(at+': nothing sticks out',all(x['sw']<=x['w'] and all(y['l']>=16-.5 and y['r']<=x['w']-16+.5 for y in x['b']) for _,x in A),A[0]);ck(at+': name and buttons do not touch',all(x['h1'][1]<=x['b'][0]['l'] for _,x in A),A[2][1]['h1']+[A[2][1]['b'][0]['l']])
      ck(at+': balls over the names, centered',all(y['in'] and y['over']>=0 and abs(y['im']-y['mid'])<.6 and abs(y['lm']-y['mid'])<.6 and abs(y['vm'])<2.5 for _,x in A for y in x['b']),A[0]);ck(at+': one ball, one ball, two',[y['n'] for y in A[0][1]['b']]==[1,1,2] and [y['n'] for y in A[-1][1]['b']]==[1,1]);ck(at+': 44 to tap',all(y['h']>=44 and y['w']>=44 for _,x in A for y in x['b']))
      ck(at+': the picked one is white, only one',all([y['bg'] for y in x['b'] if y['on']=='true']==['rgb(255, 255, 255)'] and all(y['co']=='rgb(20, 32, 26)' for y in x['b'] if y['on']=='true') for _,x in A));ck(at+': no errors',not er,er)
      if OLD:
        a,_=walk('old',w,dark);ck(at+': same choices, same words, same picked look as before',[(k,s,[(y['k'],y['on'],y['name'],y['bg'],y['co']) for y in x['b']]) for k,x,s in o]==[(k,s,[(y['k'],y['on'],y['name'],y['bg'],y['co']) for y in x['b']]) for k,x,s in a]);ck(at+': header no taller, title no more lines, buttons no wider',all(x['hh']<=y['hh'] and x['h1'][4]<=y['h1'][4] and (w<360 or x['b'][-1]['r']-x['b'][0]['l']<=y['b'][-1]['r']-y['b'][0]['l']+.6) for (_,x,_),(_,y,_) in zip(o,a)),[(x['hh'],y['hh']) for (_,x,_),(_,y,_) in zip(o,a)]);print('   header',a[2][1]['hh'],'->',o[2][1]['hh'],'title',a[2][1]['h1'][4],'->',o[2][1]['h1'][4],'buttons',round(a[2][1]['b'][-1]['r']-a[2][1]['b'][0]['l']),'->',round(o[2][1]['b'][-1]['r']-o[2][1]['b'][0]['l']))
  c,q=opn('new',390,0);E=lambda x:q.evaluate('c=>window.__ev(c)',x);x=E("""BALL.nhl=['NHL','<ellipse cx="12" cy="12" rx="10" ry="6"/>'];const d=document.createElement('div');d.innerHTML=sptab('nhl')+sptab('both',['nfl','nba','nhl'])+sptab('mlb');[d.querySelectorAll('svg').length,d.textContent]""")
  ck('a new sport is one line, one without a ball still shows its name',x==[4,'NHLBothMLB'],x);x=q.eval_on_selector('#sp button','e=>[e.innerText.trim(),e.querySelector(".balls").getAttribute("aria-hidden")]');ck('a screen reader hears only the name',x==['NFL','true'],x);c.close()
finally:srv.terminate();shutil.rmtree(root,ignore_errors=True)
print('SPORT TAB TESTS',n,'failed',bad);sys.exit(bool(bad))
