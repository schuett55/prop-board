"""Old page against new page on the same boards: every pick, chance and payout in both sports, then the findings about the page. Chrome at iPhone size, no network."""
import json,subprocess,sys,time,datetime,os,itertools
from playwright.sync_api import sync_playwright
sys.path.insert(0,'/home/claude/prop-board');os.environ.update(PROPLINE_KEY='none',BOARD_PASS='practice-only-pass');import common
N=open('/tmp/fixdir').read().strip();P={'old':'/home/claude/prop-board/index.html','new':N+'/index.html'};ROOT=subprocess.check_output(['mktemp','-d']).decode().strip();H='function start(BOARD){\n'
for k,f in P.items():
  os.makedirs(f'{ROOT}/{k}');t=open(f).read();assert H in t;open(f'{ROOT}/{k}/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'))
srv=subprocess.Popen([sys.executable,'-m','http.server','8981','-d',ROOT],stderr=-3,stdout=-3);time.sleep(1)
def plain(f):o=json.load(open(f));b=common.unlock(o);return json.loads(b),o['at']
def put(D,at):
  o=dict(common.lock(json.dumps(D).encode()),ver='x',at=at)
  for k in P:json.dump(o,open(f'{ROOT}/{k}/board.json','w'))
def opn(b,k,at,S=None,sess=None,w=393):
  c=b.new_context(viewport=dict(width=w,height=760),device_scale_factor=2,timezone_id='America/Chicago');g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:200]));g.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());g.clock.install(time=at);g.add_init_script("localStorage.setItem('propboard-pass','practice-only-pass');localStorage.setItem('pbbeta','1');"+(f"if(!window.name){{localStorage.setItem('propboard3',{json.dumps(json.dumps(S))});window.name='x'}}" if S else ''))
  g.goto(f'http://localhost:8981/{k}/');g.wait_for_selector('#nav button',timeout=170000);g.clock.run_for(1500);g.clock.set_fixed_time(at);return c,g,er,lambda q:g.evaluate('c=>window.__ev(c)',q)
