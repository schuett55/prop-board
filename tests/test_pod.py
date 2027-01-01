"""The Prop of the day card: his player card opens before, during and after the game, never with another bet or a made-up number, and the character's words go with the scene. Made-up players, no network. python tests/test_pod.py"""
import os,sys,json,time,subprocess,tempfile,re
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PASS='made-up-board-only';os.environ.update(PROPLINE_KEY='none',BOARD_PASS=PASS);sys.path.insert(0,HERE)
import common;from playwright.sync_api import sync_playwright
bad=n=0
def ck(w,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',w,'' if ok else str(x)[:600],flush=True)
D='2026-12-31';T0='2027-01-01T01:00:00Z';ON='2026-12-31T20:00:00Z'
V=[2,21,19,8,24,18,22,17,25,20,12,23]
def row(l=17.5,p='Some Man',m='Points',om=.9,**z):return dict(dict(g='AA@BB',p=p,t='AA',o='BB',pos='G',m=m,l=l,f=.62,n=6,om=om,um=1.0,lg=V[-10:],sn=[30,31,32],rk=15,av=17.6,se=[9,12],ha=[2,5],vs=[],hm=0,d=D,v=V,gi=0,gp=[0,0,'12/29',10,0],vh=[['1/5',25,'',19]]),**z)
def pick(**z):return dict(dict(date=D,g='AA@BB',t='AA',o='BB',hm=0,p='Some Man',num='7',m='Points',l=17.5,s='o',x=.9,f=.62,n=6,lg=V[-10:],t0=T0,lock=1,was='',res=''),**z)
G=[dict(k='AA@BB',n='AA at BB',t=T0,x='',w=0,wx=[],inj=[],sc=None)]
def board(R,cur=None,last=None,G=G):
  sp=lambda r,g,s:dict(rows=r,games=g,gl=[[['12/%d'%(10+i),'X%d'%i,i%2] for i in range(12)]],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None,star=s);st=lambda c,l:dict(d=D,on=True,lk=ON,cur=c,last=l,w=1,k=1,said=60,need=57,back=1.0,past=[])
  return dict(lv=dict(nfl={},nba={}),lg=dict(nfl={},nba={}),asof=ON,sports=dict(nfl=sp([],[],st(None,None)),nba=sp(R,G,st(cur,last))))
root=tempfile.mkdtemp();H='function start(BOARD){\n';t=open(HERE+'/index.html').read();open(root+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'));os.symlink(HERE+'/cast',root+'/cast');srv=subprocess.Popen([sys.executable,'-m','http.server','8983','-d',root],stderr=-3,stdout=-3);time.sleep(1)
try:
 with sync_playwright() as p:
  E_=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if E_=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None,args=['--no-sandbox']);print('browser',E_,b.version)
  def opn(B,now=ON,both=False,w=390):
    json.dump(dict(common.lock(json.dumps(B).encode()),ver='x',at=ON),open(root+'/board.json','w'));c=b.new_context(viewport=dict(width=w,height=844),timezone_id='America/Chicago',has_touch=True,is_mobile=E_!='webkit' or True);q=c.new_page();q.er=[];q.on('pageerror',lambda e:q.er.append(str(e)[:200]));q.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());q.clock.install(time=now)
    q.add_init_script(f"localStorage.setItem('propboard-pass','{PASS}');localStorage.setItem('propboard3',JSON.stringify({{sp:'nba',v:'picks',sz:3,g:{{}},both:{str(both).lower()}}}))");q.goto('http://localhost:8983/');q.wait_for_selector('#nav button');E=lambda s:q.evaluate('c=>window.__ev(c)',s);E("S.pg='pd';draw(1)");q.clock.run_for(300);return q,E
  def text(q):return ' '.join(q.inner_text('#pcd').split())
  def shut(q):q.evaluate("()=>document.getElementById('pcd').close()")
  other=row(12.5,'Other Man','Rebounds')
  # every way in, in every state. want: words that must be there; no: words that must not
  for nm,B,now,w,want,no in(
    ('still on the board',board([row(),other],pick()),ON,'cur',['Over 17.5 points','62%','H2H','Season'],['Saved from our pick']),
    ('the line moved',board([row(18.5,f=.55,om=.95),other],pick()),ON,'cur',['Over 17.5 points','62%','Saved from our pick','18.5 now','Season'],['Over 18.5','55%']),
    ('the line is gone',board([other],pick()),ON,'cur',['Over 17.5 points','62%','Saved from our pick',"isn't on the board right now",'The 10 games in the graph',' of 10'],['Season','H2H','Other Man','this season','undefined','NaN']),
    ('same man, other bet only',board([row(4.5,m='Assists',f=.5)],pick()),ON,'cur',['Over 17.5 points','Saved from our pick'],['ssists','4.5']),
    ('his game is on',board([row(),other],pick()),'2027-01-01T02:00:00Z','cur',['Over 17.5 points','His game is on','from before it started','Season'],[]),
    ('his game is on and he is off the board',board([other],pick()),'2027-01-01T02:00:00Z','cur',['Over 17.5 points','His game is on'],['Season','undefined']),
    ('over, not graded',board([],pick()),'2027-01-01T05:00:00Z','cur',['His game is over and the result is not in yet'],['undefined']),
    ('last pick won',board([],None,pick(res='won',a=24.0)),ON,'last',['Over 17.5 points hit. He finished with 24','Saved from our pick'],['undefined','NaN']),
    ('last pick lost',board([],None,pick(res='lost',a=9.0)),ON,'last',['missed. He finished with 9'],['undefined']),
    ('last pick, did not play',board([],None,pick(res='void')),ON,'last',["didn't count, because he didn't play"],['He finished','undefined']),
    ('an under',board([],pick(s='u',f=.61)),ON,'cur',['Under 17.5 points','61%'],['39%','undefined'])):
    q,E=opn(B,now);tg='#pd [data-pds$="'+w+'"]';k=q.locator(tg+' b[role=button]');ck(nm+': his name is a button with the arrow',k.count()==1 and q.evaluate("s=>getComputedStyle(document.querySelector(s),'::after').borderRightWidth",tg+' b[role=button]')=='2px')
    for way,go in(('name',lambda:k.tap()),('picture',lambda:(q.locator('#pd .im .pb_[data-pds$="'+w+'"]').scroll_into_view_if_needed(),(lambda z:q.touchscreen.tap(z['x']+z['width']*.5,z['y']+z['height']*.7))(q.locator('#pd .im:has(.pb_[data-pds$="'+w+'"]) canvas').bounding_box()))),('keyboard',lambda:(k.focus(),q.keyboard.press('Enter')))):
      go();x=text(q) if E("$('pcd').open") else '';ck(f'{nm}, {way}: the right card',E("$('pcd').open") and all(z in x for z in want) and not any(z in x for z in no),([z for z in want if z not in x],[z for z in no if z in x],x));shut(q) if x else 0
    if w=='cur':
      q.locator('#pd .w_').first.tap();ck(nm+': the prop line opens it too',E("$('pcd').open"));shut(q);z=q.locator('#pd button',has_text='See his games');ck(nm+': See his games',z.count()==1);z.tap();ck(nm+': and it opens',E("$('pcd').open"))
      ck(nm+': the graph has his numbers',q.evaluate("()=>[...document.querySelectorAll('#pcd .bars i em')].map(x=>+x.textContent)")==V[-10:])
      for W in('5','10'):q.locator(f'#pcd [data-win="{W}"]').tap();ck(f'{nm}: last {W}',q.locator('#pcd .bars>i').count()==int(W))
      q.locator('#pcd [data-ln="1"]').tap();ck(nm+': the yellow line moves',q.inner_text('#pcd .yt')=='18.5');q.locator('#pcd [data-ln="0"]').tap()
      shut(q)
    ck(nm+': nothing added, no errors, nothing too wide',E('mine().length')==0 and not q.er and q.evaluate('()=>document.documentElement.scrollWidth<=innerWidth'),q.er);q.context.close()
  q,E=opn(board([row(),other]));ck('no pick: no name to tap, the picture opens nothing',q.locator('#pd [data-pds]').count()==0);q.locator('#pd canvas').first.tap();ck('no pick: no card',not E("$('pcd').open"));q.context.close()
  q,E=opn(board([row(),other],pick()),both=True);q.locator('#pd [data-pds] b[role=button]').first.tap();ck('NFL and NBA together: opens',E("$('pcd').open") and 'Over 17.5 points' in text(q) and not q.er,q.er);q.context.close()
  q,E=opn(board([other],pick()));q.locator('#pd [data-pds] b[role=button]').tap();shut(q);E("S.v='lines';draw(1)");ck('a saved card never becomes a line on the board',E("DATA.nba.rows.length")==1 and 'Some Man' not in q.inner_text('#li') and E("open_().length")==1);q.context.close()
  # words
  q,E=opn(board([row()],pick()));K=E("Object.fromEntries(Object.entries(QUIPS).map(([c,q])=>[c,Object.keys(q)]))");R=json.loads((lambda s:s[s.index('/*REG*/')+7:s.index('/*END*/')])(open(HERE+'/cast/cast.js').read()))
  need={k for k in R['uncle'] if k!='nba/catch'}|{'none','nopick'};ck('every person has words for every scene',all(set(v)==need for v in K.values()) and len(K)==5,{c:need^set(v) for c,v in K.items()})
  Q=E('QUIPS');L=[(c,k,x) for c,q_ in Q.items() for k,v in q_.items() for x in v];NM=dict(uncle='Uncle Rick',deb='Aunt Deb',gene='Grandpa Gene',dale='Cousin Dale',randy='Coach Randy');print('lines',len(L))
  ck('every line names its own person and nobody else',all(NM[c] in x and not any(z in x for d,z in NM.items() if d!=c) for c,k,x in L),[x for c,k,x in L if NM[c] not in x]);ck('no line twice',len({x for _,_,x in L})==len(L))
  ck('Aunt Deb is she, the men are he',not any(re.search(r"\b([Hh]e|[Hh]is|[Hh]im)\b",x) for c,k,x in L if c=='deb') and not any(re.search(r"\b([Ss]he|[Hh]er|[Hh]ers)\b",x) for c,k,x in L if c!='deb'),[x for c,k,x in L if re.search(r"\b(he|his|him)\b" if c=='deb' else r"\b(she|her)\b",x,re.I)])
  ck('no promises, odds or advice',not any(re.search(r'guarantee|\block\b|sure thing|free money|easy money|bet |odds|%|can\'t lose|will hit',x,re.I) for _,_,x in L),[x for _,_,x in L if re.search(r'guarantee|\block\b|sure thing|bet |odds|%',x,re.I)])
  FB='spiral|uprights|touchdown|tackle|football';BB='rim|hoop|threes|rebound|boards|dribbl|jump shot|basket'
  ck('football words only in football, basketball words only in basketball',not any(k.startswith('nba') and re.search(FB,x,re.I) or k.startswith('nfl') and re.search(BB,x,re.I) or '/' not in k and re.search(FB+'|'+BB,x,re.I) for c,k,x in L),[x for c,k,x in L if k.startswith('nba') and re.search(FB,x,re.I) or k.startswith('nfl') and re.search(BB,x,re.I)])
  props={'lawn chair':{'uncle/under','uncle/none','uncle/nopick'},'cushion':{'uncle/loss1'},'watch.':{'uncle/wait'},'coffee':{'deb/wait','deb/loss1'},'nails':{'deb/under','deb/none'},'paper':{'gene/under','gene/none','gene/loss1'},'hammock':{'dale/under','dale/none'},'tongs':{'dale/win2'},'hat off':{'dale/loss2'},'the bag':{'randy/nfl/tackle'},'clipboard':{'randy/wait'},'whistle':{'randy/wait','randy/loss2'},'vest':{'dale/nfl/throw'},'beer':set()}
  for w,ok in props.items():z={c+'/'+k for c,k,x in L if w in x.lower()};ck(f'"{w}" only where he has it in the picture',z<=ok,z-ok)
  M=E("""(()=>{const o=[];for(const sp of ['nfl','nba'])for(const c of Object.keys(QUIPS))for(let i=1;i<29;i++)for(const res of ['','won','lost','push','void'])for(const s of ['o','u'])for(const m of sp=='nfl'?['Pass yards','Receptions','Receiving yards','Rush yards','Kicking points','Tackles','Completions']:['Points','Rebounds','Assists','Threes made','Steals','Blocks','Points + rebounds']){const e={date:'2026-12-'+String(i).padStart(2,'0'),num:String(i),m,s,res},a=act(e),k=scene(sp,a,e,c);CV=[];cvs(sp,a,e,[c,'x','#fff'],0);const q=CV[0];q.ch=c;o.push([window.PPCast.key(q),k,!!quip(c,k,e.date),q.visualState,m,res,s])}return o})()""")
  ck(f'the words and the picture are always the same scene ({len(M)} looks)',len(M)>5000 and all(a==b_ and c for a,b_,c,*_ in M),[x for x in M if x[0]!=x[1] or not x[2]][:4]);q.context.close()
  for nm,B,now,pat in(('won',board([],None,pick(res='won',a=24.0)),ON,'win'),('lost',board([],None,pick(res='lost',a=2.0)),ON,'loss'),('waiting on the score',board([],None,pick(date='2026-12-30',t0='2026-12-31T01:00:00Z')),ON,'wait')):
    q,E=opn(B,now);ck('last pick '+nm+': the right scene',E("CV.at(-1).visualState")==pat,E('CV.map(x=>x.visualState)'));q.context.close()
finally:srv.kill()
print('PROP OF THE DAY TESTS',n,'failed',bad);sys.exit(bool(bad))
