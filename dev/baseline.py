"""Everything the page picks and says, on one locked board, with the clock stopped at the board's own time. Read only: no PropLine, no writes outside this folder.
python dev/baseline.py INDEX.html BOARD.json OUT.json    and    python dev/baseline.py diff A.json B.json"""
import sys,json,os,shutil,subprocess,time,hashlib,collections
JS=r'''()=>{
const STRIP=s=>s.replace(/ ?A pick on a whole number can tie\. Then it drops out and the slip pays less, so the chance here is for when nothing ties\./g,'').replace(/ ?Both are for when nothing ties\./g,'').replace(/ ?(That chance is for when it doesn't tie\. A tie drops the pick|Chance if it doesn't tie)/gi,'').replace(/estimated, if nothing ties/g,'estimated chance to hit').replace(/, if nothing ties/g,'').replace(/\s+/g,' ').trim(),O={},id=x=>x.d?x.d.id+'~'+x.s:[x.p,x.m,x.l,x.d].join('|'),R=(k,v)=>{O[k]=v},T=i=>$(i)?STRIP($(i).textContent):'';
const sharesG=L=>L.length>1&&new Set(L.map(x=>x.d&&x.d.g?x.d.g:x.g)).size<L.length;
const say=(k,L)=>{for(const bo of ['','25'])for(const fx of ['','1']){S.bo=bo;S.fx=fx;S.bt='5';S.own={};S.own[ok()]=L.map(x=>[x.d.id,x.s]);slip();R(k+'|says|boost '+(bo||0)+'|'+(fx?'flex':'std'),[T('od'),T('pa'),T('bp'),T('vd'),T('b4')])}S.bo='';S.fx='';S.own={}};
for(const app of ['ud','pp']){if(app=='pp'&&!B0.pp)continue;book(app);S.ap=app;
 for(const sp of ['nfl','nba']){S.sp=sp;S.own={};S.g={};
  const gs=['',...DATA[sp].games.filter(g=>Date.parse(g.t)>Date.now()).map(g=>g.k)];
  for(const g of gs){S.g={};if(g)S.g[sp]=[g];
   for(const side of ['b','o']){S.side={...(typeof S.side=='object'?S.side:{})};SETSIDE(sp,side);sides();OM={};
    for(const z of [3,4,5]){S.sz=z;SHX.c='';S.own={};OM={};const K=[app,sp,g||'all',side=='o'?'overs only':'overs + unders',z].join('|');let A=[];try{A=shuf(z)}catch(e){R(K+'|error',String(e))}
     A.forEach((L,n)=>R(K+'|'+(n?'shuffle '+n:'main'),L.map(id)));const L=A[0]||[];if(L.length<z)continue;R(K+'|shares a game',sharesG(L)?1:0);
     R(K+'|as shown',cur().map(id));L.forEach((o,i)=>{const rest=L.filter((_,j)=>j!=i),P=options(rest,L.length,o.d.p),sc=pscore(o.d,o.s),nx=P.find(x=>pscore(x.d,x.s)<sc)||P[0];R(K+'|swap '+(i+1),nx?id(nx):'')});
     if(z<5){const a=options(L,z+1)[0];R(K+'|one to add',a?id(a):'')}
     if(!g||gs.indexOf(g)<3)say(K,L)}}
   S.bo='';S.fx='';S.own={};SETSIDE(sp,'o');sides();OM={};
   for(const [n,f_,key] of [['price + hot',()=>hotpick(),'pz'],['game + players',()=>mixpick(),'mz']])for(const z of [3,4,5]){S[key]=z;try{const q=f_();if(q.z==z&&q.L.length){R([app,sp,g||'all',n,z].join('|'),q.L.map(id));const w=worth(q.L,0,0);R([app,sp,g||'all',n,z,'chance and pay'].join('|'),[w.p.toFixed(6),w.full.toFixed(4),sharesG(q.L)?1:0])}}catch(e){R([app,sp,g||'all',n,z,'error'].join('|'),String(e))}}
   for(const z of [3,4,5]){S.hz=z;try{const q=swpick();if(q.z==z&&q.W)R([app,sp,g||'all','long shot',z].join('|'),[q.W.legs.map(id),q.W.prob.toFixed(6),q.W.pay,sharesG(q.W.legs)?1:0])}catch(e){R([app,sp,g||'all','long shot',z,'error'].join('|'),String(e))}}
  }
  S.g={};if(app=='ud'&&sp=='nfl')for(const z of [3,4,5]){S.yz=z;try{const q=storypick();if(q.L.length)R(['ud|nfl|game story',z].join('|'),q.L.map(id))}catch(e){}}
  for(const v of ['record','lines','games','trends','injuries']){S.v=v;S.both=false;OM={};try{draw(1)}catch(e){R([app,sp,'tab',v,'error'].join('|'),String(e))}const m=document.querySelector('main').innerText;const m2=STRIP(m);R([app,sp,'tab',v].join('|'),HASH(m2)+' '+m2.length)}S.v='picks'}}
return O}'''
OUT=None
HOOK='function start(BOARD){\n'  # a peephole for the test, only in the throwaway copy it serves
def run(index,board,out):
  from playwright.sync_api import sync_playwright
  P=os.environ.get('BOARD_PASS','');d='/tmp/devsite';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);t=open(index).read();assert t.count(HOOK)==1;open(d+'/index.html','w').write(t.replace(HOOK,HOOK+'window.__ev=c=>eval(c);'));shutil.copy(board,d+'/board.json');at=json.load(open(board)).get('at') or os.environ.get('AT');port=8931;srv=subprocess.Popen([sys.executable,'-m','http.server',str(port),'-d',d],stderr=-3,stdout=-3);time.sleep(1);out_=[]
  try:
    with sync_playwright() as p:
      for turn in range(2):  # twice, to prove the answer does not move by itself
        b=p.chromium.launch(channel='chrome' if not os.path.exists('/usr/bin/google-chrome') else None,executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None);c=b.new_context(viewport=dict(width=390,height=844),timezone_id='America/Chicago');g=c.new_page();er=[];blocked=collections.Counter();g.on('pageerror',lambda e:er.append(str(e)[:160]))
        def rt(r):
          if 'localhost' in r.request.url:r.continue_()
          else:blocked[r.request.url.split('/')[2]]+=1;r.abort()
        g.route('**/*',rt);g.clock.install(time=at);g.add_init_script("localStorage.setItem('propboard-pass',"+json.dumps(P)+")");g.goto(f'http://localhost:{port}/');g.wait_for_selector('#nav button',timeout=60000);g.clock.run_for(1500);g.clock.set_fixed_time(at)
        js="(()=>{const HASH=s=>{let h=5381;for(let i=0;i<s.length;i++)h=(h*33^s.charCodeAt(i))>>>0;return h.toString(36)};const SETSIDE=(sp,x)=>{S.side={...(S.side||{}),[sp]:x=='o'?SIDEO:SIDEB}};const SIDEO='o',SIDEB='b';return ("+JS+")()})()"
        out_.append(g.evaluate('c=>window.__ev(c)',js));print('page errors',len(er),'| outside sites asked for and blocked',dict(blocked));b.close()
  finally:srv.kill()
  A,B=out_
  if OUT:return OUT(A)
  print('entries',len(A),'same on a second run',A==B);h=hashlib.sha256(json.dumps(A,sort_keys=True).encode()).hexdigest()[:16];print('BASE fingerprint',h,'| page',hashlib.sha256(open(index,'rb').read()).hexdigest()[:12],'| board',at);c=collections.Counter((k.split('|')[0],k.split('|')[1],'error' if k.endswith('error') else 'picks' if isinstance(v,list) and '|says|' not in k and 'chance' not in k else 'says' if '|says|' in k else 'other') for k,v in A.items());print('BASE counts',{' '.join(k):v for k,v in sorted(c.items())})
  s=[k for k,v in A.items() if k.endswith('shares a game')];print('BASE main slips',len(s),'sharing a game',sum(A[k] for k in s),'| with all games showing',sum(A[k] for k in s if '|all|' in k),'of',sum('|all|' in k for k in s));json.dump(dict(fp=h,at=at,o=A),open(out,'w'));return A==B
def diff(a,b):
  A,B=[json.load(open(f))['o'] for f in(a,b)];D=[k for k in sorted(set(A)|set(B)) if A.get(k)!=B.get(k)];pk=[k for k in D if '|says|' not in k and '|tab|' not in k and 'chance and pay' not in k];print('DIFF entries',len(D),'of',len(set(A)|set(B)),'| picks that changed',len(pk),'| words or numbers that changed',len(D)-len(pk));c=collections.Counter(' '.join(k.split('|')[:2])+' '+('says' if '|says|' in k else k.split('|')[-1]) for k in D);print('DIFF tabs that changed',sum('|tab|' in k for k in D));print('DIFF where',dict(c.most_common(20)));return not pk  # words may change on purpose, picks may not
if __name__=='__main__':
  a=sys.argv[1:];sys.exit(0 if (diff(*a[1:]) if a[0]=='diff' else run(*a)) else 1)
