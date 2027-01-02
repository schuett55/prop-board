"""Candidate A: a 4 leg basketball Flex at Underdog starts from 7.2x, from a day set in one place. Nothing else may move. python tests/test_flex4.py. Takes the real functions out of engine.py and index.html; the page's run with node. No keys, no requests."""
import re,os,json,subprocess,sys,itertools,math,copy
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');E=open(R+'/engine.py').read();P=open(R+'/index.html').read();bad=n=0
def ok(t,c,why=''):
  global bad,n;n+=1;bad+=not c;print('ok  ' if c else 'BAD ',t,'' if c else why)
def line(a):i=P.index(a);return P[i:P.index('\n',i)]
JS=line('const APPS=')+'\n'+line('const F4V=')+'\n'+P[P.index('function worth('):P.index('// Slip comparison (look')]+'\n'+re.search(r"const czpay=.*?(?=,PSTOP)",P)[0]+';'
DAY='2027-01-20';ON=dict(v=1,pay=7.2,start=DAY,stop='');OFF='none'
def pages(Q):  # many at once: each app, legs [(sport, multiplier, chance, live?, day)], switch, flex, boost, sport tab, size
  out=[]
  for q in Q:
    L=[dict(s='o',d=dict(id=('live' if v else d)+f'|{s}|{i}',x=x,f=f,**({'gid':'9'} if v else {}))) for i,(s,x,f,v,d) in enumerate(q['legs'])]
    out.append(dict(app=q.get('app','ud'),L=L,B0={} if q.get('sw',ON)==OFF else dict(flex4=q.get('sw',ON)),fx=q.get('fx',1),bo=q.get('bo',0),sp=q.get('sp','nba'),sz=q.get('sz',len(L))))
  js="let AP,FLEX,BASE,S,B0;const mu=(d,s)=>d.x,odds=L=>({p:L.reduce((a,x)=>a*x.d.f,1),hit:false});"+JS+"console.log(JSON.stringify("+json.dumps(out)+".map(q=>{AP=q.app;FLEX=APPS[AP].F;BASE=APPS[AP].B;S={fx:q.fx,sz:q.sz,sp:q.sp};B0=q.B0;return [worth(q.L,q.fx,q.bo),czpay(q.L)]})))"
  return json.loads(subprocess.run(['node','-'],input=js,capture_output=True,text=True,check=True).stdout)
def B(*s,x=1.0,live=False,d=DAY):return [(q,x,.5,live,d) for q in s]
N4=B(*['nba']*4);SC=[('nba',x,.5,False,DAY) for x in(1.04,.91,.95,1.0)];full=lambda legs,**k:round(pages([dict(legs=legs,**k)])[0][0]['full'],6)
def eng(pp=False,start='',stop=''):
  W=dict(PP=pp,BASE={2:3.5,3:6.5,4:12,5:20},re=re);i=E.index('FLEX={3:(3,1)');exec(E[i:E.index('# --- what a slip',i)],W);W['F4V'][1].update(start=start,stop=stop);return W
def sl(r,sp='nba',d=DAY,x=None,**k):return dict(dict(date=d,sport=sp,res='',legs=[dict(r=a,x=b) for a,b in zip(r.split(),x or [1]*9)]),**k)
w='won ';back=lambda W,s:(lambda v:None if v is None else round(v[1],6))(W['flex'](s));G=dict(fb=7.2,fv=1)
# --- the switch
SHIP=re.search(r"F4V=\{1:dict\(pay=7\.2,start='([^']*)',stop='([^']*)'\)\}",E);ok('the file has one switch, with a real start day or none, and no stop day',bool(SHIP) and (SHIP[1]=='' or bool(re.fullmatch(r'20\d\d-\d\d-\d\d',SHIP[1]))) and SHIP[2]=='');print('     start day in the file:',SHIP[1] or 'none')
if SHIP[1]:
  import datetime as dt;dd=lambda n:(dt.date.fromisoformat(SHIP[1])+dt.timedelta(n)).isoformat();W=eng(start=SHIP[1]);a,b=sl(w*4,d=dd(-1)),sl(w*4,d=dd(0));W['stamp4']([a,b]);ok('the day before it: no stamp and 6, page and Record. On it: 7.2, both',('fb' not in a,b.get('fb'),back(W,a),back(W,b))==(True,7.2,12,14.4) and [full(B(*['nba']*4,d=dd(n)),sw=W['flex4_board']()) for n in(-1,0)]==[6,7.2])
