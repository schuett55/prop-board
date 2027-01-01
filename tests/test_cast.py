"""The characters on the Prop of the day card (Jan 1, 2027): who shows, which act, real art or the old drawing, still when the phone asks for less motion. Made-up boards. Needs the internet once for the art. python tests/test_cast.py [index.html]. ENGINE=webkit or chromium, EXE=path, SHOTS=folder."""
import os,sys,json,time,subprocess,tempfile,re,urllib.request
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PASS='made-up-board-only';os.environ.update(PROPLINE_KEY='none',BOARD_PASS=PASS);sys.path.insert(0,HERE)
import common;from playwright.sync_api import sync_playwright
IDX=sys.argv[1] if len(sys.argv)>1 else HERE+'/index.html';bad=n=0;SHOTS=os.environ.get('SHOTS')
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else str(x)[:500],flush=True)
# the page
gm=lambda k,t:dict(k=k,n=k.replace('@',' at '),t=t,x='',w=0,wx=[],inj=[],sc=None)
def row(p,g,t,team=False,m='Points'):a=g.split('@');return dict(g=g,p=p,t=a[0],o=a[1],pos='G',m='Moneyline' if team else m,l=5.5,f=.55,n=6,om=1.,um=1.,lg=[4,7,8,3,9,6,2,7,8,5],sn=[30,31,32],rk=15,av=6,se=[5,10],ha=[2,5],vs=[],hm=0,d=t[:10],v=[4,7,8,3,9,6,2,7,8,5],gi=0,gp=[0,0,'12/27',10,0],vh=[],**(dict(tm=1,say=dict(o='To win',u='')) if team else {}))
star=lambda d,cur=None,last=None,on=False:dict(d=d,on=on,lk=d+'T20:00:00Z',cur=cur,last=last,w=1,k=1,said=60,need=57,back=1.0,past=[])
pick=lambda t0,date,res='':dict(date=date,g='AA@BB',t='AA',o='BB',hm=0,p='Some Man',num='7',m='Points',l=5.5,s='o',x=.9,f=.62,n=6,lg=[7,8,9,6,7],t0=t0,lock=1,was='',res=res)
def sport(G=(),R=(),s=None):return dict(rows=list(R),games=list(G),gl=[[['12/%d'%(10+i),'XX',1] for i in range(10)]],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None,star=s)
def board(at,nfl,nba,sch=None):return dict(lv=dict(nfl={},nba={}),lg=dict(nfl={},nba={}),asof=at,sports=dict(nfl=nfl,nba=nba),**({'sch':sch} if sch is not None else {})),at
ep=lambda s:__import__('calendar').timegm(time.strptime(s,'%Y-%m-%dT%H:%M:%SZ'))
NM={'2027-01-01T01:15:00Z':'BAL at CIN','2026-12-31T18:00:00Z':'CC at DD','2027-01-01T02:00:00Z':'EE at FF','2027-01-01T01:00:00Z':'AA at BB','2027-01-02T21:30:00Z':'AA at BB','2027-01-02T01:00:00Z':'AA at BB'}  # a game: its time, or (time, name)
sc_=lambda at,V:dict(at=ep(at),ok=True,g=[[str(i),*(v if isinstance(v,tuple) else (v,NM[v]))] for i,v in enumerate(V)])
S=lambda at,nfl=(),nba=():dict(nfl=sc_(at,nfl),nba=sc_(at,nba))
root=tempfile.mkdtemp();H='function start(BOARD){\n';t=open(IDX).read();assert H in t;open(root+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'));srv=subprocess.Popen([sys.executable,'-m','http.server','8983','-d',root],stderr=-3,stdout=-3);time.sleep(1)
ART={};AT=re.search(r"CASTAT='([^']+)'",open(IDX).read()).group(1)
for c in('uncle','deb','gene','dale','randy','shared'):ART[c]=urllib.request.urlopen(AT+c+'.json',timeout=60).read()
ck('each character is under 150 KB',all(len(ART[c])<150*1024 for c in ART),{c:len(v)//1024 for c,v in ART.items()})
def fonts(r,u):
  D=os.environ['FONTS']+'/node_modules/@fontsource/'
  if 'fonts.googleapis' in u:
    F=[('Barlow','barlow',w,'normal') for w in(400,500,600,700,800)]+[('Barlow Condensed','barlow-condensed',w,st) for w in(600,700,800) for st in('normal','italic')]
    return r.fulfill(status=200,content_type='text/css',headers={'access-control-allow-origin':'*'},body=''.join(f"@font-face{{font-family:'{n}';font-weight:{w};font-style:{st};src:url(https://fonts.gstatic.com/{d}/files/{d}-latin-{w}-{st}.woff2) format('woff2')}}" for n,d,w,st in F if os.path.exists(f'{D}{d}/files/{d}-latin-{w}-{st}.woff2')))
  return r.fulfill(status=200,path=D+u.split('.com/')[1],headers={'access-control-allow-origin':'*','content-type':'font/woff2'})
try:
 with sync_playwright() as p:
  E_=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if E_=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None,args=['--no-sandbox']);print('browser',E_,b.version)
  def see(d,res='',sp='nba',both=False,art='ok',calm=False,dark=False,w=390,shot=None,side='o',none=False,m='Points',wait=900):
    t0=d+'T23:30:00Z';pk=dict(pick(t0,d,res),m=m,s=side);R=[dict(row('Some Man','AA@BB',t0),m=m)];B,at=board(d+'T17:00:00Z',sport([gm('AA@BB',t0)],R,star(d,None if none else pk)) if sp=='nfl' or both else sport(),sport([gm('AA@BB',t0)],R,star(d,None if none else pk)) if sp=='nba' or both else sport())
    json.dump(dict(common.lock(json.dumps(B).encode()),ver='x',at=at),open(root+'/board.json','w'));c=b.new_context(viewport=dict(width=w,height=844),timezone_id='America/Chicago',device_scale_factor=2,color_scheme='dark' if dark else 'light',reduced_motion='reduce' if calm else 'no-preference');q=c.new_page();q.er=[];q.rq=[];q.on('pageerror',lambda e:q.er.append(str(e)[:200]))
    def rt(r):
      u=r.request.url
      if 'localhost' in u:return r.continue_()
      q.rq.append(u)
      if u.startswith(AT) and art=='ok':return r.fulfill(status=200,body=ART[u[len(AT):-5]],headers={'access-control-allow-origin':'*','content-type':'text/plain'})
      if u.startswith(AT) and art=='bad':return r.fulfill(status=200,body='{"torso_shirt":{"u":"data:image/webp;base64,AAAA","w":1,"h":1}}',headers={'access-control-allow-origin':'*'})
      if os.environ.get('FONTS') and ('fonts.g' in u):return fonts(r,u)
      r.abort()
    q.route('**/*',rt);q.clock.install(time=d+'T18:00:00Z')
    q.add_init_script(f"localStorage.setItem('propboard-pass','{PASS}');localStorage.setItem('propboard3',{json.dumps(json.dumps(dict(sp=sp,v='picks',sz=3,g={},both=both,side=dict(nfl='b',nba='o'))))});sessionStorage.setItem('pbpg','pd')");q.goto('http://localhost:8983/');[q.wait_for_timeout(50) or q.clock.run_for(50) for _ in range(300) if not q.evaluate('!!window.__ev')];E=lambda x:q.evaluate('c=>window.__ev(c)',x);E("S.pg='pd';draw(1)")
    for _ in range(40):
      q.clock.run_for(100);q.wait_for_timeout(25)
      if E('DRW.length&&DRW.every(d=>d[2])'):break
    q.clock.run_for(wait);q.wait_for_timeout(120)
    if shot and SHOTS:q.screenshot(path=f'{SHOTS}/{shot}.png')
    o=dict(new=E('DRW.map(d=>!!d[2])'),cv=E('CV.map(o=>[o.ch,castact(o,0),castact(o,1)])'),t=' '.join(q.inner_text('#pd').split()),er=q.er,rq=q.rq,wd=E('document.documentElement.scrollWidth'),ink=q.evaluate("()=>[...document.querySelectorAll('#pd canvas')].map(c=>{const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let k=0;for(let i=3;i<d.length;i+=400)k+=d[i]>200;return k})"))
    if art=='ok':
      a=q.evaluate("()=>document.querySelector('#pd canvas').toDataURL().length+document.querySelector('#pd canvas').toDataURL().slice(5000,9000)");q.clock.run_for(700);q.wait_for_timeout(120);o['moves']=a!=q.evaluate("()=>document.querySelector('#pd canvas').toDataURL().length+document.querySelector('#pd canvas').toDataURL().slice(5000,9000)")
    c.close();return o
  # a day for each of the five
  W={}
  for k in range(1,60):
    d=time.strftime('%Y-%m-%d',time.gmtime(1798761600+k*86400));n_=(1798761600+k*86400)//86400+1;n7=n_%7;ch=(['deb','gene','dale','randy'][(n_//7*2+(n7==5))%4] if n7 in(2,5) else 'uncle');W.setdefault(ch,d)
  ck('all five get a day',len(W)==5,W);WIN={'rain','dance'};LOSE={'dead','palm'}
  for ch,d in W.items():
    for res in('','won','lost','push','void'):
      o=see(d,res,shot=f'{ch}_{res or "before"}');A=set(o['cv'][0][1:]);ck(f"{ch}, {res or 'not graded'}: right person, right act, real art, no errors",o['cv'][0][0]==ch and o['new']==[True] and not o['er'] and o['ink'][0]>40 and (A<=WIN if res=='won' else A<=LOSE if res=='lost' else not A&(WIN|LOSE)),o)
      if res in('','won','lost'):ck(f"{ch}, {res or 'not graded'}: it moves",o['moves'],o['cv'])
      ck(f'{ch}: asks for art only, nothing else new',all(u.startswith(AT) or 'fonts' in u or '/live/' in u or 'ref=live' in u for u in o['rq']),o['rq'])
  d=W['gene']
  o=see(d,art='off',wait=2600);ck('no art: the old drawing steps in, no errors',o['new']==[False] and o['ink'][0]>40 and not o['er'],o)
  o=see(d,art='bad',wait=2600);ck('broken art: the old drawing steps in, no errors',o['new']==[False] and o['ink'][0]>40 and not o['er'],o)
  o=see(W['deb'],calm=True);ck('less motion: a still picture',o['new']==[True] and not o['moves'] and o['ink'][0]>40 and not o['er'],o)
  o=see(W['dale'],none=True);ck('no pick today: their own act, never a win or a loss',o['cv'][0][1]=='wait' and not o['er'],o)
  o=see(W['randy'],side='u');ck('an under: the lawn chair',o['cv'][0][1]=='chair',o)
  for m,a in(('Assists','pass'),('Rebounds','catch'),('Points','shoot')):o=see(W['deb'],m=m);ck(f'{m}: {a}',o['cv'][0][1]==a,o)
  for m,a in(('Pass yards','throw'),('Rush yards','run'),('Receiving yards','catch'),('Kicking points','kick'),('Tackles','tackle')):o=see(W['uncle'],sp='nfl',m=m,shot='nfl_'+a);ck(f'{m}: {a}',o['cv'][0][1]==a and o['new']==[True] and not o['er'],o)
  # sayings: in character, never one of the last two, and a loss never says what a win says
  c=b.new_context();q=c.new_page();q.goto('http://localhost:8983/');q.wait_for_timeout(300)
  J=re.search(r"const SAY=(\{.*?\}),VO=",open(IDX).read(),re.S).group(1);SAY=json.loads(J);ck('five people, five moods, at least three lines each',len(SAY)==5 and all(set(v)==set('ouwln') and all(len(x)>=3 and len(set(x))==len(x) for x in v.values()) for v in SAY.values()))
  al=[x for v in SAY.values() for y in v.values() for x in y];ck('no line is used twice',len(al)==len(set(al)),len(al));c.close()
  c=b.new_context(viewport=dict(width=390,height=844));q=c.new_page();fn=re.search(r"const sayline=.*?return L\[i\]\};",open(IDX).read(),re.S).group(0);q.goto('http://localhost:8983/')
  R=q.evaluate("([J,f])=>{const SAY=JSON.parse(J);let SAID={};const g=eval('(function(SAY,getS){'+f.replaceAll('SAID[','getS()[')+';return sayline})')(SAY,()=>SAID);const O=[];for(const n in SAY)for(const v in SAY[n]){const L=[];for(let i=0;i<200;i++){SAID={};const a=g(n,v),b=g(n,v);if(a!=b)O.push('changed while open');L.push(a)}for(let i=2;i<200;i++)if(L[i]==L[i-1]||L[i]==L[i-2])O.push(n+v);if(new Set(L).size!=SAY[n][v].length)O.push('unused '+n+v)}return O}",[J,fn]);ck('5,000 openings: never a repeat within three, every line gets its turn, and it holds still while open',R==[],R[:5]);c.close()
  for w in(320,375,440):o=see(W['randy'],w=w,shot=f'w{w}');ck(f'{w} wide: nothing runs off the side',o['wd']<=w,o['wd'])
  for dk in(0,1):o=see(W['gene'],both=True,dark=dk,shot=f'both{dk}');ck(f"both sports, {'dark' if dk else 'light'}: two characters",len(o['new'])==2 and all(o['new']) and not o['er'],o)
  for ch in W:see(W[ch],dark=True,shot=f'{ch}_dark')
  b.close()
finally:srv.terminate()
print(f'CAST TESTS {n} failed {bad}');sys.exit(bad>0)
