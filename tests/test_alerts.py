"""The words in the alerts, and proof that nothing else about them changed. Fake lists, fake clock, fake phones: nothing is sent or asked for.
python tests/test_alerts.py [folder with the older news.py and live.py]"""
import builtins,os,sys,json,random,importlib.util,datetime as dt,re
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.environ.update(PROPLINE_KEY='none',BOARD_PASS='test-only-words-here',GH_TOKEN='x',PP_PHONES='1');sys.path.insert(0,HERE)
bad=n=0
say=builtins.print;builtins.print=lambda *a,**k:None if a and str(a[0]).startswith('no fresh board') else say(*a,**k)
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else str(x)[:700])
import alerts
SENT=[];ASK=[];NET=[];TAKES=[True];alerts.send=lambda path,title,body,tag='',url='./',ttl=3600,only=None:SENT.append((title,body,tag,url,ttl,sorted(only) if only else only)) or 1
def load(d,m):
  s=importlib.util.spec_from_file_location(m+str(abs(hash(d))),os.path.join(d,m+'.py'));M=importlib.util.module_from_spec(s);s.loader.exec_module(M);return M
def web(req,timeout=0):
  u=getattr(req,'full_url',str(req));ASK.append(u.split('/')[-1]) if 'dispatches' in u else NET.append(u)
  if not TAKES[0] or 'dispatches' not in u:raise OSError
T0=dt.datetime(2026,12,31,22,0,tzinfo=dt.timezone.utc).timestamp();iso=lambda t:dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def prep(M):M.urllib.request.urlopen=web;M.LEFT[0]=4000;return M
N=prep(load(HERE,'news'));DAY=type('D',(dt.datetime,),{'now':classmethod(lambda c,tz=None:dt.datetime.fromtimestamp(T0,tz))});N.datetime=DAY
def person(name,status='Out',off=None,reason=None,typ='Knee',team='Utah Jazz',src='espn'):return dict(player_name=name,team=team,status=status,status_code={'Injured Reserve':'injured_list','Day-To-Day':'day_to_day'}.get(status,status.lower()),official_status=off,official_reason=reason,injury_type=typ,status_since=iso(T0-600),status_source=src,source=src,official_report_at=iso(T0-900) if off else None,official_game_at=iso(T0+3*3600) if off else None)
def rel(name,k=(),pk=(),t=3600*3,g='Jazz at Suns',**q):return dict(n=name,t='UTA',g=g,t0=T0+t,k=list(k),**(dict(pk=list(pk)) if pk else {}),**q)
def board(slip=(),pp=(),at=-1200):
  S=lambda L:dict(sports=dict(nba=dict(games=[],rows=[],rec=dict(slips=[dict(z=3,res='',legs=[[x] for x in L])])),nfl=dict(games=[],rows=[],rec=dict(slips=[]))))
  return dict(S(slip),at=iso(T0+at),asof=iso(T0+at),pp=S(pp))
def news(M,sp,P,R,B,redo=0,want=0):
  SENT.clear();ASK.clear();S=M.fresh();S['rel']={sp+'|'+M.key(r['n']):json.loads(json.dumps(r)) for r in R};S['st'][sp]={};S['redo']=redo;S['want']=want;M.api=lambda *a,**k:dict(players=P);S['src']='league' if hasattr(M,'league') else None;A=M.changes(S,sp,M.reports(sp,S,T0) if hasattr(M,'league') else M.reports(sp),T0);x=M.tell(S,A,T0,B);S['rel']={};S.pop('src');return x,list(SENT),list(ASK),S
