"""The page on small made-up boards: Customize search and locks, ties, a picked game that started. python tests/test_page.py [index.html]. ENGINE=webkit (Safari's engine) or chromium, EXE=path to a browser."""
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
root=tempfile.mkdtemp();H='function start(BOARD){\n';t=open(IDX).read();assert H in t;open(root+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'));srv=subprocess.Popen([sys.executable,'-m','http.server','8972','-d',root],stderr=-3,stdout=-3);time.sleep(1)
def put(B):json.dump(dict(common.lock(json.dumps(B).encode()),ver='x',at=AT),open(root+'/board.json','w'))
try:
 with sync_playwright() as p:
  E_=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if E_=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None,args=['--no-sandbox']);print('browser',E_,b.version)
  def opn(g=None,S=None):
    c=b.new_context(viewport=dict(width=390,height=760),timezone_id='America/Chicago');q=c.new_page();q.er=[];q.on('pageerror',lambda e:q.er.append(str(e)[:200]));q.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());q.clock.install(time=AT);q.add_init_script(f"localStorage.setItem('propboard-pass','{PASS}');localStorage.setItem('propboard3',{json.dumps(json.dumps(dict(sp='nba',v='picks',sz=3,g=dict(nba=g or []),side=dict(nfl='b',nba='o'),**(S or {}))))})");q.goto('http://localhost:8972/');q.wait_for_selector('#nav button',timeout=120000);q.clock.run_for(1500);q.clock.set_fixed_time(AT);return q,(lambda x:q.evaluate('c=>window.__ev(c)',x))
  G=[gm('AA@BB'),gm('CC@DD',D2),gm('EE@FF'),gm('YY@ZZ',D2)];P3=[g['k'] for g in G[:3]]
  # the counterexample of the Audit 21 review: four men, two of them in one game with the same kind of pick and the same chance
  R=[row('Twice','AA@BB','Points',.60),row('Other','AA@BB','Points',.60,om=.95,side=1),row('Twice','CC@DD','Rebounds',.60,d=D2),row('Third','EE@FF','Assists',.60)];put(board(R,G));q,E=opn(P3)
  for by in('h','p'):
    v=E(f"Object.assign(cz(),{{m:'{by}',h:20,p:6,lk:[],k:0,hd:null,mn:0,us:false}});czall('{by}').map(o=>o.L.map(x=>x.d.p+' '+x.d.g).sort())");s=E('cur().map(x=>x.d.p).sort()');ck(f"four men, two alike in one game, by {'chance' if by=='h' else 'payout'}: finds the one slip there is",v==[['Other AA@BB','Third EE@FF','Twice CC@DD']] and s==['Other','Third','Twice'],(v,s))
  ck('no page errors',not q.er,q.er);q.context.close()
  # random boards against every allowed slip: one, two and three game days, 3 to 5 legs, no lock to two locks, no lowest chance or 45, 50, 55%
  import collections;D3=['2026-12-29','2026-12-30','2026-12-31'];rnd=random.Random(int(os.environ.get('SEED','21')));SETS=int(os.environ.get('SETS','150'));q,E=opn(P3);C_=collections.Counter();F=collections.Counter();worst=0;T=[]
  for k in range(SETS):
    days=k%3+1;ng=rnd.choice([4,5,6,7]);K=[f'{chr(65+i)*2}@{chr(75+i)*2}' for i in range(ng)];names=[f'Star {i}' for i in 'abcdef'][:rnd.randint(1,6)];R=[];sm=rnd.random()<.5;dy=[D3[i*days//ng] for i in range(ng)]
    for i,g in enumerate(K):
      for j in range(rnd.randint(1,5)):
        nm=rnd.choice(names) if days>1 and rnd.random()<.5 else f'Man {"abcdefg"[i]}{"abcde"[j]}'
        if any(r['p']==nm and (r['g']==g or r['d']==dy[i]) for r in R):continue
        R.append(row(nm,g,rnd.choice(M[:3] if sm else M),rnd.choice([.45,.5,.55,.6]) if sm else round(rnd.uniform(.42,.66),3),om=rnd.choice([.9,1.0]) if sm else round(rnd.uniform(.85,1.04),3),side=j%2,d=dy[i]))
    B=board(R,[gm(g,dy[i]) for i,g in enumerate(K)]+[gm('YY@ZZ',D3[2])])
    E("(B=>{const D=B.sports.nba,o=DATA.nba;for(const k in all)if(k.split('|')[1]=='nba')delete all[k];D.rows.forEach(d=>{d.id=d.d+'|nba|'+d.p+'|'+d.m+'|'+d.l;d.G=D.games.find(g=>g.k==d.g);d.h=.5;d.wind=false;all[d.id]=d});Object.assign(o,D);FT.nba=[];OM={};CZM={};S.g={nba:%s};S.own={};S.side={...S.side,nba:'o'};sides()})(%s)"%(json.dumps(K),json.dumps(B)))
    for z in(3,4,5):
      for nl in(0,1,2):
        mn=rnd.choice([0,0,.45,.5,.55]);LK=[]
        for r in rnd.sample(R,len(R)):
          if len(LK)<nl and r['f']>=mn and all(r['g']!=y['g'] and r['p']!=y['p'] for y in LK):LK.append(r)
        if len(LK)<nl:continue
        P=[r for r in R if r['f']>=mn];A=[(math.prod(r['f'] for r in c),math.prod(r['om'] for r in c)) for c in itertools.combinations(P,z) if all(r in c for r in LK) and len({r['g'] for r in c})==z and len({r['p'] for r in c})==z and len({r['t'] for r in c})>1 and all(sum(r['m']==m for r in c)<3 for m in M)]
        lk=json.dumps([dict(id=f"{r['d']}|nba|{r['p']}|{r['m']}|{r['l']}",s='o',p=r['p'],m=r['m'],g=r['g'],d=r['d']) for r in LK])
        V=E(f"(()=>{{S.sz={z};OM={{}};CZM={{}};const out=[];let ms=0;for(const by of ['h','p']){{Object.assign(cz(),{{m:by,h:20,p:8,lk:{lk},k:0,hd:null,mn:{mn},us:false}});const t=performance.now(),v=czall(by);ms+=performance.now()-t;out.push(v.map(o=>[o.f,o.x/BASE[S.sz],o.L.map(x=>[x.d.p,x.d.g,x.d.m,x.d.f,x.d.t])]))}}cz().m='h';const L=cur();return [out[0],out[1],ms,L.length,cz().lk.length,L.map(x=>x.d.id)]}})()")
        kind=f'{days} day{"s" if days>1 else ""}, {z} legs, {nl} locked'+(', lowest chance' if mn else '');C_[kind]+=1;T.append(V[2])
        for by in(0,1):
          for f_,x_,L in V[by]:
            if len({l[0] for l in L})<z or len({l[1] for l in L})<z or len({l[4] for l in L})<2 or any(sum(l[2]==m for l in L)>2 for m in M) or min(l[3] for l in L)<mn or any(not any(l[0]==r['p'] and l[1]==r['g'] for l in L) for r in LK):F['broke a rule']+=1
        if V[4]!=len(LK):F['lost a lock']+=1
        if not A:F['made one up']+=bool(V[0] or V[1]);continue
        if not V[0]:F['found none']+=1;continue
        w=max(1-max(x[0] for x in V[0])/max(a[0] for a in A),1-max(x[1] for x in V[1])/max(a[1] for a in A if a[0]>=.01) if V[1] else 1);worst=max(worst,w);F['missed the best']+=w>.001;F['slip on the screen short or without the lock']+=V[3]!=z or any(f"{r['d']}|nba|{r['p']}|{r['m']}|{r['l']}" not in V[5] for r in LK)
  T.sort();ck(f'{SETS} random boards, {sum(C_.values())} searches, {len(C_)} kinds of setting: always the likeliest and the best paying slip, every rule and lock kept',not +F,dict(+F));print('     worst gap to the true best',f'{100*worst:.2f}%','| search, both modes: middle',f'{T[len(T)//2]:.0f} ms, slowest {T[-1]:.0f} ms');ck('no page errors',not q.er,q.er);q.context.close()
  # locks
  R=[row('Twice','AA@BB','Points',.60),row('Twice','CC@DD','Points',.60,d=D2,l=6.5),row('Third','EE@FF','Assists',.58),row('Fourth','EE@FF','Points',.55,side=1),row('Fifth','AA@BB','Steals',.52,side=1),row('Sixth','CC@DD','Assists',.53,d=D2)]
  old=dict(id=f'{D1}|nba|Twice|Points|5.5',s='o',p='Twice',m='Points');new=dict(old,g='AA@BB',d=D1)
  for nm,lk in(('old',old),('new',new)):
    put(board(R[1:],G));q,E=opn(P3);E(f"Object.assign(cz(),{{m:'h',h:15,k:0,hd:null,lk:[{json.dumps(lk)}]}});draw(1)");ck(f'{nm} lock, his line tonight is gone: let go, not moved to tomorrow',E('cz().lk.length')==0 and 'unlocked' in E('cz().nt'),E('cz().nt'));q.context.close()
    put(board([dict(R[0],l=7.5)]+R[1:],G));q,E=opn(P3);E(f"Object.assign(cz(),{{m:'h',h:15,k:0,hd:null,lk:[{json.dumps(lk)}]}});draw(1)");ck(f'{nm} lock, only his number moved: stays, same game',E("cz().lk.length==1&&all[cz().lk[0].id].g")=='AA@BB',E('cz().nt'));q.context.close()
  # ties
  G1=[gm('AA@BB'),gm('CC@DD'),gm('EE@FF'),gm('GG@HH')]
  for whole in(1,0):
    R=[row(f'Man {a}',g['k'],m,f,l=5 if whole else 5.5,side=i%2) for i,(a,g,m,f) in enumerate([(a,g,M[(i+j)%5],.5+.02*j) for i,g in enumerate(G1) for j,a in enumerate((f'{"abcd"[i]}x',f'{"abcd"[i]}y'))])];put(board(R,G1));q,E=opn([],dict(bt='5'));E("Object.assign(cz(),{m:'h',h:15,open:true});draw(1)");want=bool(whole);has=lambda t:'nothing ties' in t
    for name,x in(('the slip',"$('od').nextElementSibling.textContent"),('Customize',"$('czl').textContent"),('Compare, chance',"$('czq').rows[1].cells[0].textContent"),('Compare, average back',"[...$('czq').rows].find(r=>/^Average back/.test(r.textContent)).cells[0].textContent"),('Compare, average return',"[...$('czq').rows].find(r=>/^Average return/.test(r.textContent)).cells[0].textContent"),('Compare, break even',"[...$('czq').rows].find(r=>/^Chance needed/.test(r.textContent)).cells[0].textContent")):t=E(x);ck(f"{name} {'says' if want else 'does not say'} if nothing ties",has(t)==want,t)
    E("window.__t=[];const f_=CanvasRenderingContext2D.prototype.fillText;CanvasRenderingContext2D.prototype.fillText=function(t,...a){window.__t.push(t);return f_.call(this,t,...a)};navigator.canShare=undefined;$('sh').click()");q.clock.run_for(3000);time.sleep(.8);t=E("window.__t.join(' | ')");ck(f"shared picture {'says' if want else 'does not say'} it",has(t)==want and ('chance to hit' in t)!=want,t);t=E('PIC&&PIC.txt||""');ck(f"shared text {'says' if want else 'does not say'} it",has(t)==want and '1 in' in t,t)
    ck('no page errors',not q.er,q.er);q.context.close()
  # a picked game that started
  put(board(R,G1));q,E=opn(['AA@BB']);q.clock.set_fixed_time('2026-12-30T00:30:00Z');E("DATA.nba.games.forEach(g=>{if(g.k!='AA@BB')g.t='2026-12-30T03:00:00Z'});DATA.nba.rows.forEach(d=>delete d.G.ms);OM={};draw(1)");ck('a picked game that started does not become All games',E('cur().length')==0 and E("$('gs').textContent")!='All games' and E("!$('gx').hidden"),E("$('gs').textContent"));E("$('gall').click()");ck('one tap shows all games',E('gname()')=='All games' and E('cur().length')==3);ck('no page errors',not q.er,q.er)
finally:srv.kill()
print('PAGE TESTS',n,'failed',bad);sys.exit(bool(bad))