DUMP='''(()=>{const o={},id=L=>(L||[]).map(x=>x.d.id+x.s).join('~'),W=L=>{const w=L.length&&worth(L,0,0),f=L.length&&worth(L,1,0);return w?[w.p.toFixed(6),w.full.toFixed(4),w.W.toFixed(5),f?f.W.toFixed(5):'']:''};
for(const sp of ['nfl','nba'])for(const side of ['b','o'])for(const g of ['',...DATA[sp].games.slice(0,4).map(g=>g.k)]){S.sp=sp;S.both=false;S.side={...S.side,[sp]:side};S.g={[sp]:g?[g]:[]};S.own={};sides();OM={};
 for(const z of [3,4,5]){S.sz=z;const k=[sp,side,g,z].join('|');shuf(z).forEach((L,i)=>o[k+'|shuffle'+i]=[id(L),W(L)]);const L=best(z);o[k+'|plus']=id(options(L,z+1).slice(0,3))}
 S.sz=3;for(const [n,f] of [['hot',hotpick],['mix',mixpick]]){const q=f();for(const z of q.Z){const L=q.get(z);o[[sp,side,g,n,z].join('|')]=[id(L),W(L)]}}
 const sw=swpick();for(const z of sw.Z)o[[sp,side,g,'long',z].join('|')]=JSON.stringify([swbase(z).legs.map(c=>c.p+c.m+c.l),swbase(z).prob,swbase(z).pay]);if(sp=='nfl'){const y=storypick();o[[side,g,'story'].join('|')]=[id(y.L),y.pay]}
 if(!g)for(const z of [3,4,5]){S.sz=z;for(const by of ['h','p']){Object.assign(cz(),{m:by,h:20,p:8,lk:[],k:0,hd:null,mn:0,us:false});if(!czon()||czno())continue;const T=czstops(by,czall(by));for(const t of T){cz()[by]=t;const L=cur();o[['cz',sp,side,z,by,t].join('|')]=[id(L),W(L)]}}cz().m='a'}}
return JSON.stringify(o)})()'''
bad=0
def say(n,ok,x=''):
  global bad;bad+=not ok;print('  ','ok  ' if ok else 'FAIL',n,x)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  if 1:pass
  print('A. Every pick, chance and payout, old page against new')
  for f in('/tmp/four.json','/tmp/nine.json'):
    D,at=plain(f);put(D,at);R={}
    for k in P:c,g,er,E=opn(b,k,at);R[k]=json.loads(E(DUMP));say(f'{k} page errors',not er,er[:2]);c.close()
    a,n=R['old'],R['new'];d=[q for q in a if a[q]!=n.get(q)];say(f"{os.path.basename(f)}: {len(a)} slips and settings, {sum(q.startswith('cz') for q in a)} of them Customize, {sum('nba' in q for q in a)} NBA",not d and len(a)==len(n),f'different {len(d)} {d[:3]}')
  print('B. 4. A picked game starts while the app is open')
  D,at=plain('/tmp/nine.json')
  G=sorted(D['sports']['nba']['games'],key=lambda g:(g['t'],g['k']));t0=datetime.datetime.fromisoformat(at.replace('Z','+00:00'))
  for i,g in enumerate(G):g['t']=(t0+datetime.timedelta(minutes=30 if i<1 else 200+i)).strftime('%Y-%m-%dT%H:%M:%SZ')
  put(D,at)
  for k in P:
    for v in('stays open','closed and opened again later'):
      S=dict(sp='nba',v='picks',sz=3,g=dict(nba=[G[0]['k']]));at2=t0+datetime.timedelta(minutes=45);c,g,er,E=opn(b,k,at if v[0]=='s' else at2,S)
      if v[0]=='s':g.clock.set_fixed_time(at2)
      E('OM={};draw(1)');n=E('gset().length'),E("$('gs').textContent"),E("new Set(cur().map(x=>x.d.g)).size"),E("$('legs').innerText.slice(0,90)")
      print('  ',k,v,'| menu says',repr(n[1]),'| slip made from',n[2],'games |',repr(E("($('gx')||{}).innerText||''"))[:120])
      if k=='new':
        say('does not turn into All games',n[2]==0 and n[1]!='All games');say('says why',E("!$('gx').hidden"))
        for tab in('lines','trends','injuries','early','record','picks'):E(f"S.v='{tab}';draw(1)")
        E("S.both=true;S.v='picks';draw(1);S.both=false;draw(1)");g.screenshot(path='/home/claude/fx/shot_game_started.png');E("$('gs').click();$('gpk').open&&$('gpk').close();$('gall').click()");say('one tap shows all games',E("gname()")=='All games' and E('cur().length')==3);say('no page errors',not er,er[:2])
      c.close()
  print('C. 5. Customize with a player who is up on two days')
  D,at=plain('/tmp/nine.json');X=D['sports']['nba'];import copy,random
  rnd=random.Random(5);Gs=[g['k'] for g in X['games']];day2=(t0+datetime.timedelta(days=1));base=[r for r in X['rows'] if r['n']>=3 and not r.get('tm') and not r.get('pd') and not r.get('q') and r['om'] and r['om']*1.87<1.95]
  # 7 games: 4 tonight, 3 tomorrow. Three men have lines on both days, and theirs are the best ones
  keep=[];names=['Star One','Star Two','Star Three'];M=['Points','Rebounds','Assists','Threes made']
  for gi,k in enumerate(Gs[:7]):
    tm=k.split('@');dd=base[0]['d'] if gi<4 else (datetime.date.fromisoformat(base[0]['d'])+datetime.timedelta(days=1)).isoformat()
    for j in range(5):
      r=copy.deepcopy(base[(gi*7+j)%len(base)]);r.update(g=k,t=tm[j%2],o=tm[1-j%2],d=dd,p=f'Man {gi}{j}',m=M[(gi+j)%4],l=5.5+j,f=round(rnd.uniform(.44,.55),3),om=1.0,um=1.0,n=6,ru=0,cu=0,tp=0);r.pop('uc',None);r.pop('lo',None)
      if j<3 and gi in((0,1,2) if j==0 else (4,5,6) if j==1 else ()):r.update(p=names[gi%4%3 if gi<4 else gi-4],f=round(rnd.uniform(.60,.66),3))
      keep.append(r)
  X['rows']=keep;X['games']=X['games'][:8];X['fits']=[];X['hot']=X['mix']=X['swing']={};X['swc']=[]
  for i,g in enumerate(X['games']):g['t']=((t0 if i<4 else day2)+datetime.timedelta(hours=6)).strftime('%Y-%m-%dT%H:%M:%SZ')
  put(D,at)
  BR='''((by,z)=>{const F=[],B=czbase(),G={};for(const x of B)(G[x.d.g]=G[x.d.g]||[]).push(x);const K=Object.values(G),o=[];const go=(i,L)=>{if(L.length==z){if(new Set(L.map(x=>x.d.p)).size==z&&new Set(L.map(x=>x.d.t)).size>1&&L.every(x=>L.filter(y=>y.d.m==x.d.m).length<=2))o.push([L.reduce((a,x)=>a*fs(x.d,x.s),1),L.reduce((a,x)=>a*mu(x.d,x.s),BASE[z])]);return}for(let j=i;j<K.length;j++)for(const x of K[j])go(j+1,[...L,x])};go(0,[]);return o.length?[o.length,o.reduce((a,q)=>Math.max(a,q[0]),0)]:[0,0]})'''
  for k in P:
    c,g,er,E=opn(b,k,at,dict(sp='nba',v='picks',g=dict(nba=Gs[:7])));tot=emp=dupc=0;worst=0
    for side in('b','o'):
      for z in(3,4,5):
        E(f"S.sp='nba';S.side={{...S.side,nba:'{side}'}};S.sz={z};S.g={{nba:{json.dumps(Gs[:7])}}};sides();OM={{}};Object.assign(cz(),{{m:'h',lk:[],k:0,hd:null,mn:0,us:false}})");V=E("czall('h').map(o=>[o.L.map(x=>x.d.p),o.f])");dupc+=sum(len(set(v[0]))<z for v in V);tot+=len(V)
        T=E("czstops('h',czall('h'))");emp+=sum(E(f"cz().h={t};cur().length")!=z for t in T);n,m=E(BR+f"('h',{z})");mx=max([v[1] for v in V if len(set(v[0]))==z] or [0]);worst=max(worst,1-mx/m if m else 0);E('cz().h=99');got=E(f"(()=>{{const L=cur();return L.length=={z}?worth(L,0,0).p:0}})()");print('    ',k,side,z,f'legs: {n:,} good slips exist, likeliest {m:.4f}, search holds {mx:.4f}, top of the slider gives {got:.4f}')
    print('  ',k,f'kept {tot} candidates, {dupc} with a player twice, {emp} slider stops with no slip')
    if k=='new':say('no player twice, no empty stop, finds the likeliest slip',dupc==0 and emp==0 and worst<.002,f'worst miss {100*worst:.2f}%');say('no page errors',not er,er[:2])
    c.close()
  print('   lock on a man whose line tonight is taken down')
  for k in P:
    put(D,at);c,g,er,E=opn(b,k,at,dict(sp='nba',v='picks',g=dict(nba=Gs[:7])));E("S.side={...S.side,nba:'o'};S.sz=3;sides();OM={};Object.assign(cz(),{m:'h',h:15,lk:[],k:0,hd:null})")
    r=next(r for r in X['rows'] if r['p']=='Star One' and r['g']==Gs[0]);two=copy.deepcopy(D);q=[x for x in two['sports']['nba']['rows'] if not(x['p']=='Star One' and x['g']==Gs[0])]
    for x in q:
      if x['p']=='Star One':x['m']=r['m']
    two['sports']['nba']['rows']=q;E("draw(1)");rid=E(f"Object.values(all).find(d=>d.p=='Star One'&&d.g=='{Gs[0]}').id");lk=E(f"(()=>{{const d=all[{json.dumps(rid)}];return {{id:d.id,s:'o',p:d.p,m:d.m,g:d.g,d:d.d}}}})()") if k=='new' else E(f"(()=>{{const d=all[{json.dumps(rid)}];return {{id:d.id,s:'o',p:d.p,m:d.m}}}})()")
    c.close();put(two,at);c,g,er,E=opn(b,k,at,dict(sp='nba',v='picks',g=dict(nba=Gs[:7])));E("S.side={...S.side,nba:'o'};S.sz=3;sides();OM={}");E(f"Object.assign(cz(),{{m:'h',h:15,k:0,hd:null,lk:[{json.dumps(lk)}]}});draw(1)");z=E("cz().lk.map(l=>all[l.id].p+' on '+all[l.id].d)"),E("cz().nt");print('  ',k,'locked for',r['d'],'-> now',z[0] or 'nobody','|',z[1])
    if k=='new':say('lock is let go, not moved to his next game',not z[0])
    c.close()
  put(two,at);c,g,er,E=opn(b,'new',at,dict(sp='nba',v='picks',g=dict(nba=Gs[:7])));E("S.side={...S.side,nba:'o'};S.sz=3;sides();OM={}");E(f"Object.assign(cz(),{{m:'h',h:15,k:0,hd:null,lk:[{json.dumps({q:lk[q] for q in('id','s','p','m')})}]}});draw(1)");say('same with a lock in the old lock format',E('cz().lk.length')==0);c.close()
  mv=copy.deepcopy(D)
  for x in mv['sports']['nba']['rows']:
    if x['p']=='Star One' and x['g']==Gs[0]:x['l']+=1
  put(mv,at);c,g,er,E=opn(b,'new',at,dict(sp='nba',v='picks',g=dict(nba=Gs[:7])));E("S.side={...S.side,nba:'o'};S.sz=3;sides();OM={}");E(f"Object.assign(cz(),{{m:'h',h:15,k:0,hd:null,lk:[{json.dumps(lk)}]}});draw(1)");say('stays locked when only his number moves, same game',E("cz().lk.length==1&&all[cz().lk[0].id].g")==Gs[0],E("cz().nt"));c.close()
  print('D. 6. Whole numbers')
  D,at=plain('/tmp/nine.json')
  for r in D['sports']['nba']['rows']:
    if not r.get('tm') and not r.get('td') and r['l']>2:r['l']=int(r['l'])
  for q in('hot','mix','swing'):D['sports']['nba'][q]={}
  D['sports']['nba']['swc']=[];D['sports']['nba']['fits']=[];put(D,at)
  for k in P:
    c,g,er,E=opn(b,k,at,dict(sp='nba',v='picks',bt='5'));E("draw(1)");print('  ',k,'|',E("cur().map(x=>nm(x)).join(', ')"),'| label:',E("$('od').nextElementSibling.textContent"),'|',repr(E("$('vd').textContent"))[-150:]);
    if k=='new':say('says the chance is for no tie',E("/nothing ties/.test($('od').nextElementSibling.textContent)&&/can tie/.test($('vd').textContent)"));g.screenshot(path='/home/claude/fx/shot_ties.png');[E(f"S.v='{t}';draw(1)") for t in('lines','trends','early','picks')];E("card(cur()[0].d,'o')");say('no page errors',not er,er[:2])
    c.close()
  json.dump(dict(bad=bad),open('/home/claude/fx/page_bad.json','w'))
finally:srv.kill()
print('PAGE RESULT','PASS' if not bad else f'{bad} FAILED')