one=lambda p,r,B=None,**k:news(N,'nba',[p],[r],B or board(),**k)[1][0]
# words
for a,b in(('Injury/Illness - Left IT Band Soreness','Left IT band soreness'),('Injury/Illness - Right ACL Repair / Surgery','Right ACL repair'),('Injury/Illness - Right MCL Sprain','Right MCL sprain'),('Injury/Illness - Left Knee/ Torn ACL- MCL','Left knee, torn ACL, MCL'),('RIGHT ACL TEAR','Right ACL tear'),('LEFT IT BAND TIGHTNESS','Left IT band tightness'),('Injury/Illness - Left Achilles Tendinitis / Tendinopathy','Left Achilles tendinitis'),('Injury/Illness - Illness','Illness'),('Injury/Illness - Left 5th Metatarsal Fracture (Jones Fracture)','Left 5th metatarsal fracture (Jones fracture)'),('Injury/Illness - L5-S1 Disc Injury','L5-S1 disc injury'),('G League - Two-Way','G League'),('Not With Team','Not with team'),(None,'Knee')):
  g=N.why(dict(official_reason=a,injury_type='Knee'));ck(f'reason: {a} -> {b}',g==b,g)
for a,b in(('Knee - ACL','Knee, ACL'),('Knee - ACL + MCL','Knee, ACL + MCL'),('Shoulder - AC Joint','Shoulder, AC joint'),("Coach's Decision","Coach's decision")):g=N.why(dict(injury_type=a));ck(f'reason: {a} -> {b}',g==b,g)
t,b,*_=one(person('Al Out',off='Out',reason='Injury/Illness - Right ACL Tear'),rel('Al Out'));ck('player and status in the title; matchup, Central time and reason in the text',t=='Al Out: OUT' and b=='Jazz at Suns, 7:00 PM CT. Reason: Right ACL tear. League report, 3:45 PM CT.',(t,b))
t,b,*_=one(person('No Why',typ=None),rel('No Why'));ck('no reason in the list: said so','No reason listed.' in b,b)
for s,want,more in(('Out','OUT',''),('Injured Reserve','OUT','On injured reserve.'),('Questionable','QUESTIONABLE',''),('Doubtful','DOUBTFUL',''),('Suspension','STATUS UNCLEAR','Listed as Suspension.')):
  t,b,*_=news(N,'nfl',[person('Sam Status',s)],[rel('Sam Status',k=['Best 3'])],board())[1][0];ck(f'football, listed {s}: {want}',t=='Sam Status: '+want and more in b,(t,b))
