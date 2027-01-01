src=open('/tmp/navmock/shot.py').read().split("  for w,h,dark in(")[0]
exec(src+"""
  T='2027-01-01T16:00:00Z'
  def opn2(f,store=None):
    c=b.new_context(viewport=dict(width=393,height=852),timezone_id='America/Chicago');q=c.new_page();q.er=[];q.on('pageerror',lambda e:q.er.append(str(e)));q.route('**/*',lambda r:r.continue_() if r.request.url[:4]=='file' else r.abort());q.clock.install(time=T)
    if store:q.add_init_script('const o='+json.dumps(store)+';for(const k in o)localStorage.setItem(k,o[k])')
    q.goto(f'file:///tmp/navmock/{f}.html');q.clock.run_for(2000);q.clock.set_fixed_time(T);return q,lambda x:q.evaluate('c=>window.__ev(c)',x)
  # 1. what he saved with the live page opens the same in the new one
  q,E=opn2('old');E("S.sp='nba';S.both=true;S.sz=4;S.fx=true;S.side={nfl:'o',nba:'b'};S.bt='7';S.bo='25';S.w=5;S.g={nfl:['KC@DEN']};putm(DATA.nfl.rows.slice(1,3).map(d=>({d,s:'o'})));MYS.push({at:1798000000000,day:'2026-12-24',sp:'nfl',app:'ud',fx:false,kind:'Auto',put:5,pays:31.2,est:6.1,f:.17,L:[{p:'M. Saved',say:'over 4.5 receptions',t:'KC',f:.58}]});mysave();draw(1);keep()")
  st=q.evaluate('Object.fromEntries(Object.entries(localStorage))');W="JSON.stringify([S,MYS,mine().map(x=>x.d.id+x.s),cur().map(x=>x.d.id+x.s)])";q,E=opn2('old',st);a=E(W);at=E("(S.v='record',draw(1),$('myl').textContent)");n_,F=opn2('test',st);c=F(W);ct=F("(S.v='record',draw(1),$('myl').textContent)");print('HISTORY kept keys',sorted(st),'| settings, picks and My slips the same:',a==c,'| My slips on the page the same:',at==ct and 'M. Saved' in ct);st2=n_.evaluate('Object.fromEntries(Object.entries(localStorage))');g,G=opn2('old',st2);print('HISTORY and back again to the old page:',G(W)==F(W) or G("JSON.stringify(MYS)")==F("JSON.stringify(MYS)"))
  # 2. the same taps in both pages, 600 of them, compared after each one
  WALK='''(()=>{let seed=SEED;const R=()=>(seed=seed*48271%2147483647)/2147483647,O=[];const key=b=>[b.id,...Object.entries(b.dataset).map(x=>x.join('='))].join(',');
   for(let i=0;i<150;i++){let B=[...document.querySelectorAll('#sp button:not(:disabled),#nav button,#jp button,#sz button,#ou button,#shf,#rs,#legs button:not(.tg),#fx button,#cz button,#es button,#plus button,#bz button,#b4 button,#el button[data-t],#li summary')].filter(b=>!b.hidden&&b.offsetParent&&!b.disabled);B=B.filter(b=>!(b.dataset.sp=='both'&&S.v!='picks'));B.sort((a,b)=>key(a)<key(b)?-1:key(a)>key(b)?1:0);const b=B[Math.floor(R()*B.length)];const k=key(b)||b.tagName;b.click();let v='';try{const x=cur(),w=worth(x,S.fx?1:0,boost());v=x.map(y=>y.d.id+y.s).join()+(w?w.p+'/'+w.full:'')}catch(e){v='ERR '+e}O.push([k,v,S.sp,S.v,S.pg,S.sz,S.both,JSON.stringify(S.side),JSON.stringify(S.card),document.querySelector('main').innerText.replace(/\\\\\\\\s+/g,' ').length>0])}return JSON.stringify(O)})()'''
  tot=0;dif=0
  for s in(11,22,33,44):
    r=[]
    for f in('old','test'):q,E=opn2(f);E("S.sp='nba';S.v='picks';S.both=false;S.pg='slip';"+("RV=true;$('bb').open=true;" if f=='test' else '')+"draw(1)");r.append(json.loads(E(WALK.replace('SEED',str(s)))));er=q.er
    D=[i for i,(x,y) in enumerate(zip(*r)) if x!=y];tot+=len(r[0]);dif+=len(D);print('TAPS seed',s,len(r[0]),'different',len(D),'errors',er[:1],[ (r[0][D[0]],r[1][D[0]]) ] if D else '',len({x[0] for x in r[0]}),'kinds of button')
  print('TAPS all',tot,'different',dif)
""")
