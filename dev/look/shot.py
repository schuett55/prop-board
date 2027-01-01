import sys,json;from playwright.sync_api import sync_playwright
import base64
F='/tmp/fonts/node_modules/@fontsource/';CSS=''.join(f"@font-face{{font-family:'{f}';font-style:{st};font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(open(f'{F}{d}/files/{d}-latin-{w}-{st}.woff2','rb').read()).decode()})}}" for f,d,W in(('Barlow','barlow',((400,'normal'),(500,'normal'),(600,'normal'))),('Barlow Condensed','barlow-condensed',((600,'normal'),(700,'normal'),(800,'italic')))) for w,st in W)
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/real/chrome-linux64/chrome',args=['--no-sandbox'])
  def opn(w,h,dark,inset=(59,34)):
    c=b.new_context(viewport=dict(width=w,height=h),device_scale_factor=2,color_scheme='dark' if dark else 'light',has_touch=True,is_mobile=True,timezone_id='America/Chicago');q=c.new_page();q.er=[];q.on('pageerror',lambda e:q.er.append(str(e)));q.route('**/*',lambda r:r.fulfill(content_type='text/css',body=CSS) if 'fonts.googleapis' in r.request.url else r.continue_() if r.request.url.startswith('file') else r.abort())
    if inset:c.new_cdp_session(q).send('Emulation.setSafeAreaInsetsOverride',{'insets':{'top':inset[0],'bottom':inset[1]}})
    q.goto('file:///tmp/navmock/test.html');q.wait_for_selector('#sp button');q.evaluate('document.fonts.ready.then(()=>1)');q.wait_for_timeout(1800);return q
  for w,h,dark in((393,852,0),(393,852,1),(320,568,0)):
    q=opn(w,h,dark,(59,34) if w>320 else (20,0));t=f'{w}{"d" if dark else "l"}'
    for nm,sel in(('nfl','#sp [data-sp=nfl]'),('nba','#sp [data-sp=nba]'),('all','#sp [data-sp=both]'),('live','#lvb'),('pk','#nav button:first-child'),('nfl2','#sp [data-sp=nfl]'),('rick','#jp [data-j=pd]')):
      q.tap(sel);q.wait_for_timeout(250);q.screenshot(path=f'/tmp/navmock/{t}_{nm}.png')
    q.evaluate("document.getElementById('sp').scrollLeft=9999");q.wait_for_timeout(200);q.screenshot(path=f'/tmp/navmock/{t}_far.png')
    print(t,'errors',q.er[:3],q.evaluate("[document.querySelector('header').getBoundingClientRect().height,document.documentElement.scrollWidth]"))
