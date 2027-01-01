"""Record before and after it was folded into groups: the same words and numbers in the same order, closed or open. And Settings at every size. Counts only."""
import sys,os,json,re,time,subprocess,shutil,urllib.request
from playwright.sync_api import sync_playwright
U='https://schuett55.github.io/prop-board/';H='function start(BOARD){\n';S=[]
for i,src in enumerate(('live','here')):
  d=f'/tmp/rc{i}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);t=urllib.request.urlopen(U+f'index.html?{time.time():.0f}').read().decode() if src=='live' else open('index.html').read();open(d+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'))
  if src=='live':urllib.request.urlretrieve(U+f'board.json?{time.time():.0f}',d+'/board.json')
  else:shutil.copy('/tmp/rc0/board.json',d);shutil.copytree('cast',d+'/cast')
  S.append(subprocess.Popen([sys.executable,'-m','http.server',str(8990+i),'--bind','127.0.0.1','-d',d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
time.sleep(1);at=json.load(open('/tmp/rc0/board.json'))['at'];bad=0
with sync_playwright() as p:
  eng=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if eng=='webkit' else p.chromium.launch(executable_path=os.environ['EXE']);o=dict(p.devices['iPhone 15']);o.pop('default_browser_type')
  def page(i,w=390,h=844):
    o.update(viewport=dict(width=w,height=h));c=b.new_context(**o);g=c.new_page();g.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url or 'fonts.g' in r.request.url else r.abort());g.add_init_script(f"localStorage.setItem('propboard-pass',{json.dumps(os.environ['BOARD_PASS'])})");g.clock.set_fixed_time(at);g.goto(f'http://localhost:{8990+i}/');g.wait_for_selector('#nav button',timeout=60000);g.wait_for_timeout(700);return g
  A,B=page(0),page(1);norm=lambda s:re.sub(r'\s+',' ',s).strip()
  for ap in('ud','pp'):
    for sp in('nfl','nba'):
      R=[]
      for g in(A,B):
        if g.locator('#ap').count():g.evaluate("window.__ev(\"S.v='picks';S.both=false;draw(1)\")");g.select_option('#ap',ap)
        g.evaluate(f"window.__ev(\"S.sp='{sp}';S.both=false;S.v='record';draw(1)\")");g.wait_for_timeout(200)
        g.evaluate("document.querySelectorAll('#rc details').forEach(d=>d.open=true)");R.append(norm(g.evaluate("document.querySelector('#rc').textContent")))
      ok=R[0]==R[1];bad+=not ok;print('REC',ap,sp,'same words and numbers' if ok else 'DIFFERENT','characters',len(R[0]),len(R[1]),'| groups',B.locator('#rc .pp-record-group').count())
  for w,h in((320,568),(375,667),(390,844),(440,956)):
    for tries in range(3):
      g=page(1,w,h);r=g.evaluate("(()=>{const r=document.querySelector('#pp-settings').getBoundingClientRect(),e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return [Math.round(r.left),Math.round(r.top),Math.round(r.width),!!(e&&e.closest('#pp-settings'))]})()")
      try:g.locator('#pp-settings').tap(timeout=4000);ok=g.evaluate("document.querySelector('#ppSettings').open")
      except Exception as x:ok=False
      bad+=not ok;print('REC settings',w,r,'opens' if ok else 'FAILS')
[s.kill() for s in S];print('REC bad',bad);sys.exit(bool(bad))
