"""What the page says when there is no Prop of the day: an old board, lines not up, nothing good enough, games started, or really no games. Made-up boards, a set clock, nothing asked for. python tests/test_podstatus.py [index.html]. ENGINE=webkit or chromium, EXE=path to a browser."""
import os,sys,json,time,subprocess,tempfile,copy
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PASS='made-up-board-only';os.environ.update(PROPLINE_KEY='none',BOARD_PASS=PASS);sys.path.insert(0,HERE)
import common,sched;from playwright.sync_api import sync_playwright
IDX=sys.argv[1] if len(sys.argv)>1 else HERE+'/index.html';bad=n=0
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else str(x)[:700],flush=True)
# the list of games
P=tempfile.mkdtemp()+'/s.json';T0=1798700000;z=lambda t:time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(t));e=lambda i,t,**k:dict(dict(id=i,commence_time=z(t),home_team='A',away_team='B'),**k)
g_=lambda t:dict(t=z(t),n='B at A')
O=sched.keep(P,dict(nfl=[e(1,T0+3600),e(2,T0+90000),e(3,T0+99999,is_outright=True),e(4,T0+30*86400)],nba=[]),T0);ck('games kept, a bet on the season winner is not',set(O['nfl']['g'])=={'1','2'} and O['nba']['g']=={} and O['nfl']['ok'] and O['nba']['ok'],O)
O=sched.keep(P,dict(nfl=[e(2,T0+95000)],nba=[]),T0+7200);ck('a game that started and left the list is remembered, a moved one has its new time',O['nfl']['g']=={'1':g_(T0+3600),'2':g_(T0+95000)},O)
O=sched.keep(P,dict(nfl=[e(9,T0+99999)],nba=[]),T0+7300);ck('a game called off before its start is gone',set(O['nfl']['g'])=={'1','9'},O);O=sched.keep(P,dict(nba=[]),T0+99999);ck('a sport that did not answer stays as it was, with its old time',O['nfl']['at']==T0+7300 and '1' in O['nfl']['g'])
O=sched.keep(P,dict(nfl=[]),T0+4*86400);ck('old games are let go, and an empty list is believed',O['nfl']['g']=={} and O['nfl']['ok']);O=sched.keep(P,dict(nfl=[e(1,T0+4*86400+9000)]),T0+4*86400);O=sched.keep(P,dict(nfl=[]),T0+4*86400+60);ck('an empty list with a game due that day is not believed',O['nfl']['ok'] is False)
for nm,x in(('no id',{'id':None,'commence_time':z(T0+9),'home_team':'A','away_team':'B'}),('a bare number',7),('a time that is not one',e(5,T0,commence_time='soon')),('a team missing',e(5,T0,home_team=None)),('one number, two games',e(1,T0+7200))):
  os.path.exists(P) and os.remove(P);O=sched.keep(P,dict(nfl=[e(1,T0+3600),x]),T0);ck('a list with '+nm+': the good game stays, the list is marked',set(O['nfl']['g'])=={'1'} and O['nfl']['ok'] is False,O)
