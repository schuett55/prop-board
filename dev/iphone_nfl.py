"""The football beta by touch in Safari's engine: turned on under Record by a tap, one game on paper, all games, turned off. python dev/iphone_nfl.py INDEX.html BOARD.json. Counts only."""
import sys,os,json,time,shutil,subprocess
from playwright.sync_api import sync_playwright
idx,board=sys.argv[1:3];d='/tmp/ipsite2';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);H='function start(BOARD){\n';t=open(idx).read();open(d+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'));shutil.copy(board,d+'/board.json');at=json.load(open(board))['at'];srv=subprocess.Popen([sys.executable,'-m','http.server','8962','-d',d],stderr=-3,stdout=-3);time.sleep(1);bad=[];n=0
def ck(name,ok):
  global n;n+=1
  if not ok:bad.append(name)
try:
  with sync_playwright() as p:
    eng=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if eng=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None)
    for dev,(w,h),dark in(('iPhone 15',(393,659),0),('iPhone 15 dark',(393,659),1),('iPhone SE',(320,568),0),('sideways',(734,343),0)):
      o=dict(p.devices['iPhone 15']);o.pop('default_browser_type',None);o.update(viewport=dict(width=w,height=h),color_scheme='dark' if dark else 'light',timezone_id='America/Chicago');c=b.new_context(**o);g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:200]));g.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());g.clock.install(time=at);g.add_init_script("localStorage.setItem('propboard-pass',"+json.dumps(os.environ['BOARD_PASS'])+")")
      def load():g.goto('http://localhost:8962/');g.wait_for_selector('#nav button',timeout=60000);g.clock.run_for(1500);g.clock.set_fixed_time(at)
      E=lambda q:g.evaluate('c=>window.__ev(c)',q);T=lambda q:(g.locator("#rv").tap(timeout=8000) if q.startswith("#legs") and g.locator(q).count() and not g.locator(q).first.is_visible() and g.locator("#rv").is_visible() else 0,print('  tap',q) if os.environ.get('LOCAL')=='2' else 0,g.locator(q).first.scroll_into_view_if_needed(timeout=8000),g.locator(q).first.tap(timeout=8000));fit="document.documentElement.scrollWidth<=innerWidth&&['od','pa','pn'].every(i=>{const r=document.createRange();r.selectNodeContents($(i));const q=r.getBoundingClientRect();return q.left>=0&&q.right<=innerWidth-8})&&(()=>{const R=i=>{const r=document.createRange();r.selectNodeContents($(i));return r.getBoundingClientRect()},a=R('od'),b=R('pa');return a.right<=b.left+1||a.bottom<=b.top+1})()"
      load();E("S.sp='nfl';S.both=false;S.v='picks';S.pg='slip';S.sz=3;S.bt='5';sides();draw(1)");ck(dev+' off to begin with',E("$('cz').hidden"))
      auto=E("cur().map(x=>x.d.id+x.s).join()");T('#nav [data-view=record]');T('#btb');T('#nav [data-view=picks]');ck(dev+' on after a tap',E("BETA&&(!cur().length||!$('cz').hidden)"));ck(dev+' Auto the same',E("cur().map(x=>x.d.id+x.s).join()")==auto)
      gk=E("upg().map(g=>g.k)")
      if not gk:print('IPHONE NFL no football games left');c.close();continue
      for k in gk[:3]:
        E("S.g={nfl:["+json.dumps(k)+"]};OM={};CZM={};draw(1)")
        if not E('cur().length'):continue
        if E("$('czp').hidden"):T('#czt')
        T('#czm [data-czm=h]')
        if not E('cur().length'):continue
        ck(dev+' paper slip, nothing shown',E("$('od').textContent==NOTC&&$('pa').textContent==NOTC&&/not checked/.test($('pn').textContent)&&!$('tf').innerHTML"));ck(dev+' paper fits '+('' if E(fit) else str(E("[document.documentElement.scrollWidth,innerWidth,...['od','pa','pn'].map(i=>{const r=document.createRange();r.selectNodeContents($(i));const q=r.getBoundingClientRect();return Math.round(q.left)+'-'+Math.round(q.right)})]"))),E(fit));T('#legs .lkb');l=E('cz().lk[0].id');T('#shf');ck(dev+' paper lock stays',E('cur().some(x=>x.d.id=='+json.dumps(l)+')'));T('#czo summary') if not E("$('czo').open") else 0;T('[data-czk="0.45"]');ck(dev+' paper lowest chance',E('cz().mn==.45&&cur().every(x=>fs(x.d,x.s)>=.45)'));T('#czm [data-czm=a]');ck(dev+' back to Auto',E("!czon()&&/^1 in/.test($('od').textContent)&&!$('sh').hidden&&$('od').nextElementSibling.textContent=='estimated chance to hit'"));E('Object.assign(CZ.nfl,CZ0(),{open:true})')
      E("(()=>{const D={};for(const g of upg())(D[gday(g)]=D[gday(g)]||[]).push(g.k);S.g={nfl:Object.values(D).sort((a,b)=>b.length-a.length)[0]};OM={};CZM={};draw(1)})()")
      if not E('czno()') and E("cur().length==3"):
        T('#czm [data-czm=h]');ck(dev+' sliders on the full day',E("czon()&&!czp()&&!$('czw').hidden&&!$('czbt').hidden&&/^1 in/.test($('od').textContent)"));ck(dev+' beta fits',E(fit));T('#cza') if not E("$('cza').hidden") else 0;ck(dev+' reset stays open',E('czon()'));T('#czm [data-czm=p]');ck(dev+' payout',E("cz().m=='p'"));T('#czm [data-czm=a]');print('IPHONE NFL',dev,'full day tried')
      else:print('IPHONE NFL',dev,'no day with 3 games')
      load();ck(dev+' stays on for this phone',E('BETA'));E("S.sp='nfl';S.both=false;S.v='record';draw(1)");T('#btb');E("S.v='picks';draw(1)");ck(dev+' off again',E("!BETA&&$('cz').hidden"));ck(dev+' no page errors',not er);[print('IPHONE NFL error',x) for x in er[:3]] if os.environ.get('LOCAL') else 0;c.close()
finally:srv.kill()
print('IPHONE NFL checks',n,'failed',len(bad));[print('IPHONE NFL FAIL',x) for x in bad];print('IPHONE NFL RESULT','PASS' if not bad and n else 'FAIL');sys.exit(bool(bad) or not n)