r=rel('Pat Pick',k=['Overs only 3']);p=person('Pat Pick')
b=one(p,r,board(['Pat Pick']))[1];ck('still in the slip, GitHub took the request: "requested"',"He's in our Overs only 3. A fresh board was requested. Check the app" in b,b)
b=one(p,r,board(['Pat Pick']),redo=T0-300)[1];ck('too soon to ask again: does not say requested','request' not in b and 'on the way' not in b and 'Check the app' in b,b)
TAKES[0]=False;b=one(p,r,board(['Pat Pick']))[1];TAKES[0]=True;ck('GitHub said no: does not say requested','request' not in b,b)
b=one(p,r,board(['Other Guy']))[1];ck('gone from the board that is up: says just that, with its time, not "swapped"',"The board that is up, updated 3:40 PM CT, doesn't have him in a slip." in b and 'swap' not in b and 'replace' not in b,b)
SENT.clear();A=dict(r,c='out',y='Knee',key=N.key('Pat Pick'),sp='nba');N.tell(N.fresh(),[A],T0,None);ck('no board could be read: never says he is gone from a slip',"doesn't have him" not in SENT[0][1] and 'Check the app' in SENT[0][1],SENT[0])
x=news(N,'nba',[person('Ann A',reason='Injury/Illness - Left MCL Sprain',off='Out'),person('Bob B',typ='Ankle'),person('Cy C',typ='Illness')],[rel('Ann A'),rel('Bob B'),rel('Cy C',g='Kings at Bulls',t=7200)],board())[1];ck('three at once: one line a game, ESPN named where the league has nothing yet',len(x)==1 and x[0][0]=='3 injury updates' and x[0][1]=='Jazz at Suns, 7:00 PM CT: Ann A (left MCL sprain), Bob B (OUT per ESPN, ankle)\nKings at Bulls, 6:00 PM CT: Cy C (OUT per ESPN, illness)',x)
# numbers and prices
KO=T0+30*60;F=[dict(i='1',p='Lo Man',mk='player_reception_yds',l=20.5,z=28.5,n=4,y=2,g=.3)];SENT.clear();N.lows(N.fresh(),F,T0);ck('a low number: called a lower number, not a good price',SENT[0][0]=='1 lower number on Underdog' and "A lower number isn't always a good price" in SENT[0][1],SENT)
def nfl(rows):return dict(at=iso(T0-300),asof=iso(T0-300),sports=dict(nfl=dict(games=[dict(k='A@B',n='A at B',t=iso(KO),pa=iso(T0-300))],rows=rows,rec=dict(slips=[])),nba=dict(games=[],rows=[],rec=dict(slips=[]))))
lo=dict(p='Lo Man',m='1Q receiving yards',l=5.5,g='A@B',f=.6,om=1.,um=1.,lo=[9.5,2],t='A');uc=dict(p='Cat Cher',m='1Q receptions',l=.5,g='A@B',f=.5,om=1.,um=1.,sm=2,uc=1,t='A');gp=dict(p='Kick Off',m='Rush yards',l=50.5,g='A@B',f=.45,om=.9,um=1.,gdp='u',gdm=1,gds=1,t='A')
for R,want in(([lo],'1 lower number on Underdog'),([uc],'1 early line to review'),([lo,uc],'2 early lines to review')):SENT.clear();N.early(N.fresh(),nfl(R),T0);ck('early lines: '+want,SENT and SENT[0][0]==want and 'ood price for' not in SENT[0][1] and ('good price' not in SENT[0][1] or "isn't always a good price" in SENT[0][1]),SENT)
SENT.clear();N.good(N.fresh(),nfl([gp]),T0);ck('Kickoff picks to review, close to fair, Central time',SENT[0][0]=='Kickoff picks to review' and '1 close to a fair price, 1 held its price: Kick Off under 50.5 rush yards. First game 4:30 PM CT.' in SENT[0][1] and 'ood price' not in SENT[0][0]+SENT[0][1],SENT)
# halftime
def half(M):
  import time;bk=lambda b,**q:dict(key=b,pregame_only=False,markets=[dict(key='player_receptions',outcomes=[dict(name=s,description='Hal Half',point=5.5,price=-120 if s=='Over' else 100,payout_multiplier=1.) for s in('Over','Under')])])
  L={'x':dict(at=iso(time.time()),bookmakers=[bk(b) for b in('underdog','a','b','c')],has={M.key('Hal Half')+'|player_receptions':4},prev=[])};G={'x':dict(s='nfl',id='x',a='AA',h='BB',n='AA at BB',t=0)};st={'x':dict(per='Halftime',a=10,h=20,st='live')};return M.halves(G,st,dict(told=set(),n={},since={}),0,L)
