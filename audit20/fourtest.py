"""Locks made on the version that is live now, by tapping, then the app updates under them. Same address, same phone storage. Update, refresh, stale copy, background, full close."""
import sys,copy,datetime,re
src=open('/home/claude/fx/pagetest.py').read();exec(src.split("bad=0\n")[0].replace('8981','8993'));PAGE={k:open(f).read().replace(H,H+'window.__ev=c=>eval(c);') for k,f in P.items()}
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
      s.g=s.c.new_page();s.g.on('pageerror',lambda e:s.er.append(str(e)[:150]));s.g.route('**/*',s.route);s.g.clock.install(time=s.at);s.g.add_init_script("localStorage.setItem('propboard-pass','practice-only-pass');localStorage.setItem('pbbeta','1');document.addEventListener('DOMContentLoaded',()=>{})");s.g.goto('http://localhost:8993/app/');s.wait()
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
  MYQ="JSON.stringify([localStorage.getItem('pbslips'),MYS])"
  def slips(f):  # two saved slips with what the checkout paid, typed in on the live version
    f.E("(()=>{MYS=[{at:1767000000001,day:'2026-12-28',app:'ud',sp:'nfl',key:'a|b',kind:'Auto',put:3,pays:12.36,est:19.2,f:.17,up:1,L:[{p:'A Back',say:'Over 15.5 carries'}]},{at:1767000000002,day:'2026-12-29',app:'ud',sp:'nba',key:'c|d',kind:'hit chance',put:5,pays:23.27,est:4.65,f:.21,L:[{p:'A Guard',say:'Over 6.5 points'}]}];mysave()})()");return f.E(MYQ)
  SET="JSON.stringify([cz().m,cz().h,cz().p,cz().mn,cz().us,cz().open,S.sz,S.fx||'',S.side[S.sp],S.bt,S.bo,S.sp])"
  LK="JSON.stringify(cz().lk.map(l=>[l.id,l.s]))"
  B={'nba':plain('/tmp/nine.json'),'nfl':plain('/tmp/four.json')}
  def start(sp,page='old',D=None,m='h',v=18):
    D=D or B[sp][0];f=setup(D,B[sp][1],sp,page=page);f.E(f"S.bt='5';S.bo='20';Object.assign(cz(),{{m:'{m}',mn:.45,open:true}});cz().{m}={v};keep();draw(1)");my=slips(f);tap(f);f.E('draw(1)');return f,my
  for page in('old','new'):
    w='made on the live version' if page=='old' else 'made on the new version';print('=== Locks',w)
    for sp in('nba','nfl'):
      D,at=B[sp]
      for m,v in(('h',18),('p',6)):
        f,my=start(sp,page,m=m,v=v);a,l=f.E(SET),f.E(LK);sl=f.E("cur().map(x=>x.d.id+x.s).sort().join()")
        f.st.update(html=PAGE['new'],board=enc(D,at,'b'*12+('' if page=='old' else '')));
        if page=='new':f.st.update(board=enc(D,at,'b'*12))
        f.refresh();say(f"1 app update, {sp}, {'hit chance' if m=='h' else 'payout'} slider: lock, slider, lowest chance, size, bet, boost",f.E(SET)==a and f.E(LK)==l and l!='[]' and f.E("cur().map(x=>x.d.id+x.s).sort().join()")==sl,f.E(LK));say('   My slips and checkout payouts the same',f.E(MYQ)==my)
        f.c.close()
      def ch(fn,who):
        q=copy.deepcopy(D);R=[r for r in q['sports'][sp]['rows'] if r['p']==who];fn(q,R);return q
      import random as rn
      def prices(q,R):
        z=rn.Random(3)
        for r in q['sports'][sp]['rows']:r['f']=round(min(.97,max(.03,r['f']+z.uniform(-.004,.004))),3)
      def num(q,R):
        for r in R:
          if not r.get('pd'):r['l']+=1
      def flag(k):
        def g(q,R):
          for r in R:r[k]=1
        return g
      def gone(q,R):q['sports'][sp]['rows']=[r for r in q['sports'][sp]['rows'] if r not in R]
      def began(q,R):
        for g in q['sports'][sp]['games']:
          if g['k']==R[0]['g']:g['t']=(datetime.datetime.fromisoformat(at.replace('Z','+00:00'))-datetime.timedelta(minutes=5)).strftime('%Y-%m-%dT%H:%M:%SZ')
      for name,fn,want in(('all prices move a little',prices,1),('his number moves',num,1),('ruled out',flag('z'),0),('questionable',flag('q'),0),('line taken down',gone,0),('his game started',began,0)):
        f,my=start(sp,page);f.E("cz().mn=0;draw(1)");l=f.E("cz().lk[0]");who,g0=l['p'],f.E("all[cz().lk[0].id].g");f.st.update(html=PAGE['new'],board=enc(ch(fn,who),at,'b'*12));f.refresh();n=f.E("cz().lk.map(l=>[l.p,all[l.id].g,all[l.id].d])");nt=f.E("cz().nt")
        few=f.E("czno()");say(f"2 new board, {sp}: {name} -> {'stays' if want else 'let go, and says why'}",(len(n)==1 and n[0][0]==who and n[0][1]==g0) if want else (n==[] and ('unlocked' in nt)),nt.split('. ')[-2:] if not want else '');
        if f.E(MYQ)!=my:say('   My slips changed',False)
        f.c.close()
      # 3 closed all the way
      f,my=start(sp,page);f.E("S.card=cur().slice(0,2).map(x=>[x.d.id,x.s]);keep()");keepq="JSON.stringify([S.sp,S.sz,S.side,S.bt,S.bo,S.fx||'',S.card])";a=f.E(keepq);f.st.update(html=PAGE['new'],board=enc(D,at,'b'*12));f.g.close();f.open();say(f"3 closed and reopened, {sp}: sport, size, kind, bet, boost and Your picks come back; Customize on Auto with no locks, as today",f.E(keepq)==a and f.E("cz().m")=='a' and f.E("cz().lk.length")==0);say('   My slips and checkout payouts the same',f.E(MYQ)==my);f.c.close()
      # 4 the next game day: everybody plays somebody else tomorrow, or the same team again
      for name,swap in(('another matchup',1),('the same two teams again',0)):
        f,my=start(sp,page);l=f.E("cz().lk[0]");own=f.E("(()=>{S.own['zz']=cur().map(x=>[x.d.id,x.s]);S.card=cur().map(x=>[x.d.id,x.s]);S.g={...S.g,[S.sp]:[cur()[0].d.g]};keep();return 1})()");q=copy.deepcopy(D);at2=(datetime.datetime.fromisoformat(at.replace('Z','+00:00'))+datetime.timedelta(days=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
        for s_ in q['sports'].values():
          K={g['k']:('X'+g['k'] if swap else g['k']) for g in s_['games']}
          for g in s_['games']:g['k']=K[g['k']];g['t']=(datetime.datetime.fromisoformat(g['t'].replace('Z','+00:00'))+datetime.timedelta(days=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
          for r in s_['rows']:r['g']=K[r['g']];r['d']=(datetime.date.fromisoformat(r['d'])+datetime.timedelta(days=1)).isoformat()
          for a_ in('hot','mix','swing'):s_[a_]={}
          s_['swc']=[];s_['fits']=[];s_['story']=[]
        f.E("S.g={...S.g,[S.sp]:[]};keep()");f.st.update(html=PAGE['new'],board=enc(q,at2,'b'*12));f.g.clock.set_system_time(at2) if hasattr(f.g.clock,'set_system_time') else f.g.clock.set_fixed_time(at2);f.at=at2;f.refresh();f.g.clock.set_fixed_time(at2);f.E("OM={};draw(1)")
        n,nt=f.E("cz().lk.length"),f.E("cz().nt");say(f"4 next game day, {sp}, {name}: the old lock is let go and it says so",n==0 and 'unlocked' in nt,nt);say('   no hand made slip or Your picks from yesterday either',f.E("!S.own['zz']&&mine().length==0"));say('   My slips and checkout payouts the same',f.E(MYQ)==my);say('   no page errors',not f.er,f.er[:2]);f.c.close()
finally:srv.kill()
print('FOUR SITUATIONS RESULT','PASS' if not bad else f'{bad} FAILED')
