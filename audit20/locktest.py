"""Locks made on the version that is live now, by tapping, then the app updates under them. Same address, same phone storage. Update, refresh, stale copy, background, full close."""
import sys,copy,datetime,re
src=open('/home/claude/fx/pagetest.py').read();exec(src.split("bad=0\n")[0].replace('8981','8991'));PAGE={k:open(f).read().replace(H,H+'window.__ev=c=>eval(c);') for k,f in P.items()}
PAGE={k:t.replace("VER='PAGEVER'","VER='%s'"%{'old':'aaaaaaaaaaaa','new':'bbbbbbbbbbbb'}[k]) for k,t in PAGE.items()};bad=0
def say(n,ok,x=''):
  global bad;bad+=not ok;print('  ','ok  ' if ok else 'FAIL',n,str(x)[:230])
def enc(D,at,ver):return json.dumps(dict(common.lock(json.dumps(D).encode()),ver=ver,at=at))
# two day board from section C of pagetest
c0=src[src.index("  D,at=plain('/tmp/nine.json');X=D"):src.index("  put(D,at)\n  BR=")];import textwrap
t0=datetime.datetime.fromisoformat(plain('/tmp/nine.json')[1].replace('Z','+00:00'));exec(textwrap.dedent(c0));TWO,AT=D,at
day1=Gs[0]
def gone1(D):
  q=copy.deepcopy(D);r=next(r for r in q['sports']['nba']['rows'] if r['p']=='Star One' and r['g']==day1);q['sports']['nba']['rows']=[x for x in q['sports']['nba']['rows'] if not(x['p']=='Star One' and x['g']==day1)]
  for x in q['sports']['nba']['rows']:
    if x['p']=='Star One':x['m']=r['m']
  return q