W=eng();ok('with no start day the board carries no switch',W['flex4_board']() is None)
q=sl(w*4);W['stamp4']([q]);ok('no start day: nothing is stamped',not {'fb','fv'}&set(q));ok('no start day: the page stays at 6, and the slider too',(lambda r:(r[0]['full'],r[1]))(pages([dict(legs=N4,sw=OFF)])[0])==(6,6))
W=eng(start=DAY);ok('started: the board carries the version, the payout and the days',W['flex4_board']()==ON);ok('started: the PrizePicks run carries none',eng(True,DAY)['flex4_board']() is None)
BADSW=[dict(ON,v=2),dict(ON,pay=9.9),dict(ON,pay='7.2'),dict(ON,start=''),dict(ON,start=None),dict(ON,start='soon'),dict(ON,stop=None),dict(ON,stop='later'),{},None,'yes',7.2,dict(v='__proto__',pay=7.2,start=DAY,stop='')]
ok('a switch this page does not know keeps it at 6',all(r[0]['full']==6 and r[1]==6 for r in pages([dict(legs=N4,sw=s) for s in BADSW])))
# the page and the engine, side by side on every combination
days=['2027-01-18','2027-01-19',DAY,'2027-01-21','2027-01-25','2027-01-26'];C=[(a,b,d,sp,k,app) for a in('',DAY,'2027-01-19') for b in('',DAY,'2027-01-25') for d in days for sp in('nba','nfl') for k in(3,4,5) for app in('ud','pp')]
def both():
  pg=[];en=[]
  for a,b,d,sp,k,app in C:
    W=eng(app=='pp',a,b);s=sl(w*k,sp,d);W['stamp4']([s]);en.append(back(W,s)/2);u=eng(False,a,b)['flex4_board']();pg.append(dict(app=app,sp=sp,legs=B(*[sp]*k,d=d),sw=u if u else OFF))
  return en,[(round(r[0]['full'],6),r[1]) for r in pages(pg)]
