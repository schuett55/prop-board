"""Walks the page that is up like a person: both apps, both sports, All, light and dark, three phone sizes, every tab, bubble, size, switch, box and card. Reads only. Counts and control names only, never picks or names.
python dev/livecheck_walk.py [INDEX BOARD]"""
import os,sys,json,re,time,shutil,subprocess,collections,urllib.request
from playwright.sync_api import sync_playwright
d='/tmp/walksite';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);U='https://schuett55.github.io/prop-board/'
HERE=sys.argv[1:]==['here']  # this branch's page on today's board
if HERE:
  shutil.copy('index.html',d);shutil.copytree('cast',d+'/cast');open(d+'/board.json','wb').write(urllib.request.urlopen(U+f'board.json?{time.time():.0f}').read())
elif len(sys.argv)>2:shutil.copy(sys.argv[1],d+'/index.html');shutil.copy(sys.argv[2],d+'/board.json')
else:
  for f in('index.html','board.json'):open(f'{d}/{f}','wb').write(urllib.request.urlopen(U+f+f'?{time.time():.0f}').read())
t=open(d+'/index.html').read();H='function start(BOARD){\n';assert t.count(H)==1;open(d+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'));at=json.load(open(d+'/board.json')).get('at')
srv=subprocess.Popen([sys.executable,'-m','http.server','8975','--bind','127.0.0.1','-d',d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
F=collections.Counter();N=collections.Counter();ORD=[]
def bad(k,w):
  if (k,w) not in F:ORD.append((k,w))
  F[k,w]+=1
LOOK="""()=>{const o={wide:0,small:[],cut:[],dim:[],un:[],old:[]},vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return e.offsetParent&&r.width>1&&r.height>1&&s.visibility!='hidden'&&+s.opacity>.05&&!e.closest('details:not([open])>:not(summary)')&&!e.closest('canvas')},nm=e=>{let x=e;const p=[];while(x&&x!=document.body&&p.length<3){p.unshift(x.tagName.toLowerCase()+(x.id?'#'+x.id:x.classList.length?'.'+x.classList[0]:''));if(x.id)break;x=x.parentElement}return p.join(' ')};
const dlg=document.querySelector('dialog[open]'),R=dlg||document;o.wide=Math.max(0,document.documentElement.scrollWidth-innerWidth);
const cv=document.createElement('canvas').getContext('2d',{willReadFrequently:true});cv.canvas.width=cv.canvas.height=1;const px=c=>{cv.clearRect(0,0,1,1);cv.fillStyle=c;cv.fillRect(0,0,1,1);const a=cv.getImageData(0,0,1,1).data;return [a[0],a[1],a[2],a[3]/255]},lum=c=>{const f=c.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]};
for(const e of R.querySelectorAll('button,a[href],select,summary,input')){if(!vis(e)||e.disabled)continue;const t=(e.innerText||e.getAttribute('aria-label')||e.getAttribute('title')||(e.labels&&e.labels[0]&&e.labels[0].innerText)||'').trim();if(!t&&!e.getAttribute('aria-labelledby'))o.un.push(nm(e));
 e.scrollIntoView({block:'center',inline:'nearest'});const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,hit=(a,b)=>{const h=document.elementFromPoint(a,b);return h&&(h==e||e.contains(h)||h.closest('label')&&h.closest('label').contains(e))};if(e.type!='range'&&e.type!='checkbox'&&r.height<43.5&&y>24&&y<innerHeight-24&&!(hit(x,y-21)&&hit(x,y+21)))o.small.push(nm(e)+' '+Math.round(r.height));if(!hit(x,y)&&x>0&&x<innerWidth)o.old.push(nm(e))}
for(const e of R.querySelectorAll('b,span,p,h1,h2,h3,button,summary,td,th,small,div,i,label')){if(!vis(e)||![...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim().length>1))continue;const s=getComputedStyle(e);
 if(e.scrollWidth>e.clientWidth+3&&e.clientWidth>0&&s.display!='inline'&&!['auto','scroll'].includes(s.overflowX)&&s.overflowX!='visible')o.cut.push(nm(e));
 let b=null,x=e,img=0;while(x){const q=getComputedStyle(x);if(q.backgroundImage!='none'||x.querySelector&&x!=e&&x.querySelector(':scope>canvas,:scope>.im')){img=1;break}const c=px(q.backgroundColor);if(c[3]>.95){b=c;break}if(c[3]>.05){img=1;break}x=x.parentElement}
 if(b&&!img){const f=px(s.color),a=lum(f)+.05,z=lum(b)+.05,k=Math.max(a,z)/Math.min(a,z),L=parseFloat(s.fontSize)>=18.66&&+s.fontWeight>=700||parseFloat(s.fontSize)>=24;if(f[3]>.9&&!e.closest(':disabled,[aria-disabled=true]')&&k<(L?3:4.5))o.dim.push(nm(e)+' '+k.toFixed(1))}}
const T=(dlg||document.body).innerText;o.words=['Invalid Date','undefined','NaN','[object','null','Infinity'].filter(w=>new RegExp('(^|[^a-z])'+w.replace('[','\\\\[')+'([^a-z]|$)').test(T));return o}"""
# words on top of other words, or cut off at an edge (Jan 1, 2027)
OVER=r"""()=>{const out=[],R=document.querySelector('dialog[open]')||document.body,vis=e=>{const s=getComputedStyle(e);return e.offsetParent!==null&&s.visibility!='hidden'&&+s.opacity>.05&&!e.closest('details:not([open])>:not(summary)')&&!e.closest('[aria-hidden=true]')&&s.clipPath=='none'};
const T=[];for(const e of R.querySelectorAll('b,span,small,p,h1,h2,h3,button,summary,td,th,div,i,em,label,strong,caption')){if(!vis(e)||e.closest('.bars'))continue;const own=[...e.childNodes].filter(n=>n.nodeType==3&&n.textContent.trim().length);if(!own.length)continue;for(const n of own){const q=document.createRange();q.selectNodeContents(n);for(const r of q.getClientRects())if(r.width>1)T.push({e,n,x:r.left,r:r.right,y:r.top,b:r.bottom,t:n.textContent.trim().slice(0,28)})}}
const nm=e=>{const p=[];while(e&&e!=document.body&&p.length<3){p.unshift(e.tagName.toLowerCase()+(e.id?'#'+e.id:e.classList.length?'.'+e.classList[0]:''));if(e.id)break;e=e.parentElement}return p.join(' ')};
const clip=e=>{for(let p=e.parentElement;p&&p!=document.body;p=p.parentElement){const s=getComputedStyle(p);if(/(auto|scroll)/.test(s.overflowX)&&p.scrollWidth>p.clientWidth+1)return null;if(s.position=='fixed')break;if(/hidden|clip/.test(s.overflowX))return p.getBoundingClientRect()}return{left:0,right:innerWidth}};
for(const a of T){const c=clip(a.e);if(c&&(a.r>c.right+1||a.x<c.left-1)&&getComputedStyle(a.e).textOverflow!='ellipsis')out.push('CUT '+nm(a.e)+' | '+a.t)}
T.sort((a,b)=>a.y-b.y);for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length&&T[j].y<T[i].b-3;j++){const a=T[i],b=T[j];if(a.n==b.n)continue;const w=Math.min(a.r,b.r)-Math.max(a.x,b.x),h=Math.min(a.b,b.b)-Math.max(a.y,b.y);if(w>1.5&&h>5){const fx=e=>{for(;e&&e!=document.body;e=e.parentElement)if(/fixed|sticky/.test(getComputedStyle(e).position))return e;return null};if(fx(a.e)!=fx(b.e))continue;out.push('OVER '+nm(a.e)+' x '+nm(b.e)+' | '+a.t+' / '+b.t)}}
if(document.documentElement.scrollWidth>innerWidth+1)out.push('WIDE page '+document.documentElement.scrollWidth);return out}"""
NOPR="""()=>{const r=document.querySelector('dialog[open]')||document.querySelector('main');let n=0,b=0;for(const e of r.querySelectorAll('details,.leg,#pcd')){if(!/chance unavailable/i.test(e.textContent)||!e.offsetParent)continue;n++;if(/\\b50%/.test(e.textContent)||e.querySelector('.cb'))b++}return [n,b]}"""
try:
  with sync_playwright() as p:
    eng=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if eng=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None);print('WALK engine',eng,b.version,'| board from',at)
    for nm,(w,h),dark in(('390 light',(390,844),0),('390 dark',(390,844),1),('320 light',(320,568),0),('360 dark',(360,780),1),('440 dark',(440,956),1)):
      o=dict(p.devices['iPhone 15']);o.pop('default_browser_type',None);o.update(viewport=dict(width=w,height=h),color_scheme='dark' if dark else 'light',timezone_id='America/Chicago');c=b.new_context(**o);g=c.new_page();er=[]
      g.on('pageerror',lambda e:er.append(re.sub(r'https?://\S+','',str(e))[:140]));g.route('**/*',lambda r:r.continue_() if 'localhost:8975' in r.request.url or 'fonts.g' in r.request.url else r.abort());g.add_init_script(f"localStorage.setItem('propboard-pass',{json.dumps(os.environ['BOARD_PASS'])})");g.clock.install(time=at) if at else 0
      g.goto('http://localhost:8975/');g.wait_for_selector('#nav button',timeout=60000);g.clock.run_for(1500);E=lambda q:g.evaluate('c=>window.__ev(c)',q)
      def look(where,quick=0):
        N['screens']+=1;v=g.evaluate(LOOK);m='dark' if dark else 'light'
        if v['wide']>1:bad('page wider than the phone',f'{where} {nm}')
        for k,z in(('small','tap area under 44'),('cut','words cut off'),('dim',f'hard to read, {m}'),('un','button with no name'),('old','button covered by something')):
          for x in set(v[k]):bad(z,x if k!='old' else x+' @'+where)
        for x in set(g.evaluate(OVER)):bad('words on words or cut',re.sub(r'\|.*','',x))
        q=g.evaluate(NOPR);N['no-price rows seen']+=q[0]
        if q[1]:bad('stand-in chance shown',where)
        for x in v['words']:bad('bad word on screen: '+x,where)
        while er:bad('page error: '+er.pop(0),where)
      def tap(l,where):
        N['taps']+=1
        try:l.scroll_into_view_if_needed(timeout=2500);l.tap(timeout=2500);g.clock.run_for(400);return True
        except Exception as e:bad('tap did not work',where);return False
      def shut():
        for _ in range(4):
          if not g.locator('dialog[open]').count():return
          g.keyboard.press('Escape');g.clock.run_for(300)
          if g.locator('dialog[open]').count():g.evaluate("()=>{const d=document.querySelector('dialog[open]'),b=d.querySelector('.x,[data-close],[aria-label^=Close]');b?b.click():d.close()}");g.clock.run_for(300)
      has=E('!!B0.pp');N['PrizePicks board']+=has
      if g.locator('#pp-settings:visible').count():
        tap(g.locator('#pp-settings'),'Settings');look('Settings')
        for z in('dark','light','system'):tap(g.locator(f'[data-pp-theme={z}]'),'appearance '+z);look('Settings '+z)
        tap(g.locator('#pp-close'),'close Settings')
      for ap in(['ud','pp'] if has else ['ud']):
        for sp in('nba','nfl','both'):
          if sp=='both' and not g.locator('#sp [data-sp=both]').count():continue
          E("S.v='picks';draw(1)")
          if ap!=E('AP'):g.select_option('#ap',ap);g.clock.run_for(300)
          if E('AP')!=ap:bad('app switch',ap)
          tap(g.locator(f'#sp [data-sp={sp}]').first,'sport row '+sp)
          for v in E("[...$('nav').querySelectorAll('button')].map(b=>b.dataset.t||b.dataset.v||b.dataset.nav||b.innerText)") if False else range(g.locator('#nav button').count()):
            n=g.locator('#nav button').nth(v);tab=n.inner_text().strip().split('\n')[-1][:12];
            if not tap(n,'tab '+tab):continue
            g.clock.run_for(200);look(f'{ap} {sp} {tab}')
            if tab=='Picks':
              for j in range(g.locator('#jp button').count()):
                q=g.locator('#jp button').nth(j);bn=re.sub(r'[^A-Za-z +]','',q.inner_text()).strip()[:18]
                if not tap(q,'bubble '+bn):continue
                look(f'{ap} {sp} {bn}')
                for z in range(g.locator('#pd:visible [data-pds] b[role=button]').count()):
                  if tap(g.locator('#pd [data-pds] b[role=button]').nth(z),'Prop of the day name'):
                    if g.locator('dialog#pcd[open]').count():N['prop of the day cards']+=1;look('prop of the day card')
                    else:bad('prop of the day card did not open',f'{ap} {sp}')
                  shut()
                for s in g.locator('[data-v=picks]>section:not(.off) .seg button:visible').all()[:14]:
                  if s.is_visible() and s.is_enabled():tap(s,f'{ap} {sp} {bn} switch');
                look(f'{ap} {sp} {bn} after switches')
                sh=g.locator('#shf:visible')
                if sh.count() and sh.is_enabled():tap(sh,'Shuffle');look('after Shuffle')
                rv=g.locator('#rv:visible')
                if rv.count():tap(rv,'Review slip');look('Review slip')
                lg=g.locator('[data-v=picks]>section:not(.off) .leg:visible')
                if lg.count():
                  tap(lg.first.locator('[data-p],[data-card],b,button').first,f'{ap} {sp} {bn} leg');
                  if g.locator('dialog[open]').count():N['cards']+=1;look('player card')
                shut()
            else:
              for s in g.locator('main .seg button:visible, main select:visible').all()[:10]:
                try:
                  if s.evaluate("e=>e.tagName")=='SELECT':
                    k=s.evaluate("e=>e.options.length");N['menus']+=1
                    if k>1:s.select_option(index=k-1);g.clock.run_for(200)
                  elif s.is_visible():tap(s,f'{tab} switch')
                except Exception:pass
              dt=g.locator('main details:visible>summary').all()[:5]
              for s in dt:
                if s.is_visible():tap(s,f'{ap} {sp} {tab} box')
              look(f'{ap} {sp} {tab} opened');shut()
          g.locator('#nav button').first.tap()
      if g.locator('#lvb:visible').count():tap(g.locator('#lvb'),'Live now');look('Live now');g.locator('#nav button').first.tap()
      g.emulate_media(reduced_motion='reduce');E("draw(1)");look('reduced motion');g.evaluate("()=>{document.documentElement.style.fontSize='125%'}");look('larger text')
      # closing and opening again keeps the app on Underdog and the tab working
      g.goto('http://localhost:8975/');g.wait_for_selector('#nav button',timeout=60000);g.clock.run_for(800)
      if E('AP')!='ud':bad('does not open on Underdog','reopen')
      look('opened again');c.close()
finally:srv.kill()
print('WALK',dict(N));
for k,w in sorted(ORD):print('WALK FOUND',F[k,w],'x',k,'|',w)
print('WALK kinds',dict(collections.Counter(k for k,_ in ORD)))
