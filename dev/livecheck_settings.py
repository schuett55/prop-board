"""Why one Settings tap failed in the walk, and what Record shows closed against before. Labels and counts only, no results."""
import sys,os,json,re,time,subprocess,shutil,urllib.request,collections
from playwright.sync_api import sync_playwright
U='https://schuett55.github.io/prop-board/';H='function start(BOARD){\n';S=[]
for i,src in enumerate(('live','here')):
  d=f'/tmp/rc{i}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);t=urllib.request.urlopen(U+f'index.html?{time.time():.0f}').read().decode() if src=='live' else open('index.html').read();open(d+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'))
  if src=='live':urllib.request.urlretrieve(U+f'board.json?{time.time():.0f}',d+'/board.json')
  else:shutil.copy('/tmp/rc0/board.json',d);shutil.copytree('cast',d+'/cast')
  S.append(subprocess.Popen([sys.executable,'-m','http.server',str(8990+i),'--bind','127.0.0.1','-d',d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
time.sleep(1);at=json.load(open('/tmp/rc0/board.json'))['at']
TOP="()=>{const b=document.querySelector('#pp-settings').getBoundingClientRect(),o=[];for(const[x,y]of[[.5,.5],[.1,.1],[.9,.1],[.1,.9],[.9,.9]]){const e=document.elementFromPoint(b.left+b.width*x,b.top+b.height*y);o.push(e&&e.closest('#pp-settings')?'ok':e?e.tagName+'#'+e.id+'.'+e.className:'nothing')}const q=document.querySelector('dialog[open]');return [...new Set(o)].join(',')+(q?' | open box: '+q.id:'')+' | top '+Math.round(b.top)}"
with sync_playwright() as p:
  b=p.webkit.launch();o=dict(p.devices['iPhone 15']);o.pop('default_browser_type');N=collections.Counter()
  def page(i,w,h,dark,frozen):
    o.update(viewport=dict(width=w,height=h),color_scheme='dark' if dark else 'light',timezone_id='America/Chicago');c=b.new_context(**o);g=c.new_page();g.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url or 'fonts.g' in r.request.url else r.abort());g.add_init_script(f"localStorage.setItem('propboard-pass',{json.dumps(os.environ['BOARD_PASS'])})")
    if frozen:g.clock.install(time=at)
    else:g.clock.set_fixed_time(at) if i==0 else 0
    g.goto(f'http://localhost:{8990+i}/');g.wait_for_selector('#nav button',timeout=60000);return g
  def tap(g,how,to=2500):
    N[how,'tries']+=1
    try:
      g.locator('#pp-settings').tap(timeout=to)
      ok=g.evaluate("document.querySelector('#ppSettings').open")
      if not ok:raise Exception('tapped, did not open')
      N[how,'opened']+=1;return True
    except Exception as x:N[how,'FAILED']+=1;print('SET FAIL',how,'| on top:',g.evaluate(TOP),'|',re.sub(r'https?://\S+','',' / '.join(l.strip() for l in str(x).split('\n') if l.strip()))[:600]);return False
  def close(g):g.evaluate("document.querySelector('#ppSettings').open&&document.querySelector('#ppSettings').close()")
  # exactly as the walk did it: clock held still, first tap after opening, in the same order of sizes
  for w,h,d in((390,844,0),(390,844,1),(320,568,0),(440,956,1)):
    for k in range(4):
      g=page(1,w,h,d,1);g.clock.run_for(1500);tap(g,f'like the walk {w} {"dark" if d else "light"}');g.context.close()
  # clock running, like a phone
  for w,h in((320,568),(375,667),(390,844),(440,956)):
    for d in(0,1):
      g=page(1,w,h,d,0);m=f'{w} {"dark" if d else "light"}';tap(g,'the moment it opens');close(g)
      for k in range(12):tap(g,'again and again');close(g)
      g.locator('#jp button').filter(has_text='Prop').tap();g.wait_for_timeout(900)
      for k in range(12):tap(g,'while a character moves');close(g);g.wait_for_timeout(60)
      for k in range(4):g.evaluate('scrollTo(0,900)');g.wait_for_timeout(80);g.evaluate('scrollTo(0,0)');tap(g,'right after scrolling');close(g)
      for t in range(6):g.locator('#nav button').nth(t).tap();tap(g,'every tab');close(g)
      for k in range(3):
        tap(g,'switching light and dark');[g.locator(f'[data-pp-theme={z}]').tap() for z in('dark','light','system')];g.locator('#pp-close').tap()
      over=g.evaluate(TOP);N['anything over the button',over.split(' | top')[0]]+=1;g.context.close()
  for(a,c),n in sorted(N.items()):print('SET',a,'|',c,n)
  A,B=page(0,390,844,0,0),page(1,390,844,0,0);B.clock.set_fixed_time(at)
  for ap in('ud','pp'):
    for sp in('nfl','nba'):
      R=[]
      for g in(A,B):
        g.evaluate("window.__ev(\"S.v='picks';S.both=false;draw(1)\")");g.select_option('#ap',ap);g.evaluate(f"window.__ev(\"S.sp='{sp}';S.both=false;S.v='record';draw(1)\")");g.wait_for_timeout(250)
        R.append((g.evaluate("document.querySelector('#rc').innerText.length"),g.evaluate("[...document.querySelectorAll('#rc h3')].map(h=>h.textContent)"),g.evaluate("window.__ev(`JSON.stringify([DATA[S.sp].rec,DATA[S.sp].rows.length,DATA[S.sp].star])`)"),g.evaluate("document.querySelectorAll('#rc tr').length"),g.evaluate("Object.keys(localStorage).sort().join()")))
      a,c=R;print('RCD',ap,sp,'| text showing before',a[0],'after',c[0],'| headings the same',a[1]==c[1],'| record data the same',a[2]==c[2],'| table rows',a[3],c[3],'| saved names',a[4],'/',c[4]);print('RCH',ap,sp,json.dumps(c[1]))
[s.kill() for s in S]
