"""The release page in Safari's engine (WebKit) at iPhone sizes, used by touch like a person would. python dev/iphone.py INDEX.html BOARD.json. Counts only. Not the same as a real phone: he still tries it on his."""
import sys,os,json,time,shutil,subprocess
from playwright.sync_api import sync_playwright
idx,board=sys.argv[1:3];d='/tmp/ipsite';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);H='function start(BOARD){\n';t=open(idx).read();open(d+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'));shutil.copy(board,d);os.rename(d+'/'+os.path.basename(board),d+'/board.json');at=json.load(open(board))['at'];srv=subprocess.Popen([sys.executable,'-m','http.server','8961','-d',d],stderr=-3,stdout=-3);time.sleep(1);bad=[];n=0
def ck(name,ok):
  global n;n+=1
  if not ok:bad.append(name)
try:
  with sync_playwright() as p:
    eng=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if eng=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None);print('IPHONE engine',eng,b.version)
    for dev,(w,h),dark in(('iPhone 15',(393,659),0),('iPhone 15 dark',(393,659),1),('iPhone SE',(320,568),0),('iPhone 15 sideways',(734,343),0)):
      o=dict(p.devices['iPhone 15']);o.pop('default_browser_type',None);o.update(viewport=dict(width=w,height=h),color_scheme='dark' if dark else 'light',timezone_id='America/Chicago');c=b.new_context(**o);g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:200]));g.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());g.clock.install(time=at);g.add_init_script("localStorage.setItem('propboard-pass',"+json.dumps(os.environ['BOARD_PASS'])+")")
      def load():g.goto('http://localhost:8961/');g.wait_for_selector('#nav button',timeout=60000);g.clock.run_for(1500);g.clock.set_fixed_time(at)
      E=lambda q:g.evaluate('c=>window.__ev(c)',q);load();E("S.sp='nba';S.both=false;S.v='picks';S.pg='slip';S.sz=3;S.bt='5';sides();draw(1)");ck(dev+' Customize row there',not E("$('cz').hidden"));auto=E("cur().map(x=>x.d.id+x.s).join()")
      if E('czno()'):print('IPHONE',dev,'too few NBA games left on this board');continue
      T=lambda q:(g.locator("#rv").tap(timeout=8000) if q.startswith("#legs") and g.locator(q).count() and not g.locator(q).first.is_visible() and g.locator("#rv").is_visible() else 0,print('  tap',q) if os.environ.get('LOCAL') else 0,g.locator(q).first.scroll_into_view_if_needed(timeout=8000),g.locator(q).first.tap(timeout=8000));T('#czt');ck(dev+' opens',E("!$('czp').hidden"));T('[data-czm=h]');ck(dev+' hit chance on',E('czon()'))
      v0=E("$('czv').textContent");g.locator('#czg').evaluate("e=>e.scrollIntoView({block:'center'})");x=g.locator('#czg').bounding_box();g.touchscreen.tap(x['x']+x['width']*.35,x['y']+x['height']/2);v1=E("$('czv').textContent")
      if v1==v0:g.locator('#czg').evaluate("e=>{e.value=Math.floor(e.max*.35);e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}");v1=E("$('czv').textContent")
      ck(dev+' slider moves it',v1!=v0);same="Math.abs(worth(cur(),0,0).p-cur().reduce((a,x)=>a*fs(x.d,x.s),1))<1e-9&&new Set(cur().map(x=>x.d.g)).size==S.sz";ck(dev+' chance is its legs multiplied',E(same));ck(dev+' slider number and slip agree',E("Math.abs(100*worth(cur(),0,0).p-parseFloat($('czv').textContent))<=1.01"))
      for way in('#czm [data-czm=a]','#cza'):
        E("cz().m='h';cz().h=czstops('h',czall('h'))[1];draw()");T('#legs .lkb');T('#shf');T('#legs [data-w]:not([disabled])') if g.locator('#legs [data-w]:not([disabled])').count() else 0;moved=E("cur().map(x=>x.d.id+x.s).join()")!=auto
        if way=='#cza' and E("$('cza').hidden"):E("delete S.own[ok()];cz().lk=[];cz().h=20;draw()")
        if way=='#cza' and E("$('cza').hidden"):continue
        T(way);same=E("cur().map(x=>x.d.id+x.s).sort().join()")==",".join(sorted(auto.split(",")));clean="!cz().lk.length&&!cz().k&&!S.own[ok()]&&$('rs').hidden&&!$('legs').querySelector('.lkb[aria-pressed=true]')"
        if way=='#cza':
          far=E("Math.abs($('czg').getBoundingClientRect().left+11+($('czg').clientWidth-22)*($('czg').value/$('czg').max)-($('cza').getBoundingClientRect().left+$('cza').clientWidth/2))");ck(dev+' small Auto stays on the slider and resets',moved and same and far<30 and E(clean+"&&czon()&&!$('czd').hidden&&!$('czp').hidden&&/^Reset/.test($('czn').textContent)"))
          for by in('p','h'):
            T(f'[data-czm={by}]');E(f"cz().{by}=czstops('{by}',czall('{by}'))[0];draw()")
            if not E("$('cza').hidden"):T('#cza');ck(dev+' small Auto twice, '+by,E(clean+f"&&czon()&&cz().m=='{by}'") and E("cur().map(x=>x.d.id+x.s).sort().join()")==",".join(sorted(auto.split(","))));T('#cza');ck(dev+' tapping again keeps it open',E("czon()&&!$('czd').hidden"))
          v=E("$('czv').textContent");g.locator('#czg').evaluate("e=>{e.value=1;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}");ck(dev+' slider still works after a reset',E("$('czv').textContent")!=v and E("!/Reset/.test($('czn').textContent)"))
        else:ck(dev+' top Auto resets everything',moved and same and E(clean+"&&cz().m=='a'&&/^Best/.test($('st').textContent)"))
        T('[data-czm=h]')
      T('#legs .lkb');l=E("cz().lk[0].id");T('#shf');ck(dev+' lock stays through Shuffle',E("cur().some(x=>x.d.id=="+json.dumps(l)+")"));T('#legs .lkb[aria-pressed=true]');ck(dev+' unlocks',E('cz().lk.length')==0)
      T('[data-czm=p]');ck(dev+' payout on',E("cz().m=='p'&&/x$/.test($('czv').textContent)"));ck(dev+' payout and slip agree',E("Math.abs(worth(cur(),0,0).full/parseFloat($('czv').textContent)-1)<=.031"));T('#czc summary');ck(dev+' compare opens',E("$('czc').open&&$('czq').rows.length>=6"));T('#czo summary');T('[data-czk="0.5"]');ck(dev+' lowest chance works',E("cz().mn==.5&&cur().every(x=>fs(x.d,x.s)>=.5)"));T('[data-czk="0"]')
      sm=g.evaluate("[...document.querySelectorAll('#cz button,#cz summary,#legs button')].filter(e=>e.offsetParent&&!e.classList.contains('tg')&&e.id!='cza'&&(r=>{e.scrollIntoView({block:'center'});r=e.getBoundingClientRect();const x=r.left+r.width/2,y=r.top+r.height/2,ok=(a,b)=>{const h=document.elementFromPoint(a,b);return h&&(h==e||e.contains(h))};return r.width<43.5&&!(ok(x-21.5,y)&&ok(x+21.5,y))||r.height<43.5&&!(ok(x,y-21.5)&&ok(x,y+21.5))})()).length");ck(dev+' buttons big enough to tap',sm==0);fz=g.evaluate("[...document.querySelectorAll('#cz input[type=text]')].filter(e=>parseFloat(getComputedStyle(e).fontSize)<16).length");ck(dev+' typing will not zoom the page',fz==0)
      ck(dev+' row sits right under Overs only',E("(()=>{const a=$('ou').getBoundingClientRect(),b=$('cz').getBoundingClientRect();return b.top>=a.bottom&&b.top-a.bottom<=24&&b.left<=a.left+2})()"))
      ck(dev+' chances are called estimates',E("(()=>{const v=cz().m;cz().m='h';slip();const a=$('czl').textContent;cz().m=v;slip();return /^Estimated chance/.test(a)&&/stimated/.test($('czx').textContent)&&/Estimated chance/.test($('czq').textContent)&&/estimated chance/.test($('od').parentNode.textContent)&&/Payout needed to break even/.test($('czq').textContent)&&/not what it will pay/.test($('czy').textContent)})()"))
      ck(dev+' 30% note',E("(()=>{const c=cz(),k={m:c.m,h:c.h};c.m='h';const V=czstops('h',czall('h')),t=V.at(-1);c.h=t;slip();const w=worth(cur(),0,0).p>=.295,o=$('czh3').hidden==!w&&/limited history/.test($('czh3').textContent);Object.assign(c,k);slip();return o})()"))
      out=lambda:E("(()=>{const B=$('cz').getBoundingClientRect();return [...$('cz').querySelectorAll('*')].filter(e=>{const r=e.getBoundingClientRect();return e.id!='cza'&&e.offsetParent&&r.width&&(r.right>B.right+1||r.left<B.left-1||e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!='inline'&&e.clientWidth)}).length})()")
      for bo in('','25'):
        for m in('h','p'):E(f"S.bo='{bo}';S.bt='15';cz().m='{m}';slip()");ck(dev+' nothing runs out of the box '+m+bo,out()==0);ck(dev+' big numbers fit '+m+bo,E("(()=>{const w=document.documentElement;return w.scrollWidth<=innerWidth&&[$('od'),$('pa'),$('pn'),$('czv')].every(e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth-8})&&(!boost()||/before the boost/.test($('pn').textContent))})()"))
      E("S.bo='';S.bt='5';cz().m='p';slip()")
      hid=lambda:g.evaluate("(()=>{let n=0;for(const e of document.querySelectorAll('#ou button,#cz button,#cz summary,#cz input,#slip button,#legs button')){if(!e.offsetParent||e.disabled||e.tagName!='SUMMARY'&&e.closest('details:not([open])'))continue;e.scrollIntoView({block:'nearest'});const near=e.getBoundingClientRect();e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,h=document.elementFromPoint(x,y);if(!h||!(e==h||e.contains(h)||h.contains(e)&&h.tagName=='LABEL'))n++}return n})()")
      ck(dev+' no control stuck behind a bar',hid()==0)
      T('#czpl');ck(dev+' form is clear of the bars',hid()==0);ck(dev+' checkout form opens',E("!$('czf').hidden"));ck(dev+' no zoom in the form',g.evaluate("[...document.querySelectorAll('#czf input')].every(e=>parseFloat(getComputedStyle(e).fontSize)>=16)"));g.fill('#cze','5');g.fill('#czz','21.50');T('#czf [type=submit]');ck(dev+' slip saved',E("MYS.length==1&&MYS[0].pays==21.5&&JSON.parse(localStorage.getItem('pbslips')).length==1"));wd=E("document.documentElement.scrollWidth");ck(dev+' no sideways scroll',wd<=w)
      load();ck(dev+' opening it again starts on Auto',E("cz().m=='a'"));E("S.sp='nba';S.both=false;S.v='picks';S.pg='slip';S.sz=3;sides();draw(1)");ck(dev+' Auto is the same slip as before',E("cur().map(x=>x.d.id+x.s).join()")==auto);E("S.v='record';draw(1)");ck(dev+' My slips on Record after closing',E("!$('myz').hidden&&$('myl').children.length==1"));T('[data-myx]');ck(dev+' deleted',E('MYS.length')==0)
      E("S.v='picks';S.sp='nfl';draw(1)");ck(dev+' no row in football',E("$('cz').hidden"));ck(dev+' football numbers fit',E("document.documentElement.scrollWidth<=screen.width||document.documentElement.scrollWidth<=visualViewport.width+1"));E("S.sp='nba';draw(1);cz().m='h';cz().open=true;draw()")
      if E('!!B0.pp'):  # the way a person does it, with the dropdown, back and forth with Customize on and a player locked
        for _ in range(3):
          if g.locator('#legs .lkb[aria-pressed=false]').count():T('#legs .lkb')
          g.select_option('#ap','pp');ck(dev+' no row on PrizePicks',E("AP=='pp'&&$('cz').hidden&&!czon()&&!$('legs').querySelector('.lkb')&&cur().map(x=>x.d.id+x.s).join()==best(S.sz).map(x=>x.d.id+x.s).join()"));g.select_option('#ap','ud');ck(dev+' back on Underdog',E("AP=='ud'&&cur().every(x=>all[x.d.id]==x.d)&&(czno()||!$('cz').hidden)"))
          for v in('lines','trends','picks'):E(f"S.v='{v}';draw(1)")
      ck(dev+' no page errors',not er);[print('IPHONE error',x) for x in er[:3]] if os.environ.get('LOCAL') else 0
      c.close()
finally:srv.kill()
print('IPHONE checks',n,'failed',len(bad));[print('IPHONE FAIL',x) for x in bad];print('IPHONE RESULT','PASS' if not bad and n else 'FAIL');sys.exit(bool(bad) or not n)