O=sched.keep(P,dict(nfl=[e(1,T0+3600),e(2,T0+3600,home_team='C'),e(1,T0+3600)]),T0);g=sched.page(O)['nfl'];ck('two games at the same minute are two games, the same one twice is one',len(g['g'])==2 and g['ok'] and [x[0] for x in g['g']]==['1','2'],g)
for t in('broken','[1]','{"nfl":5}','{"nfl":{"g":[1]}}','{"nfl":{"at":1,"g":{"1":"2026"}}}'):open(P,'w').write(t);O=sched.keep(P,dict(nfl=[e(1,T0+9)]),T0);ck('a broken file starts over: '+t,set(O['nfl']['g'])=={'1'});open(P,'w').write(t);sched.page(sched.keep(P,{},T0))
# the page
gm=lambda k,t:dict(k=k,n=k.replace('@',' at '),t=t,x='',w=0,wx=[],inj=[],sc=None)
def row(p,g,t,team=False,m='Points'):a=g.split('@');return dict(g=g,p=p,t=a[0],o=a[1],pos='G',m='Moneyline' if team else m,l=5.5,f=.55,n=6,om=1.,um=1.,lg=[4,7,8,3,9,6,2,7,8,5],sn=[30,31,32],rk=15,av=6,se=[5,10],ha=[2,5],vs=[],hm=0,d=t[:10],v=[4,7,8,3,9,6,2,7,8,5],gi=0,gp=[0,0,'12/27',10,0],vh=[],**(dict(tm=1,say=dict(o='To win',u='')) if team else {}))
star=lambda d,cur=None,last=None,on=False:dict(d=d,on=on,lk=d+'T20:00:00Z',cur=cur,last=last,w=1,k=1,said=60,need=57,back=1.0,past=[])
pick=lambda t0,date,res='':dict(date=date,g='AA@BB',t='AA',o='BB',hm=0,p='Some Man',num='7',m='Points',l=5.5,s='o',x=.9,f=.62,n=6,lg=[7,8,9,6,7],t0=t0,lock=1,was='',res=res)
def sport(G=(),R=(),s=None):return dict(rows=list(R),games=list(G),gl=[[['12/%d'%(10+i),'XX',1] for i in range(10)]],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None,star=s)
def board(at,nfl,nba,sch=None):return dict(lv=dict(nfl={},nba={}),lg=dict(nfl={},nba={}),asof=at,sports=dict(nfl=nfl,nba=nba),**({'sch':sch} if sch is not None else {})),at
ep=lambda s:__import__('calendar').timegm(time.strptime(s,'%Y-%m-%dT%H:%M:%SZ'))
NM={'2027-01-01T01:15:00Z':'BAL at CIN','2026-12-31T18:00:00Z':'CC at DD','2027-01-01T02:00:00Z':'EE at FF','2027-01-01T01:00:00Z':'AA at BB','2027-01-02T21:30:00Z':'AA at BB','2027-01-02T01:00:00Z':'AA at BB'}  # a game: its time, or (time, name)
sc_=lambda at,V:dict(at=ep(at),ok=True,g=[[str(i),*(v if isinstance(v,tuple) else (v,NM[v]))] for i,v in enumerate(V)])
S=lambda at,nfl=(),nba=():dict(nfl=sc_(at,nfl),nba=sc_(at,nba))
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
    if 'right now' in o['t'] or 'No football today' in o['t'] or 'No NBA games today' in o['t'] or "isn't up yet" in o['t']:
      d_=E("new Date().toLocaleDateString('en-US',{timeZone:'America/Chicago',weekday:'long',month:'long',day:'numeric'})");ck('no pick: the card names today, Central time: '+d_,d_ in o['t'],o['t'][:300])
    E("S.pg='slip';draw(1)");o['m']=' '.join(q.inner_text('#bth' if both else '#legs').split())
    c.close();return o
  TON='2027-01-01T01:15:00Z';SH=os.environ.get('SHOTS')  # tonight, Thursday December 31, 7:15 PM Central
  G=[gm('BAL@CIN',TON)];late='2026-12-31T04:40:00Z';morn='2026-12-31T14:56:00Z';has=lambda o,*w:all(x in o['t'] for x in w);no=lambda o,*w:not any(x in o['t']+o['e'] for x in w)
  # what he saw: last night's board, this morning
  B=board(late,sport(G,[row('One','BAL@CIN',TON,m='Receptions')],star('2026-12-30')),sport([],[],star('2026-12-30')),S(late,[TON],['2026-12-31T18:00:00Z']))
  o=see(B,'2026-12-31T13:30:00Z',shot=SH and SH+'/old.png');ck("7:30 AM, last night's board: not up yet, with tonight's game, never 'no football'",o['k'][0]=='old' and has(o,"Today's pick isn't up yet",'Wednesday at 10:40 PM','around 9 AM','It had 1 NFL game down for today','7:15 PM') and no(o,'No football','No games'),o)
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
  # a schedule we can't lean on: the same answer in Prop of the day, the main slip and Both, for both sports
  E0=lambda H:board(morn,sport([],[],star('2026-12-31')),sport([],[],star('2026-12-31')),H);X9='2026-12-31T16:00:00Z';yst='2026-12-30T15:00:00Z';ok_=sc_(morn,[TON]);clean=lambda o:not any(w in (o['t']+o['e']+o['m']) for w in('No football today','No NBA games today','No games','undefined','NaN','Invalid','null'))
  BADS=[('not on the board',None),('from yesterday',S(yst,[],[])),('from yesterday, with a game today',S(yst,[TON],['2027-01-01T01:00:00Z'])),('from tomorrow',S('2027-01-02T15:00:00Z')),('marked as not fully read',{k:dict(sc_(morn,[]),ok=False) for k in('nfl','nba')}),('in the old form',{k:dict(at=ep(morn),t=[]) for k in('nfl','nba')})]+[(n_,{k:v for k in('nfl','nba')}) for n_,v in(('empty',{}),('null',None),('a word','x'),('a number',5),('a list',[]),('no time read',dict(ok=True,g=[])),('a broken time read',dict(ok=True,g=[],at='x')),('games is a word',dict(at=ep(morn),ok=True,g='abc')),('a game with no time',dict(at=ep(morn),ok=True,g=[['1',None,'A at B']])),('a game with a broken time',dict(at=ep(morn),ok=True,g=[['1','soon','A at B']])),('a game with no number',dict(at=ep(morn),ok=True,g=[[None,'2027-01-05T01:00:00Z','A at B']])),('one number twice',dict(at=ep(morn),ok=True,g=[['1','2027-01-05T01:00:00Z','A at B'],['1','2027-01-06T01:00:00Z','A at B']])),('entries that are not games',dict(at=ep(morn),ok=True,g=[5,None])))]
  for n_,H in BADS:
    r=[see(E0(H),X9,sp=sp,both=bo) for sp,bo in(('nfl',False),('nba',False),('nfl',True))];ck('schedule '+n_+': never "no games", the same in all three places, NFL, NBA and Both',all(o['k']==['unsure','unsure'] and clean(o) and 'schedule' in o['e'] and 'schedule' in o['m'] and not o['er'] for o in r) and all('schedule' in o['t'] for o in r),r)
  o=see(E0(S(morn,[],[])),X9,both=True);ck('a schedule read this morning with nothing on it: no games, in all three places','No football today' in o['t'] and 'No football today' in o['m'] and 'No NBA games today' in o['m'],o)
  half=S(morn,[TON],[]);half['nba']=None;o=see(E0(half),X9,both=True);ck('one sport readable, the other not: each says its own',o['k']==['wait','unsure'] and "There's football today" in o['m'] and "couldn't read today's schedule" in o['m'],o)
  o=see(board(morn,sport(G,[row('One','BAL@CIN',TON,m='Receptions')],star('2026-12-31',on=True)),sport([],[],star('2026-12-31')),{'nfl':5}),X9);ck('a broken schedule but the board has the game: goes by the board',o['k'][0]=='none' and has(o,'1 NFL game still to come'),o)
  # two games at the same minute
  P7='2027-01-01T01:00:00Z';same=S(morn,[],[(P7,'AA at BB'),(P7,'CC at DD'),(P7,'EE at FF')])
  o=see(E0(same),X9,sp='nba');ck('three games at 7:00: three games',has(o,'3 NBA games still to come'),o)
  o=see(board(morn,sport([],[],star('2026-12-31')),sport([gm('AA@BB',P7),gm('CC@DD',P7)],[row('One','AA@BB',P7)],star('2026-12-31',on=True)),same),X9,sp='nba');ck('two of them also on the board: still three, none counted twice',has(o,'3 NBA games still to come'),o)
  o=see(board(morn,sport([],[],star('2026-12-31')),sport([gm('AA@BB',P7),gm('CC@DD',P7)],[row('One','AA@BB',P7)],star('2026-12-31',on=True))),X9,sp='nba');ck('and from the board alone: two',has(o,'2 NBA games still to come'),o)
  # yesterday's pick
  yp=board(late,sport([],[],star('2026-12-30')),sport([],[],star('2026-12-30',cur=pick('2026-12-31T01:00:00Z','2026-12-30'),on=True)),S(late,[TON],[]));o=see(yp,'2026-12-31T13:30:00Z',sp='nba');ck("last night's pick is the last pick in the morning, not today's",has(o,"isn't up yet",'LAST PICK') or has(o,"isn't up yet",'Last pick'),o)
  lt=copy.deepcopy(yp);lt[0]['sports']['nba']['star']['cur']['t0']='2026-12-31T04:00:00Z';o=see(lt,'2026-12-31T06:20:00Z',sp='nba');ck('a late game past midnight: its pick stays while the game is on',has(o,'Some Man','His game is on'),o)
  # his number is gone: nothing is added without a yes to the new one
  T7='2027-01-01T01:00:00Z'
  def moved(L,both=False,yes=None,stale=False):
    B=board(morn,sport([],[],star('2026-12-31')),sport([gm('AA@BB',T7)],[dict(row('Some Man','AA@BB',T7),l=l,d='2026-12-31') for l in L],star('2026-12-31',cur=pick(T7,'2026-12-31'),on=True)),S(morn,[],[T7]));json.dump(dict(common.lock(json.dumps(B[0]).encode()),ver='x',at=B[1]),open(root+'/board.json','w'));c=b.new_context(viewport=dict(width=390,height=844),timezone_id='America/Chicago',device_scale_factor=2);q=c.new_page();er=[];q.on('pageerror',lambda e:er.append(str(e)));q.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());q.clock.install(time=X9)
    q.add_init_script(f"localStorage.setItem('propboard-pass','{PASS}');localStorage.setItem('propboard3',{json.dumps(json.dumps(dict(sp='nba',v='picks',sz=3,g={},both=both,side=dict(nfl='b',nba='o'))))});sessionStorage.setItem('pbpg','pd')");q.goto('http://localhost:8979/index.html');q.wait_for_function('!!window.__ev');return q,(lambda x:q.evaluate('c=>window.__ev(c)',x)),er
  for both in(False,True):
    w_=', Both' if both else '';q,E,er=moved([5.5,6.5],both);E("S.pg='pd';draw(1)");M=lambda:E("mine().map(x=>x.d.l)");tx=lambda:' '.join(q.inner_text('#pd').split());q.click('#pd .go_');ck('his number is there: one tap adds it'+w_,M()==[5.5] and '✓ In your picks' in tx(),(M(),tx()));q.click('#pd .go_');ck('and one tap takes it off'+w_,M()==[]);q.context.close()
    q,E,er=moved([6.5,8.5],both);E("S.pg='pd';draw(1)");ck('his number is gone: no add button, it says so'+w_,'5.5 is gone. Use 6.5?' in tx() and 'Those numbers are for 5.5, and that line is gone' in tx() and 'Good price' not in tx() and 'Add to my picks' not in tx() and q.locator('#pd [data-pdt]').count()==0,tx());q.click('#pd [data-pdq]');a=tx();ck('first tap adds nothing and names the new number, its chance and what it needs'+w_,M()==[] and 'This is a different bet: over 6.5, not over 5.5' in a and '55% chance' in a and 'Yes, add over 6.5' in a,(M(),a))
    if SH and not both:q.locator('#pd').screenshot(path=SH+'/changed.png')
    q.click('#pd [data-pdq=\"\"]');ck('no: nothing added'+w_,M()==[] and 'different bet' not in tx());q.click('#pd [data-pdq]');q.click('#pd [data-yes]');ck('yes: exactly that number is added, and the button says which'+w_,M()==[6.5] and '✓ Over 6.5 in your picks' in tx(),(M(),tx()));q.click('#pd [data-pdt]');ck('and it comes off again'+w_,M()==[]);ck('no page errors there'+w_,not er and E('document.documentElement.scrollWidth')<=390,er);q.context.close()
  q,E,er=moved([5.5]);E("S.pg='pd';draw(1)");E("(()=>{const d=DATA.nba.rows[0];delete all[d.id];d.l=6.5;d.id=d.id.replace('5.5','6.5');all[d.id]=d})()");q.click('#pd .go_');ck('the number changed under an open page: the old button adds nothing',E('mine().length')==0,E('S.card'));E("(()=>{const x=document.querySelector('#pd [data-pdq]');const y=document.createElement('button');y.dataset.pdt=DATA.nba.rows[0].id;y.dataset.s='o';document.querySelector('#pd').append(y);y.click()})()");ck('a button without a yes for the new number adds nothing either',E('mine().length')==0);q.context.close()
  # the phone's own clock setting
  for tz in('America/New_York','Asia/Tokyo','Pacific/Honolulu'):
    o=see(F,'2026-12-31T15:30:00Z',tz=tz);o2=see(B,'2026-12-31T13:30:00Z',tz=tz);ck('Central days and times on a phone set to '+tz,o['k'][0]=='none' and has(o,'7:15 PM') and o2['k'][0]=='old' and has(o2,'10:40 PM'),(o,o2))
  o=see(F,'2027-01-01T05:30:00Z');ck('11:30 PM Central is still Thursday, though it is Friday in New York',o['k'][0]=='on',o)
  ck('the words under it do not call an easy line good value',"isn't better value by itself" in o['t'] and 'without costing too much' not in o['t']);ck('no page errors, nothing wider than the phone',not o['er'] and o['w']<=390,o)
  b.close()
finally:srv.kill()
print(f'DAY STATUS TESTS {n} failed {bad}');sys.exit(bool(bad))
