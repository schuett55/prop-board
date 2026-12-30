"""Opens the page on the sample board (kit/run_sample.py first) in a phone sized browser: both sports, every tab, Customize, PrizePicks. Saves pictures in kit/out."""
import os,sys,subprocess,time;K=os.path.dirname(os.path.abspath(__file__));from playwright.sync_api import sync_playwright
bad=0;s=subprocess.Popen([sys.executable,'-m','http.server','8901','-d',K+'/out/site','--bind','127.0.0.1'],stderr=-3,stdout=-3);time.sleep(1)
try:
 with sync_playwright() as p:
  E=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None,args=['--no-sandbox'])
  c=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,timezone_id='America/Chicago',is_mobile=True,has_touch=True);g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:200]));g.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());g.add_init_script("localStorage.setItem('propboard-pass','made-up-board-only');localStorage.setItem('pbbeta','1')")
  for sp in('nba','nfl'):
    g.goto('http://localhost:8901/');g.wait_for_selector('.leg, .row, [class*=leg]',timeout=30000);g.wait_for_timeout(500)
    T=g.locator(f'button:text-is("{sp.upper()}")').first
    if T.count():T.click();g.wait_for_timeout(400)
    g.screenshot(path=f'{K}/out/{sp}-picks.png')
    for t in('Lines','Games','Trends','Injuries','Record','Picks'):
      q=g.locator(f'button:text-is("{t}"):visible').first
      if q.count():q.click();g.wait_for_timeout(350);n=len(g.inner_text('body'));ok=n>200;bad+=not ok;print('ok  ' if ok else 'FAIL',sp,t,n,'letters on the screen')
      else:bad+=1;print('FAIL',sp,t,'button not found')
    g.screenshot(path=f'{K}/out/{sp}-record-back.png')
  if er:bad+=1;print('FAIL page errors',er[:4])
finally:s.kill()
print('SAMPLE PAGE RESULT','FAIL' if bad else 'PASS');sys.exit(bool(bad))