V=load(HERE,'live');h=half(V);ck('halftime: the percentage is called an estimated chance','needs 2 more (estimated chance 52%)' in h[0][1],h);ck('no old wording left',not re.search(r'already swapped|on the way|good price\{|worth a look|that look|looks\{',open(HERE+'/news.py').read()))
# nothing but words changed
if len(sys.argv)>1:
  O=prep(load(sys.argv[1],'news'));O.datetime=DAY;rnd=random.Random(5);D=X=0;kinds=set();ST=['Out','Out','Out','Injured Reserve','Questionable','Doubtful','Day-To-Day','Probable','Available','Suspension',''];OF=[None,None,'Out','Questionable','Probable','Available']
  sig=lambda q:(q[0],[(m[2],m[3],m[4],m[5]) for m in q[1]],q[2],json.dumps(q[3],sort_keys=True))
  for z in range(4000):
    sp='nfl';nm=[f'Man {chr(65+i)}x' for i in range(rnd.randint(1,11))];P=[person(a,rnd.choice(ST),None) for a in nm];[p.update(status_since=rnd.choice([iso(T0-600),iso(T0-40*3600),None])) for p in P]
    R=[rel(a,k=rnd.choice([[],[],['Best 3'],['Best 3','the Hail Mary']]),pk=rnd.choice([[],['Best 4']]),g=rnd.choice(['Jazz at Suns','Kings at Bulls']),**rnd.choice([{},{},dict(po=1)])) for a in nm if rnd.random()<.9];B=rnd.choice([None,board(rnd.sample(nm,len(nm)//2),rnd.sample(nm,len(nm)//2))]);q=dict(redo=rnd.choice([0,T0-300]),want=rnd.choice([0,T0-60]));TAKES[0]=rnd.random()<.8
    a,b=[news(M,sp,json.loads(json.dumps(P)),R,B,**q) for M in(O,N)];X+=len(a[1]);D+=sig(a)!=sig(b);kinds|={m[2][:4] for m in a[1]}
  TAKES[0]=True;ck(f'4,000 made up football news rounds, {X} alerts: same number, order, phones, links, tags, fresh board requests and notes as the live version',D==0 and X>5000,(D,X))
  D=X=0
  for z in range(2000):
    now=T0+rnd.randint(-40,60)*60;R=[dict(rnd.choice([lo,uc,gp]),p=f'P {i}',l=rnd.choice([.5,5.5,20.5]),gds=rnd.randint(0,1),gdm=rnd.randint(0,1)) for i in range(rnd.randint(0,7))];B=nfl(R);age=rnd.choice([300,1700,4000]);B.update(at=iso(now-age),asof=iso(now-age));B['sports']['nfl']['games'][0]['pa']=iso(now-age);G_=[dict(i=str(i),p=f'P {i}',mk='player_rush_yds@h1',l=rnd.choice([10.5,20.5]),z=30.5,n=rnd.randint(1,4),y=1,g=.3) for i in range(rnd.randint(0,5))];E0=rnd.choice([{},dict(low=dict(d='2026-12-31',n=5,sent={}))]);out=[]
    for M in(O,N):
      S={**M.fresh(),**json.loads(json.dumps(E0))};SENT.clear();ASK.clear();c=[M.early(S,B,now),M.good(S,B,now),M.lows(S,G_,now),M.early(S,B,now),M.good(S,B,now),M.checks(S,B,now),M.hourly(S,B,now)];out.append((c,[(m[2],m[3],m[4],m[5]) for m in SENT],list(ASK),json.dumps(S,sort_keys=True)))
    X+=len(out[0][1]);D+=out[0]!=out[1]
  ck(f'2,000 rounds of low lines, early lines, kickoff picks and board requests, {X} alerts: the same',D==0 and X>1500,(D,X))
  a,b=half(load(sys.argv[1],'live')),half(V);ck('halftime: same games and links',[(x[2]) for x in a]==[(x[2]) for x in b])
  src=lambda d,f:open(os.path.join(d,f)).read();cut=lambda s,a,b:s[s.index(a):s.index(b,s.index(a))]
  IJ=('    injlog.keep(S,B,now,RS)  # research notes, after everything that matters\n','  injlog.done(time.time())\n')  # the only lines the injury archive added to the loop
  old,new=src(sys.argv[1],'news.py').replace(",sd=['OUT','']",''),src(HERE,'news.py').replace(",sd=['OUT','']","");ck('the main loop, clocks, limits, inactives, who matters and requests are the same code',all(cut(new,a,b).replace("    A=once(S,A,B,now)\n",'').replace('reports(sp,S,now)','reports(sp)').replace(IJ[0],'').replace(IJ[1],'').replace('R=RS[sp]=','R=').replace('RS={};','')==cut(old,a,b).replace("    A=once(S,A,B,now)\n",'').replace('reports(sp,S,now)','reports(sp)') for a,b in(('def main():',"if __name__"),('def inactives(','def tell('),('def gaps(','def lows('),('def learn(',"KEEP={"))))
ck('nothing was read from the internet',all('api.prop' not in u for u in NET))
print('ALERT TESTS',n,'failed',bad);sys.exit(bool(bad))
