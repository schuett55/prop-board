"""The words on a price agree with the numbers on the screen (Dec 30, 2026). Made-up players, no network. python tests/test_words.py [index.html] [folder for pictures]"""
import os,sys,json,time,random,itertools,subprocess,tempfile,math
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PASS='made-up-board-only';os.environ.update(PROPLINE_KEY='none',BOARD_PASS=PASS);sys.path.insert(0,HERE)
import common;from playwright.sync_api import sync_playwright
IDX=sys.argv[1] if len(sys.argv)>1 else HERE+'/index.html';bad=n=0
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else str(x)[:300],flush=True)
D1,D2='2026-12-29','2026-12-30';AT='2026-12-29T15:00:00Z';M=['Points','Rebounds','Assists','Threes made','Steals']
def row(p,g,m,f,om=1.0,l=5.5,side=0,d=D1,um=1.0):
  t=g.split('@');return dict(g=g,p=p,t=t[side],o=t[1-side],pos='G',m=m,l=l,f=f,n=6,om=om,um=um,lg=[4,7,8,3,9,6,2,7,8,5],sn=[30,31,32],rk=15,av=6,se=[5,10],ha=[2,5],vs=[],hm=side,d=d,v=[4,7,8,3,9,6,2,7,8,5],gi=0,gp=[0,0,'12/27',10,0],vh=[])
def board(R,G):
  sp=lambda r,g:dict(rows=r,games=g,gl=[[]],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None)
  gl=[[['12/%d'%(10+i),'XX',1] for i in range(10)]];a=sp(R,G);a['gl']=gl;return dict(lv=dict(nfl={},nba={}),lg=dict(nfl={},nba={}),asof=AT,sports=dict(nfl=sp([],[]),nba=a))
