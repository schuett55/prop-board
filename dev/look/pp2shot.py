import base64,sys;from playwright.sync_api import sync_playwright;from PIL import Image
F='/tmp/fonts/node_modules/@fontsource/';CSS=''.join(f"@font-face{{font-family:'{f}';font-style:{st};font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(open(f'{F}{d}/files/{d}-latin-{w}-{st}.woff2','rb').read()).decode()})}}" for f,d,W in(('Barlow','barlow',((400,'normal'),(500,'normal'),(600,'normal'))),('Barlow Condensed','barlow-condensed',((700,'normal'),(800,'italic')))) for w,st in W)
def sheet(I,f,c):
  w=max(i.size[0] for i in I);h=max(i.size[1] for i in I);r=(len(I)+c-1)//c;o=Image.new('RGB',(c*(w+30)-30,r*(h+30)-30),'#6d726f')
  for i,x in enumerate(I):o.paste(x,((i%c)*(w+30),(i//c)*(h+30)))
  o.save(f)
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/real/chrome-linux64/chrome',args=['--no-sandbox'])
  def opn(w=393,h=852,dark=1,ins=(59,34)):
    c=b.new_context(viewport=dict(width=w,height=h),device_scale_factor=2,color_scheme='dark' if dark else 'light',has_touch=True,is_mobile=True);q=c.new_page();q.er=[];q.on('pageerror',lambda e:q.er.append(str(e)));q.route('**/*',lambda r:r.fulfill(content_type='text/css',body=CSS) if 'fonts.googleapis' in r.request.url else r.continue_() if r.request.url[:4] in('file','data') else r.abort());c.new_cdp_session(q).send('Emulation.setSafeAreaInsetsOverride',{'insets':dict(top=ins[0],bottom=ins[1])});q.goto('file:///home/claude/out/pp2/index.html');q.wait_for_selector('#sp button');q.evaluate('document.fonts.ready.then(()=>1)');q.wait_for_timeout(300);return q
  def go(q,sp,v,pg='slip',all=0,ou='b'):
    q.evaluate(f"Object.assign(__S,{{sp:'{sp}',v:'{v}',pg:'{pg}',all:{all},ou:'{ou}'}});__draw(1)");q.wait_for_timeout(150);f='/tmp/navmock/_.png';q.screenshot(path=f);return Image.open(f).copy()
  d=opn();l=opn(dark=0);O='/home/claude/out/'
  sheet([go(d,'nfl','picks'),go(d,'nba','picks',ou='o'),go(l,'nfl','picks'),go(d,'nfl','picks','pd')],O+'PP2_Picks.png',4)
  sheet([go(d,'nfl',v) for v in('injuries','trends','lines','early','record')]+[go(d,'nba','live',all=1)],O+'PP2_Pages_dark.png',3)
  sheet([go(l,'nba',v) for v in('injuries','trends','lines','early','record')]+[go(l,'nfl','live',all=1)],O+'PP2_Pages_light.png',3)
  for w in(320,360,375,390,430,440,852):
    for dk in(0,1):
      q=opn(w,700,dk)
      for sp in('nfl','nba'):
        for v in('picks','injuries','trends','lines','early','record','live'):
          for pg in(('pd','slip','gs') if v=='picks' else('slip',)):
            go(q,sp,v,pg);x=q.evaluate("[document.documentElement.scrollWidth-innerWidth,[...document.querySelectorAll('button,input')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.height<43.5||r.width<43.5)}).length,[...document.querySelectorAll('main *,header .w *')].filter(e=>e.children.length==0&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!='inline'&&e.clientWidth&&!e.closest('.chips,svg')).map(e=>e.textContent.slice(0,30)).slice(0,3),document.querySelector('header h1').getBoundingClientRect().right<=document.querySelector('.hd div+div').getBoundingClientRect().left]")
            if x[0]>0 or x[1] or x[2] or not x[3] or q.er:print('LOOK',w,dk,sp,v,pg,x,q.er[:1])
  print('checked',d.er,l.er,d.evaluate("document.querySelector('header').getBoundingClientRect().height"))