def moved1(D):
  q=copy.deepcopy(D)
  for x in q['sports']['nba']['rows']:
    if x['p']=='Star One' and x['g']==day1:x['l']+=1
  return q
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  class Phone:
    def __init__(s,D,at,page='old'):
      s.st=dict(html=PAGE[page],board=enc(D,at,{'old':'a'*12,'new':'b'*12}[page]),stale=0);s.at=at;s.c=b.new_context(viewport=dict(width=393,height=760),timezone_id='America/Chicago');s.er=[];s.open()
    def route(s,r):
      u=r.request.url
      if 'localhost' not in u:return r.abort()
      if 'board.json' in u:return r.fulfill(body=s.st['board'],content_type='application/json')
      if u.split('?')[0].endswith('/app/'):
        if s.st['stale'] and r.request.is_navigation_request():s.st['stale']-=1;return r.fulfill(body=PAGE['old'],content_type='text/html')
        return r.fulfill(body=s.st['html'],content_type='text/html')
      return r.fulfill(status=404,body='')
    def open(s):
      s.g=s.c.new_page();s.g.on('pageerror',lambda e:s.er.append(str(e)[:150]));s.g.route('**/*',s.route);s.g.clock.install(time=s.at);s.g.add_init_script("localStorage.setItem('propboard-pass','practice-only-pass');localStorage.setItem('pbbeta','1');document.addEventListener('DOMContentLoaded',()=>{})");s.g.goto('http://localhost:8991/app/');s.wait()
    def wait(s):
      s.g.wait_for_selector('#nav button',timeout=60000);s.g.clock.run_for(1500)
    E=lambda s,q:s.g.evaluate('c=>window.__ev(c)',q)
    ver=lambda s:'new' if s.E("typeof ggone=='function'") else 'old'
    def locks(s):return s.E("cz().lk.map(l=>[l.p,(all[l.id]||{}).d,(all[l.id]||{}).g,cur().some(x=>x.d.id==l.id)])")
    def refresh(s):  # the app's own Refresh button
      with s.g.expect_navigation(timeout=60000):
        s.g.evaluate("()=>{[...document.querySelectorAll('button')].find(b=>b.textContent.trim()=='Refresh'&&b.offsetParent).click()}")
        for _ in range(8):s.g.clock.run_for(500);time.sleep(.1)
      time.sleep(.6);s.wait()
  def setup(D,at,sp='nba',games=None,page='old'):
    f=Phone(D,at,page);f.E(f"S.sp='{sp}';S.both=false;S.v='picks';S.pg='slip';S.sz=3;S.side={{...S.side,{sp}:'{'b' if sp=='nfl' else 'o'}'}};S.g={{{sp}:{json.dumps(games or [])}}};sides();Object.assign(cz(),{{m:'h',h:15,open:true}});draw(1)");return f
  def tap(f,who=None):  # taps the lock on the slip, the way he does
    if who:f.E(f"cz().hd=null;Object.assign(cz(),{{h:27}});draw(1)")
    ok=f.g.evaluate("w=>{const b=[...document.querySelectorAll('#legs .lkb')].find(b=>!w||b.getAttribute('aria-label').includes(w));if(!b)return 0;b.click();return b.getAttribute('aria-label')}",who);f.E('draw(1)');return ok
  print('1. Real boards, both sports: lock by tapping on the live version, then the app updates')
  for sp,f_ in(('nba','/tmp/nine.json'),('nfl','/tmp/four.json')):
    D,at=plain(f_)
    if sp=='nfl':  # Customize needs three games, this board has two or four
      n=len(D['sports']['nfl']['games']);print('   NFL games on the board',n)
    f=setup(D,at,sp);
    if f.E("czno()") and not f.E("czp()"):print('  ',sp,'too few games for Customize');continue
    f.E('draw(1)');a=tap(f);l0=f.locks();raw=f.E("Object.keys(cz().lk[0]||{}).join()");m=f.E("cur().map(x=>x.d.id+x.s).sort().join()");print('  ',sp,'locked on',f.ver(),'version, saved as',raw,l0)
    for name,stale in(('update, then Refresh',0),('update, but the phone still holds the old page once',1)):
      f.st.update(html=PAGE['new'],board=enc(D,at,'b'*12),stale=stale);f.refresh();l=f.locks();say(f'{sp}: {name}',f.ver()=='new' and l==l0 and len(l)==1 and l[0][3],l);say('   the slip on the screen is the same',f.E("cur().map(x=>x.d.id+x.s).sort().join()")==m)
      f.st.update(board=enc(D,at,'b'*12));f.refresh();l=f.locks();say(f'{sp}: Refresh again on the new version',l==l0,l)
      f.g.evaluate("()=>{const v=x=>Object.defineProperty(document,'hidden',{configurable:true,get:()=>x});v(true);document.dispatchEvent(new Event('visibilitychange'))}");f.g.clock.run_for(60000);f.g.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))}");f.g.clock.run_for(1500);say(f'{sp}: to the background and back',f.locks()==l0)
      if not stale:
        f.g.close();f.open();print('     closed all the way and opened again:',f.E("cz().m"),'mode, locks',f.locks(),'(starts on Auto by design, same as the live version)');say(f'{sp}: nothing carried to a wrong game',f.locks()==[]);f.c.close();f=setup(D,at,sp);tap(f);l0=f.locks();m=f.E("cur().map(x=>x.d.id+x.s).sort().join()")
    say('no page errors',not f.er,f.er[:2]);f.c.close()
  print('2. A man with games on two days, locked for tonight on the live version')
  for name,ch,want in(('nothing else changes',lambda D:D,'kept'),('his number moves in the update',moved1,'kept'),('his line tonight is gone, tomorrow is still up',gone1,'let go')):
    for pg in('old','new'):
      f=setup(TWO,AT,'nba',Gs[:7]);f.E(f"(()=>{{const d=Object.values(all).find(d=>d.p=='Star One'&&d.g=='{day1}');cz().hd=null;cz().lk=[{{id:d.id,s:'o',p:d.p,m:d.m}}];draw(1)}})()");l0=f.locks()
      f.st.update(html=PAGE[pg],board=enc(ch(TWO),AT,{'old':'a'*12,'new':'b'*12}[pg]));f.refresh();l=f.locks();ok=(len(l)==1 and l[0][1]==l0[0][1] and l[0][2]==day1) if want=='kept' else l==[]
      if pg=='old':print('   live version stays:',name,'->',l)
      else:say(f'updated: {name} -> {want}',ok,l or f.E('cz().nt'));say('no page errors',not f.er,f.er[:2])
      f.c.close()
  print('3. Other things saved on the phone')
  D,at=plain('/tmp/nine.json');f=setup(D,at);f.E("(()=>{S.card=cur().slice(0,2).map(x=>[x.d.id,x.s]);S.bt='5';S.bo='25';keep();MYS=[{at:1,day:'2026-12-29',app:'ud',sp:'nba',key:'k',kind:'Auto',put:5,pays:23,est:4.6,f:.2,L:[{p:'A',say:'Over 1'}]}];mysave()})()");q="JSON.stringify([S.card,S.bt,S.bo,MYS,mine().length])";v=f.E(q);f.st.update(html=PAGE['new'],board=enc(D,at,'b'*12));f.refresh();say('Your picks, bet, boost and My slips after the update',f.E(q)==v and f.ver()=='new');f.g.close();f.open();say('and after closing and opening',f.E(q)==v);f.c.close()
finally:srv.kill()
print('LOCK RESULT','PASS' if not bad else f'{bad} FAILED')