gm=lambda k,d=D1,h='23:30':dict(k=k,n=k.replace('@',' at '),t=f'{d}T{h}:00Z',x='',w=0,wx=[],inj=[],sc=None)
root=tempfile.mkdtemp();H='function start(BOARD){\n';t=open(IDX).read();assert H in t;open(root+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'));srv=subprocess.Popen([sys.executable,'-m','http.server','8973','-d',root],stderr=-3,stdout=-3);time.sleep(1)
def put(B):json.dump(dict(common.lock(json.dumps(B).encode()),ver='x',at=AT),open(root+'/board.json','w'))
try:
 with sync_playwright() as p:
  E_=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if E_=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None,args=['--no-sandbox']);print('browser',E_,b.version)
  def opn(g=None,S=None):
    c=b.new_context(viewport=dict(width=390,height=760),timezone_id='America/Chicago');q=c.new_page();q.er=[];q.on('pageerror',lambda e:q.er.append(str(e)[:200]));q.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());q.clock.install(time=AT);q.add_init_script(f"localStorage.setItem('propboard-pass','{PASS}');localStorage.setItem('propboard3',{json.dumps(json.dumps(dict(sp='nba',v='picks',sz=3,g=dict(nba=g or []),side=dict(nfl='b',nba='o'),**(S or {}))))})");q.goto('http://localhost:8973/');q.wait_for_selector('#nav button',timeout=120000);q.clock.run_for(1500);q.clock.set_fixed_time(AT);return q,(lambda x:q.evaluate('c=>window.__ev(c)',x))
  G=[gm('AA@BB'),gm('CC@DD'),gm('EE@FF'),gm('GG@HH'),gm('II@JJ')];SHOT=sys.argv[2] if len(sys.argv)>2 else '';NEW='function pj(' in t
  R=[dict(row('Gary Goodman','AA@BB','Points',.571,l=21.5),n=8,mb=2),dict(row('Terry Tiedup','CC@DD','Points',.539,l=17.5),n=7),dict(row('Ned Nearly','EE@FF','Rebounds',.529,l=8.5),n=5,mb=3),dict(row('Larry Lowe','GG@HH','Assists',.470,l=6.5),n=6),dict(row('Moe Moved','II@JJ','Points',.532,l=24.5),n=3,mb=3),dict(row('Fay Few','AA@BB','Threes made',.560,l=2.5,side=1),n=2),dict(row('Rob Round','CC@DD','Steals',.5374,l=1.5,side=1),n=6)]
  put(board(R,G));q,E=opn()
  def pic(n,sel=None):
    if SHOT:q.wait_for_timeout(150);(q.locator(sel) if sel else q).screenshot(path=f'{SHOT}/{n}.png')
  box=lambda i,s='o':E(f"(()=>{{const d=DATA.nba.rows[{i}],b=goodbad(d,'{s}');return [b.A.join(' '),b.B.join(' '),pc(fs(d,'{s}')),pc(nedd(d,'{s}'))]}})()")
  def show(i,n):
    E(f"card(DATA.nba.rows[{i}],'o')")
    if SHOT:q.wait_for_timeout(250);q.screenshot(path=f'{SHOT}/{n}.png')
    x=E("$('pcd').innerText");E("$('pcd').querySelector('[data-x]').click()");return x
  if NEW:
    g=box(0);ck('57% against 54%: Good price, and it says 4 pick',g[0].startswith('Good price. In a 4 pick it needs 54% and the books say 57%.'),g)
    for i,w in((1,'54% against 54%, a hair above'),(6,'a hundredth above')):g=box(i);ck(w+': not called good, because the numbers look the same','ood price.' not in g[0] and 'Close to a fair price, but not a good one' in g[1],g)
    g=box(2);ck('53% against 54%: close to fair, not good','Good price' not in g[0] and 'In a 4 pick it needs 54% and the books say 53%.' in g[1],g);ck('5 books, 3 adjusted: warned','Only 2 sportsbooks have this exact number. The other 3 are adjusted from a nearby one, so the chance is less sure.' in g[1],g)
    g=box(3);ck('47%: low','low. In a 4 pick it needs 54% and the books say 47%.' in g[1],g)
    g=box(4);ck('every book adjusted: said, and not put in the books\' mouth','No sportsbook has this exact number. The other 3 are adjusted' in g[1] and 'our estimate is 53%' in g[1] and 'books say' not in g[1],g)
    g=box(5);ck('only 2 books: warned','Only 2 sportsbooks have this exact number. So the chance is less sure.' in g[1],g);ck('8 books, 2 adjusted: no warning, 6 are exact','exact' not in ' '.join(box(0)),box(0))
    ck('for every chance from 30 to 80% and x from .5 to 2: Good price only when the chance is above what it needs AND shows higher',E("(()=>{let bad=0,n=0;for(let c=300;c<=800;c++)for(let m=50;m<=200;m+=3){const nd=BASE[4]**-.25/(m/100),j=pj(c/1000,nd);n++;const g=c/1000>nd&&parseFloat(pc(c/1000))>parseFloat(pc(nd));if((j=='good')!=g)bad++}return n>20000&&!bad})()"))
    E("window.__o=DATA.nba.rows[0].om;DATA.nba.rows[0].om=.5");g=box(0);x=show(0,'card_over100');ck('pays so little it needs over 100%: the real number shows, no 99% cap','107%' in x and '99%' not in x and 'nothing hits more than 100%' in g[1] and 'ood price' not in g[0],(g,x));E("DATA.nba.rows[0].om=window.__o")
    E("window.__k=JSON.stringify(DATA.nba.rows[2]);Object.assign(DATA.nba.rows[2],{q:1,gp:[3,4,'12/20',10,0],nc:['Some Body'],wind:1,wx:'windy'})");g=box(2);B_=E("goodbad(DATA.nba.rows[2],'o').B");ck('a card with every other warning on it: the thin sportsbook warning is still there, and first','Only 2 sportsbooks have this exact number' in B_[0] and len(B_)>=4,B_);E("Object.assign(DATA.nba.rows[2],{q:0,gp:JSON.parse(window.__k).gp,nc:undefined,wind:0,wx:undefined})")
    E("DATA.nba.rows[2].om=0");ck('no Underdog price: the thin warning still shows','Only 2 sportsbooks' in box(2)[1],box(2));E("DATA.nba.rows[2].om=1")
    E("S.sz=5;draw(1)");L=E("$('legs').innerText");ck('on the slip: each thin leg says so, full ones do not',L.count('this exact number')==E("cur().filter(x=>fewx(x.d)).length")>0,L)
    x=E("(()=>{const o=DATA.nfl;S.both=true;draw(1);const t=$('bl').innerText;S.both=false;draw(1);return t})()");ck('NFL and NBA together: thin legs say so too','this exact number' in x,x)
    x=show(0,'card_good');ck('the card: needed in a 4 pick, about 1.87x, whose number it is','needed in a 4 pick' in x and 'about 1.87x' in x and 'The x is our estimate' in x,x)
    show(2,'card_near');show(4,'card_moved')
    ck('the chance on the card is the chance in the words, all sides',E("DATA.nba.rows.every(d=>['o','u'].every(s=>{const b=goodbad(d,s),t=b.A.concat(b.B).filter(x=>/4 pick/.test(x)).join(' ');return !t||t.includes(pc(nedd(d,s)))&&(t.includes(pc(fs(d,s)))||pc(nedd(d,s))==pc(fs(d,s)))}))"))
    E("COR.shown=1;DATA.nba.rows[0].fa=.523");g=box(0);ck('with a corrected chance on: the words follow the chance on the screen','Good price' not in g[0] and g[2]=='52%' and 'we say 52%' in g[1],g);E("COR.shown=0;delete DATA.nba.rows[0].fa")
    E("S.sz=3;draw(1)");v=E("$('vd').textContent");L=E("$('legs').innerText");W=E("worth(cur(),0,0).W");ck('the slip: good only above even, or it says best available is not a good price',('Good price by our estimate' in v)==(W>1),(v,W))
    E("S.sz=5;draw(1)");v=E("$('vd').textContent");W=E("worth(cur(),0,0).W");ck('a 5 pick under even: best available, not a good price, with what it would have to pay',W<1 and v.startswith('To break even at our estimated chance it has to pay') and ('best available right now, but it isn\'t a good price.' in v or 'paying low' in v),(v,W))
  else:show(0,'card_good');show(2,'card_near');show(4,'card_moved')
  for z in(3,5):E(f"S.sz={z};S.fx='';draw(1);scrollTo(0,0)");pic(f'slip_{z}','#slip')
  print('     slip words',[E(f"(()=>{{S.sz={z};draw(1);return $('vd').textContent}})()") for z in(3,4,5)])
  E("S.v='lines';draw(1);scrollTo(0,0)");pic('lines');ck('no page errors',not q.er,q.er)
finally:srv.kill()
print(f'WORDS {n-bad} of {n} passed');sys.exit(bad>0)