en,pg=both();ok(f'page, slider and Record agree on all {len(C)} mixes of start, stop, day, sport, legs and app',all(a==b==c for a,(b,c) in zip(en,pg)),[x for x in zip(C,en,pg) if not x[1]==x[2][0]==x[2][1]][:3]);ok(f'of those, 7.2 on {sum(a==7.2 for a in en)}, each one a 4 leg Underdog basketball slip on a day inside',0<sum(a==7.2 for a in en)==sum(k==4 and sp=='nba' and app=='ud' and a!='' and d>=a and (not b or d<b) for a,b,d,sp,k,app in C))
ok('one leg from the day before the start: 6',full(B('nba','nba','nba')+B('nba',d='2027-01-19'))==6)
# --- the page, switched on
ok('NBA 7.2, Standard 12',(full(N4),full(N4,fx=0))==(7.2,12));ok("the two slips of January 2: 6.47",int(full(SC)*100)==647)
r=pages([dict(legs=SC),dict(legs=SC,sw=OFF)]);ok('one miss as before',r[0][0]['miss']==r[1][0]['miss'] and abs(r[0][0]['miss']-1.4*sum(math.prod(min(1,x) for j,x in enumerate((1.04,.91,.95,1.0)) if j!=i) for i in range(4))/4)<1e-9)
ok('every mix with a football leg: 6',all(x[0]['full']==6 for x in pages([dict(legs=B(*c)) for c in itertools.product(('nba','nfl'),repeat=4) if 'nfl' in c])));ok('Live now: 6',full(B(*['nba']*4,live=True))==6==full(B(*['nba']*3)+B('nba',live=True)))
ok('PrizePicks as before, also with made-up multipliers',[full(B(*['nba']*k),app='pp') for k in(3,4,5)]==[3,6,10] and abs(full(SC,app='pp')-6*1.04*.91*.95)<1e-6)
ok('slider: 12 on Standard, 3.25 and 10 on 3 and 5 legs',[x[1] for x in pages([dict(legs=SC,fx=0),dict(legs=B(*['nba']*3)),dict(legs=B(*['nba']*5))])]==[12,3.25,10])
# --- Record
W=eng(start=DAY);L=[sl(w*4),sl(w*4,d='2027-01-19'),sl(w*4,d='2027-01-02'),sl(w*4,'nfl'),sl(w*3),sl(w*5),sl(w*4,res='won')];W['stamp4'](L);ok('only the new 4 leg basketball slip is stamped, payout and version',[(s.get('fb'),s.get('fv')) for s in L]==[(7.2,1)]+[(None,None)]*6)
a=json.dumps(L);W['stamp4'](L);ok('a second run changes nothing',json.dumps(L)==a);ok('stamped: $2 pays 14.40. No stamp: 12',(back(W,L[0]),back(W,L[1]))==(14.4,12))
ok('one miss: the same with and without a stamp',back(W,sl('lost '+w*3,x=[1,1.2,1,.95],**G))==back(W,sl('lost '+w*3,x=[1,1.2,1,.95]))==round(2*1.4*.95,6))
ODD={'football':sl(w*4,'nfl',**G),'3 legs':sl(w*3,**G),'5 legs':sl(w*5,**G),'9.9':sl(w*4,fb=9.9,fv=1),'no version':sl(w*4,fb=7.2),'no payout':sl(w*4,fv=1),'version 2':sl(w*4,fb=7.2,fv=2),'version as words':sl(w*4,fb=7.2,fv='1'),'version true':sl(w*4,fb=7.2,fv=True),'payout as words':sl(w*4,fb='7.2',fv=1),'NaN':sl(w*4,fb=float('nan'),fv=1),'nothing in it':sl(w*4,fb=None,fv=None),'zero':sl(w*4,fb=0,fv=1),'the day before the start':sl(w*4,d='2027-01-19',**G),'no day':sl(w*4,d='',**G)}
a=json.dumps(ODD)
ok(f'{len(ODD)} odd stamps: each is flagged',all(W['odd4'](s) for s in ODD.values()),[k for k,s in ODD.items() if not W['odd4'](s)]);ok('each is left out of Flex against Standard, not guessed at',all(W['flex'](s) is None for s in ODD.values()));ok('graded or not, a miss or a void, the same',all(W['flex'](dict(s,legs=[dict(l,r='lost' if i==0 else 'void' if i==1 else 'won') for i,l in enumerate(s['legs'])])) is None for s in ODD.values()))
W['stamp4'](list(ODD.values()));ok('and the saved values stay exactly as they were',json.dumps(ODD)==a);ok('a stamp in the PrizePicks record: flagged and left out',eng(True,DAY)['odd4'](sl(w*4,**G))=='PrizePicks' and eng(True,DAY)['flex'](sl(w*4,**G)) is None)
ok('a good stamp is not flagged, and no stamp is not either',(W['odd4'](sl(w*4,**G)),W['odd4'](sl(w*4)),W['odd4'](sl(w*4,'nfl')))==('','',''))
ok('the page says how many were left out',"r.fodd?" in P and "'fodd':sum(bool(odd4(s)) for s in D)" in E)
# --- rollback
S=[sl(w*4),sl('lost '+w*3),sl('void '+w*3),sl(w*4,'nfl'),sl(w*5)];W['stamp4'](S);S=json.loads(json.dumps(S));v0=[back(W,s) for s in S]
Z=eng(start=DAY,stop='2027-01-25');a=json.dumps(S);Z['stamp4'](S);ok('rolled back: stamps kept, nothing flagged, every recorded payout the same',json.dumps(S)==a and [back(Z,s) for s in S]==v0 and not any(Z['odd4'](s) for s in S))
s=sl(w*4,d='2027-01-25');Z['stamp4']([s]);ok('rolled back: new slips at 6, and the page too',back(Z,s)==12 and full(B(*['nba']*4,d='2027-01-25'),sw=Z['flex4_board']())==6)
Y=eng(start=DAY,stop=DAY);t=copy.deepcopy(S);ok('rolled back on the first day itself: saved slips still read the same',[back(Y,s) for s in t]==v0 and not any(Y['odd4'](s) for s in t))
# --- voids and pushes
W=eng(start=DAY)
for v in('void','push'):
  ok(f'5 legs, one {v}: still 6, and 1.4 on a miss (never seen at Underdog)',(back(W,sl(f'{v} '+w*4)),back(W,sl(f'{v} lost '+w*3)))==(12,2.8))
  ok(f'stamped 4 legs, one {v}: a 3 leg Flex as before, two: 3.5',(back(W,sl(f'{v} '+w*3,**G)),back(W,sl(f'{v} lost '+w*2,**G)),back(W,sl(f'{v} {v} '+w*2,**G)))==(6.5,2.18,7))
ok('all void: the stake. Two misses: nothing. Not finished: not counted',(back(W,sl('void '*4,**G)),back(W,sl('lost lost '+w*2,**G)),W['flex'](dict(sl(w*3),legs=sl(w*3)['legs']+[dict(r='',x=1)])))==(2,0,None))
ok('PrizePicks record as before',[back(eng(True,DAY),sl(r)) for r in(w*3,w*4,w*5,'lost '+w*3)]==[6,12,20,3])
print('FLEX 4 TESTS',n,'failed',bad);sys.exit(bool(bad))
