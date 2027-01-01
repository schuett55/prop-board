"""PrizePicks with no sportsbook on a number: the stand-in 50% is never shown as a chance, and nothing but words changes. Made-up players, no network. python tests/test_noprice.py. ENGINE=webkit or chromium, EXE=path"""
import os,sys,json,time,subprocess,tempfile,copy
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PASS='made-up-board-only';os.environ.update(PROPLINE_KEY='none',BOARD_PASS=PASS);sys.path.insert(0,HERE)
import common;from playwright.sync_api import sync_playwright
bad=n=0
def ck(w,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',w,'' if ok else str(x)[:400],flush=True)
D='2026-12-29';AT='2026-12-29T15:00:00Z'
def row(p,g,m,f,k,l=5.5,side=0,**z):
  t=g.split('@');return dict(dict(g=g,p=p,t=t[side],o=t[1-side],pos='G',m=m,l=l,f=f,n=k,om=1.0,um=1.0,lg=[4,7,8,3,9,6,2,7,8,5],sn=[30,31,32],rk=15,av=6,se=[5,10],ha=[2,5],vs=[],hm=side,d=D,v=[4,7,8,3,9,6,2,7,8,5],gi=0,gp=[0,0,'12/27',10,0],vh=[]),**z)
G=[dict(k=k,n=k.replace('@',' at '),t=f'{D}T23:30:00Z',x='',w=0,wx=[],inj=[],sc=None) for k in('AA@BB','CC@DD','EE@FF')]
R=[row('Norm Noprice','AA@BB','Points',.5,0,l=21.5),row('Ed Even','CC@DD','Points',.5,6,l=17.5),row('Pat Priced','EE@FF','Rebounds',.57,6),row('Quinn Quarter','AA@BB','1Q Points',.5,0,l=4.5,side=1,pd='q1'),row('Hal Half','CC@DD','1H Points',.5,0,l=9.5,pd='h1')]
U=copy.deepcopy(R);U[0]['f']=.47
def side(r):
  a=dict(rows=r,games=G,gl=[[['12/%d'%(10+i),'XX',1] for i in range(10)]],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None);return dict(nfl=dict(a,rows=[],games=[],gl=[[]]),nba=a)
B=dict(lv=dict(nfl={},nba={}),lg=dict(nfl={},nba={}),asof=AT,sports=side(U),pp=dict(sports=side(R)))
root=tempfile.mkdtemp();H='function start(BOARD){\n';t=open(HERE+'/index.html').read();open(root+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'))
json.dump(dict(common.lock(json.dumps(B).encode()),ver='x',at=AT),open(root+'/board.json','w'));srv=subprocess.Popen([sys.executable,'-m','http.server','8981','-d',root],stderr=-3,stdout=-3);time.sleep(1)
try:
 with sync_playwright() as p:
  E_=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if E_=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None,args=['--no-sandbox']);print('browser',E_,b.version)
  def opn(ap):
    c=b.new_context(viewport=dict(width=390,height=760),timezone_id='America/Chicago');q=c.new_page();q.er=[];q.on('pageerror',lambda e:q.er.append(str(e)[:200]));q.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());q.clock.install(time=AT)
    q.add_init_script(f"localStorage.setItem('propboard-pass','{PASS}');localStorage.setItem('propboard3',JSON.stringify({{sp:'nba',v:'lines'}}));sessionStorage.setItem('pbap','{ap}')");q.goto('http://localhost:8981/');q.wait_for_selector('#nav button');q.wait_for_timeout(300);return q,lambda s:q.evaluate('c=>window.__ev(c)',s)
  for ap in('pp','ud'):
    q,E=opn(ap);ck(ap+' board open',E('AP')==ap,E('AP'));pp=ap=='pp'
    T=E("Object.fromEntries(DATA.nba.rows.map(d=>{const e=document.createElement('div');e.innerHTML=row(d,'o',[]);return [d.p,{t:e.textContent,pc:(e.textContent.match(/.{40}%.{25}/gs)||[]),bar:e.querySelectorAll('.cb').length,num:e.querySelector('.num').textContent}]}))")
    for who in('Norm Noprice','Quinn Quarter','Hal Half'):
      x=T[who]
      if pp:ck(f'{ap} {who}: row shows a dash, no percent, no bar, and says why',x['num']=='--' and '50%' not in x['t'] and not x['pc'] and not x['bar'] and 'chance unavailable' in x['t'],x['pc'])
      else:ck(f"{ap} {who}: Underdog's own price still gives a chance, marked",'%' in x['num'] and x['bar']==1 and 'No sportsbook price' in x['t'] and 'unavailable' not in x['t'],x)
    ck(ap+' a real 50% from 6 sportsbooks still shows as 50%',T['Ed Even']['num']=='50%' and T['Ed Even']['bar']==1,T['Ed Even'])
    E("card(DATA.nba.rows[0],'o')");x=E("$('pcd').innerText");k=E("[$('pcd').querySelector('.big .num').textContent,$('pcd').querySelectorAll('.cb').length,$('pcd').querySelectorAll('.bars i').length]")
    if pp:ck('pp card: dash, no bar, his games still there, no rough guess',k[0]=='--' and k[1]==0 and k[2]>0 and '50%' not in x and 'guess' not in x and 'chance unavailable' in x.lower() and "there's no chance to show" in x,[x[max(0,i-60):i+20] for i,c in enumerate(x) if c=='%'])
    else:ck("ud card: 47%, said to come from Underdog's own price",k[0]=='47%' and k[1]==1 and "comes from Underdog's own price" in x,(k,x))
    E("$('pcd').close()");E("card(DATA.nba.rows[1],'o')");ck(ap+' card of a real 50%',E("$('pcd').querySelector('.big .num').textContent")=='50%');E("$('pcd').close()")
    # every tab, both Lines and Games lists opened: a no-price player never has a percent next to his name or a bar
    for v,pre in(('lines','n=99'),('injuries',''),('trends',''),('early',"S.e='q1'"),('early',"S.e='h1'"),('picks','')):
      E(f"{pre or 0};S.v='{v}';draw(1)");q.wait_for_timeout(60)
      z=E("[...document.querySelectorAll('main details,main .leg')].filter(e=>/Norm Noprice|Quinn Quarter|Hal Half/.test(e.textContent)&&e.offsetParent).map(e=>{const s=e.querySelector('summary')||e;return [/\\d%/.test(s.textContent),e.querySelectorAll('.cb').length,[...e.querySelectorAll('button[data-t]')].some(b=>/\\d%/.test(b.textContent)),/50%/.test(e.textContent)]})")
      if v in('lines','early'):ck(f'{ap} {v} {pre}: found him',len(z)>0)
      if pp:ck(f'{ap} {v} {pre}: no percent, bar or button chance for him',not any(any(k) for k in z),z)
      if v=='lines':
        for so in('c','h','s','r'):E(f"$('so').value='{so}';draw(1)");o=E("[...document.querySelectorAll('#li details summary b')].map(b=>b.textContent)");ck(f'{ap} sort {so}: everyone listed',len(o)==3,o)
        E("$('so').selectedIndex=0;draw(1)")
    # his own picks: two priced, then one without
    K=E("Object.keys(S).join()")
    for who,s in((1,'o'),(2,'o')):E(f"document.querySelector('main')&&0");q.evaluate("()=>0")
    def add(i):
      E("S.v='lines';n=20;draw(1)");return E(f"(()=>{{const d=DATA.nba.rows[{i}],b=[...document.querySelectorAll('button[data-t]')].find(b=>b.dataset.t==d.id&&b.dataset.s=='o');if(!b)return 0;b.click();return 1}})()")
    ok=add(1)and add(2);ck(ap+' two picks added',ok and E('mine().length')==2,E('mine().length'));E("mysheet()");x=E("$('mcd').innerText||$('mcd').textContent");ck(ap+' two priced picks show 1 in N','1 in ' in x,x)
    w=E("JSON.stringify(worth(mine(),0,0).full)");ok=add(0);E('mysheet()');x=E("$('mcd').textContent");ck(ap+' third pick added',E('mine().length')==3)
    if pp:ck('pp sheet: no slip chance, no break-even, says why, payout still there','1 in ' not in x and 'Chance not shown' in x and 'Chance unavailable' in x and "can't work out the chance" in x and 'break even at our' not in x and E("$('mcx').textContent")=='6x',(x,E("$('mcx').textContent")))
    else:ck('ud sheet: 1 in N stays','1 in ' in x and 'rougher guess' in x,x)
    # nothing but words: chances, values, scores, pool and the order all still come from the stored number
    ck(ap+' stored number, value and score untouched',E("DATA.nba.rows.every((d,i)=>f(d,'o')==d.f&&fs(d,'o')==d.f&&val(d,'o')==d.f*d.om/BE)") and E('DATA.nba.rows[0].f')==(.5 if pp else .47))
    ck(ap+' never in a prebuilt slip',E("[3,4,5].every(z=>best(z).every(x=>x.d.n>2))"));ck(ap+' no page errors',not q.er,q.er);q.context.close()
finally:srv.kill()
print('NO PRICE TESTS',n,'failed',bad);sys.exit(bool(bad))
