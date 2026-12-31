"""What the page says when there is no Prop of the day: an old board, lines not up, nothing good enough, games started, or really no games. Made-up boards, a set clock, nothing asked for. python tests/test_podstatus.py [index.html]. ENGINE=webkit or chromium, EXE=path to a browser."""
import os,sys,json,time,subprocess,tempfile,copy
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PASS='made-up-board-only';os.environ.update(PROPLINE_KEY='none',BOARD_PASS=PASS);sys.path.insert(0,HERE)
import common,sched;from playwright.sync_api import sync_playwright
IDX=sys.argv[1] if len(sys.argv)>1 else HERE+'/index.html';bad=n=0
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else str(x)[:700],flush=True)
# the list of games
P=tempfile.mkdtemp()+'/s.json';T0=1798700000;z=lambda t:time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(t));e=lambda i,t,**k:dict(dict(id=i,commence_time=z(t),home_team='A',away_team='B'),**k)
O=sched.keep(P,dict(nfl=[e(1,T0+3600),e(2,T0+90000),e(3,T0+99999,is_outright=True),e(4,T0+30*86400),{'id':5},7],nba=[]),T0);ck('games kept, bets on a season winner and broken entries are not',set(O['nfl']['g'])=={'1','2'} and O['nba']['g']=={},O)
O=sched.keep(P,dict(nfl=[e(2,T0+95000)],nba=[]),T0+7200);ck('a game that started and left the list is remembered, a moved one has its new time',O['nfl']['g']=={'1':z(T0+3600),'2':z(T0+95000)},O)
O=sched.keep(P,dict(nfl=[],nba=[]),T0+7300);ck('a game called off before its start is gone',set(O['nfl']['g'])=={'1'},O);O=sched.keep(P,dict(nba=[]),T0+99999);ck('a sport that did not answer stays as it was, with its old time',O['nfl']['at']==T0+7300 and '1' in O['nfl']['g'])
O=sched.keep(P,dict(nfl=[]),T0+4*86400);ck('old games are let go',O['nfl']['g']=={});open(P,'w').write('broken');ck('a broken file starts over',sched.keep(P,dict(nfl=[e(1,T0+9)]),T0)['nfl']['g']!={});ck('the page gets times only',sched.page(O).keys()=={'nfl','nba'} and set(sched.page(O)['nba'])=={'at','t'})
# the page
gm=lambda k,t:dict(k=k,n=k.replace('@',' at '),t=t,x='',w=0,wx=[],inj=[],sc=None)
def row(p,g,t,team=False,m='Points'):a=g.split('@');return dict(g=g,p=p,t=a[0],o=a[1],pos='G',m='Moneyline' if team else m,l=5.5,f=.55,n=6,om=1.,um=1.,lg=[4,7,8,3,9,6,2,7,8,5],sn=[30,31,32],rk=15,av=6,se=[5,10],ha=[2,5],vs=[],hm=0,d=t[:10],v=[4,7,8,3,9,6,2,7,8,5],gi=0,gp=[0,0,'12/27',10,0],vh=[],**(dict(tm=1,say=dict(o='To win',u='')) if team else {}))
star=lambda d,cur=None,last=None,on=False:dict(d=d,on=on,lk=d+'T20:00:00Z',cur=cur,last=last,w=1,k=1,said=60,need=57,back=1.0,past=[])
pick=lambda t0,date,res='':dict(date=date,g='AA@BB',t='AA',o='BB',hm=0,p='Some Man',num='7',m='Points',l=5.5,s='o',x=.9,f=.62,n=6,lg=[7,8,9,6,7],t0=t0,lock=1,was='',res=res)
def sport(G=(),R=(),s=None):return dict(rows=list(R),games=list(G),gl=[[['12/%d'%(10+i),'XX',1] for i in range(10)]],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None,star=s)
def board(at,nfl,nba,sch=None):return dict(lv=dict(nfl={},nba={}),lg=dict(nfl={},nba={}),asof=at,sports=dict(nfl=nfl,nba=nba),**({'sch':sch} if sch is not None else {})),at
ep=lambda s:__import__('calendar').timegm(time.strptime(s,'%Y-%m-%dT%H:%M:%SZ'))
S=lambda at,nfl=(),nba=():dict(nfl=dict(at=ep(at),t=list(nfl)),nba=dict(at=ep(at),t=list(nba)))
root=tempfile.mkdtemp();H='function start(BOARD){\n';t=open(IDX).read();assert H in t;open(root+'/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'));srv=subprocess.Popen([sys.executable,'-m','http.server','8979','-d',root],stderr=-3,stdout=-3);time.sleep(1)
try:
 with sync_playwright() as p:
  E_=os.environ.get('ENGINE','webkit');b=p.webkit.launch() if E_=='webkit' else p.chromium.launch(executable_path=os.environ.get('EXE') or None,args=['--no-sandbox']);print('browser',E_,b.version)
  def see(B,now,sp='nfl',both=False,tz='America/Chicago',shot=None,then=None):
    B,at=B;json.dump(dict(common.lock(json.dumps(B).encode()),ver='x',at=at),open(root+'/board.json','w'));c=b.new_context(viewport=dict(width=390,height=844),timezone_id=tz,device_scale_factor=2);q=c.new_page();er=[];q.on('pageerror',lambda e:er.append(str(e)[:200]));q.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());q.clock.install(time=now)
    q.add_init_script(f"localStorage.setItem('propboard-pass','{PASS}');localStorage.setItem('propboard3',{json.dumps(json.dumps(dict(sp=sp,v='picks',sz=3,g={},both=both,side=dict(nfl='b',nba='o'))))});sessionStorage.setItem('pbpg','pd')");q.goto('http://localhost:8979/index.html');q.wait_for_function('window.__ev&&document.querySelector("#jp button, #pd")',timeout=20000)
    E=lambda x:q.evaluate('c=>window.__ev(c)',x);E("S.pg='pd';draw(1)")
    if then:q.clock.run_for(then) if isinstance(then,int) else (q.clock.set_fixed_time(then),E('tick()'))
    o=dict(t=' '.join(q.inner_text('#pd').split()),k=[E("gamesday('nfl').k"),E("gamesday('nba').k")],e=E('empty_()'),er=er,w=E("document.documentElement.scrollWidth"))
    if shot:q.screenshot(path=shot)
    c.close();return o
  TON='2027-01-01T01:15:00Z';SH=os.environ.get('SHOTS')  # tonight, Thursday December 31, 7:15 PM Central
  G=[gm('BAL@CIN',TON)];late='2026-12-31T04:40:00Z';morn='2026-12-31T14:56:00Z';has=lambda o,*w:all(x in o['t'] for x in w);no=lambda o,*w:not any(x in o['t']+o['e'] for x in w)
  # what he saw: last night's board, this morning
  B=board(late,sport(G,[row('One','BAL@CIN',TON,m='Receptions')],star('2026-12-30')),sport([],[],star('2026-12-30')),S(late,[TON],['2026-12-31T18:00:00Z']))
  o=see(B,'2026-12-31T13:30:00Z',shot=SH and SH+'/old.png');ck("7:30 AM, last night's board: not up yet, with tonight's game, never 'no football'",o['k'][0]=='old' and has(o,"Today's pick isn't up yet",'Wednesday at 10:40 PM','around 9 AM','1 NFL game on today','7:15 PM') and no(o,'No football','No games'),o)
  o=see((dict(B[0],sch=None) and {k:v for k,v in B[0].items() if k!='sch'},late),'2026-12-31T13:30:00Z');ck('the same with a board from before this change',o['k'][0]=='old' and no(o,'No football','No games'),o)
  o=see(B,'2026-12-31T17:00:00Z');ck('11 AM and still the old board: says it is late',has(o,'running late') and no(o,'No football'),o)
  o=see(B,'2026-12-31T13:30:00Z',sp='nba');ck('NBA, last night\'s board: not up yet, in the slip words too',o['k'][1]=='old' and has(o,"isn't up yet") and "isn't up yet" in o['e'] and no(o,'No NBA','No games'),o)
  o=see(B,'2026-12-31T13:30:00Z',both=True,shot=SH and SH+'/both_old.png');ck('Both, last night\'s board: neither sport is called off',has(o,"Today's pick isn't up yet","isn't up yet.") and no(o,'No football','No NBA','No games'),o)
  # today's board
  o=see(board(morn,sport([],[],star('2026-12-31')),sport([],[],star('2026-12-31')),S(morn,[TON])),'2026-12-31T15:30:00Z',shot=SH and SH+'/wait.png');ck('on the schedule, not one line yet: waiting on player lines',o['k'][0]=='wait' and has(o,'Waiting on player lines','7:15 PM') and no(o,'No football','No games'),o)
  o=see(board(morn,sport(G,[row('BAL','BAL@CIN',TON,True)],star('2026-12-31',on=True)),sport([],[],star('2026-12-31')),S(morn,[TON])),'2026-12-31T15:30:00Z');ck('only team bets are up: still waiting on player lines',o['k'][0]=='wait',o)
  o=see(board(morn,sport(G,[row('One','BAL@CIN',TON,m='Receptions')],star('2026-12-31',on=True)),sport([],[],star('2026-12-31')),S(morn,[TON])),'2026-12-31T15:30:00Z',shot=SH and SH+'/none.png');ck('lines are up, nothing good enough',o['k'][0]=='none' and has(o,'No pick right now','60% or better','7:15 PM') and no(o,'No football','No games'),o)
  F=board(morn,sport(G,[row('One','BAL@CIN',TON,m='Receptions')],star('2026-12-31',on=True)),sport([],[],star('2026-12-31')),S(morn,[TON]))
  o=see(F,'2027-01-01T01:30:00Z',shot=SH and SH+'/on.png');ck('the game is on',o['k'][0]=='on' and has(o,"Today's game has started") and no(o,'No football today'),o);o=see(F,'2027-01-01T05:00:00Z');ck('and later: should be over',has(o,'should be over'),o)
  o=see(F,'2026-12-31T23:00:00Z',then='2027-01-01T01:16:00Z');ck('a page left open notices the start',o['k'][0]=='on' and has(o,'has started'),o);o=see(F,'2027-01-01T05:50:00Z',then='2027-01-01T06:01:00Z');ck('and midnight Central: a new day waits for its board',o['k'][0]=='old' and has(o,"isn't up yet"),o)
  after=board('2027-01-01T03:10:00Z',sport([],[],star('2026-12-31')),sport([],[],star('2026-12-31')),S('2027-01-01T03:10:00Z',[TON]));o=see(after,'2027-01-01T03:20:00Z');ck('a board made after the start, the game no longer listed: started, not "no football"',o['k'][0]=='on' and no(o,'No football'),o)
  two=board(morn,sport([],[],star('2026-12-31')),sport([gm('CC@DD','2026-12-31T18:00:00Z'),gm('EE@FF','2027-01-01T02:00:00Z')],[row('One','EE@FF','2027-01-01T02:00:00Z')],star('2026-12-31',on=True)),S(morn,[],['2026-12-31T18:00:00Z','2027-01-01T02:00:00Z']));o=see(two,'2026-12-31T20:00:00Z',sp='nba');ck('NBA, one game on, one to come: about the one to come',o['k'][1]=='none' and has(o,'1 NBA game still to come','8:00 PM'),o)
  gone=copy.deepcopy(two);gone[0]['sports']['nba']['rows']=[row('One','CC@DD','2026-12-31T18:00:00Z')];o=see(gone,'2026-12-31T20:00:00Z',sp='nba');ck('NBA, only the game that started had lines: waiting',o['k'][1]=='wait' and "hasn't posted lines" in o['e'],o)
  # really none
  fri='2027-01-01T15:00:00Z';SAT='2027-01-02T21:30:00Z';o=see(board(fri,sport([gm('AA@BB',SAT)],[row('One','AA@BB',SAT,m='Receptions')],star('2027-01-01')),sport([],[],star('2027-01-01')),S(fri,[SAT])),'2027-01-01T15:10:00Z',shot=SH and SH+'/off.png');ck('Friday, fresh board, schedule says no football: says so, and when the next one is',o['k']==['off','off'] and has(o,'No football today','Saturday'),o)
  o=see(board(fri,sport([],[],star('2027-01-01')),sport([],[],star('2027-01-01'))),'2027-01-01T15:10:00Z',sp='nba');ck('no schedule on the board: does not claim there are no games',o['k'][1]=='unsure' and no(o,'No NBA games today'),o)
  x=board(fri,sport([],[],star('2027-01-01')),sport([],[],star('2027-01-01')),S('2026-12-31T15:00:00Z',[],[]));o=see(x,'2027-01-01T15:10:00Z',sp='nba');ck('a schedule from yesterday on a new board: does not claim it either',o['k'][1]=='unsure',o)
  # Both, mixed
  mix=board(morn,sport([],[],star('2026-12-31')),sport([gm('AA@BB','2027-01-01T01:00:00Z')],[row('Some Man','AA@BB','2027-01-01T01:00:00Z')],star('2026-12-31',cur=pick('2027-01-01T01:00:00Z','2026-12-31'),on=True)),S(morn,[TON],['2027-01-01T01:00:00Z']));o=see(mix,'2026-12-31T16:00:00Z',both=True,shot=SH and SH+'/both.png');ck('Both: an NBA pick, football waiting on lines',has(o,'Some Man','football pick is waiting on player lines') and no(o,'No football'),o)
  ck2=board(fri,sport([],[],star('2027-01-01')),sport([gm('AA@BB','2027-01-02T01:00:00Z')],[row('Some Man','AA@BB','2027-01-02T01:00:00Z')],star('2027-01-01',cur=pick('2027-01-02T01:00:00Z','2027-01-01'),on=True)),S(fri,[SAT],['2027-01-02T01:00:00Z']));o=see(ck2,'2027-01-01T16:00:00Z',both=True);ck('Both: an NBA pick, really no football',has(o,'Some Man','No football today.'),o)
  o=see(board(morn,sport([],[],star('2026-12-31')),sport([],[],star('2026-12-31')),S(morn,[],[])),'2026-12-31T16:00:00Z');ck('a football day we know of, missing from the list: waits, does not say there is none',o['k'][0]=='wait' and no(o,'No football'),o)
  # yesterday's pick
  yp=board(late,sport([],[],star('2026-12-30')),sport([],[],star('2026-12-30',cur=pick('2026-12-31T01:00:00Z','2026-12-30'),on=True)),S(late,[TON],[]));o=see(yp,'2026-12-31T13:30:00Z',sp='nba');ck("last night's pick is the last pick in the morning, not today's",has(o,"isn't up yet",'LAST PICK') or has(o,"isn't up yet",'Last pick'),o)
  lt=copy.deepcopy(yp);lt[0]['sports']['nba']['star']['cur']['t0']='2026-12-31T04:00:00Z';o=see(lt,'2026-12-31T06:20:00Z',sp='nba');ck('a late game past midnight: its pick stays while the game is on',has(o,'Some Man','His game is on'),o)
  # the phone's own clock setting
  for tz in('America/New_York','Asia/Tokyo','Pacific/Honolulu'):
    o=see(F,'2026-12-31T15:30:00Z',tz=tz);o2=see(B,'2026-12-31T13:30:00Z',tz=tz);ck('Central days and times on a phone set to '+tz,o['k'][0]=='none' and has(o,'7:15 PM') and o2['k'][0]=='old' and has(o2,'10:40 PM'),(o,o2))
  o=see(F,'2027-01-01T05:30:00Z');ck('11:30 PM Central is still Thursday, though it is Friday in New York',o['k'][0]=='on',o)
  ck('the words under it do not call an easy line good value',"isn't better value by itself" in o['t'] and 'without costing too much' not in o['t']);ck('no page errors, nothing wider than the phone',not o['er'] and o['w']<=390,o)
  b.close()
finally:srv.kill()
print(f'DAY STATUS TESTS {n} failed {bad}');sys.exit(bool(bad))
