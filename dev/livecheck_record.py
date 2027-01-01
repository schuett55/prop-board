"""Which part of Record is wider than a 320 phone. Control names and sizes only."""
import sys,os,json,re,time,subprocess,shutil,urllib.request
from playwright.sync_api import sync_playwright
d='/tmp/rs';shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
for f in('index.html','board.json'):open(f'{d}/{f}','wb').write(urllib.request.urlopen(f'https://schuett55.github.io/prop-board/{f}?{time.time():.0f}').read())
t=open(d+'/index.html').read();H='function start(BOARD){\n';open(d+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'))
srv=subprocess.Popen([sys.executable,'-m','http.server','8977','--bind','127.0.0.1','-d',d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
with sync_playwright() as p:
  b=p.webkit.launch();o=dict(p.devices['iPhone 15']);o.pop('default_browser_type')
  for w in(320,340,360,375,390):
    o.update(viewport=dict(width=w,height=568));c=b.new_context(**o);g=c.new_page();g.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url or 'fonts.g' in r.request.url else r.abort());g.add_init_script(f"localStorage.setItem('propboard-pass',{json.dumps(os.environ['BOARD_PASS'])})");g.goto('http://localhost:8977/');g.wait_for_selector('#nav button',timeout=60000);g.wait_for_timeout(1500);g.evaluate("window.__ev(\"S.v='record';draw(1)\")");g.wait_for_timeout(500)
    print('REC',w,json.dumps(g.evaluate("""()=>{const W=innerWidth,o=[];for(const e of document.querySelectorAll('body *')){const r=e.getBoundingClientRect();if(e.offsetParent&&r.width&&r.right>W+1){let x=e.parentElement,s=0;while(x&&x!=document.body){if(['auto','scroll','hidden','clip'].includes(getComputedStyle(x).overflowX)){s=1;break}x=x.parentElement}if(!s)o.push([e.tagName+'#'+(e.id||e.closest('[id]')?.id)+'.'+e.className,Math.round(r.left),Math.round(r.right),getComputedStyle(e).whiteSpace])}}return {over:document.documentElement.scrollWidth-W,o:o.slice(0,8)}}""")))
    if w==320:print('REC font',g.evaluate("document.fonts.check('16px Inter')||document.fonts.size"));print('REC sw',g.evaluate("['swb','swo'].map(i=>{const e=document.getElementById(i);if(!e)return i;const r=e.getBoundingClientRect(),l=e.labels&&e.labels[0],q=l&&l.getBoundingClientRect();return [i,e.type,r.height,l&&[q.width,q.height]]})"))
    c.close()
srv.kill()
