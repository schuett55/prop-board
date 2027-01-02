"""Candidate A: a 4 leg basketball Flex at Underdog starts from 7.2x. Nothing else may move. python tests/test_flex4.py. Reads engine.py and index.html, runs the page's own worth(), czpay() and nba4() with node. No keys, no requests."""
import re,os,json,subprocess,sys,itertools
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');E=open(R+'/engine.py').read();P=open(R+'/index.html').read();bad=n=0
def ok(t,c,why=''):
  global bad,n;n+=1;bad+=not c;print('ok  ' if c else 'BAD ',t,'' if c else why)
# --- the page
def line(a):i=P.index(a);return P[i:P.index('\n',i)]
APPS=line('const APPS=');F4=line('const FLEX4=');W=P[P.index('function worth('):P.index('// Slip comparison (look')];CZ=re.search(r"const czpay=.*?(?=,PSTOP)",P)[0]
def page(app,legs,fx=1,bo=0,sp='nba',sz=None):  # legs: (sport, multiplier, chance, live?)
  L=[dict(s='o',d=dict(id=('live' if v else '2027-01-02')+f'|{s}|{i}',x=x,f=f,**({'gid':'9'} if v else {}))) for i,(s,x,f,v) in enumerate(legs)]
  js=f"{APPS};let AP='{app}',FLEX=APPS[AP].F,BASE=APPS[AP].B,S={{fx:{fx},sz:{sz or len(L)},sp:'{sp}'}};const mu=(d,s)=>d.x,odds=L=>({{p:L.reduce((a,x)=>a*x.d.f,1),hit:false}});{F4};{W};{CZ};console.log(JSON.stringify([worth({json.dumps(L)},{fx},{bo}),czpay()]))"
  return json.loads(subprocess.check_output(['node','-e',js]))
B=lambda *s,x=1.0,f=.5,live=False:[(q,x,f,live) for q in s]
full=lambda *a,**k:round(page(*a,**k)[0]['full'],6)
ok('NBA, 4 legs at 1.00: 7.2',full('ud',B(*['nba']*4))==7.2)
scr=[('nba',x,.5,False) for x in(1.04,.91,.95,1.0)];ok("NBA, this morning's two slips: 6.47",int(page('ud',scr)[0]['full']*100)==647)
ok('NBA, Standard still 12',full('ud',B(*['nba']*4),fx=0)==12)
for k,v,m in((3,3.25,1.09),(5,10,2.5)):r=page('ud',B(*['nba']*k))[0];ok(f'NBA, {k} legs as before',(r['full'],round(r['miss'],6))==(v,m))
r=page('ud',scr)[0];ok('NBA, one miss as before: legs over 1x add nothing',abs(r['miss']-1.4*sum(__import__('math').prod(min(1,x) for j,x in enumerate((1.04,.91,.95,1.0)) if j!=i) for i in range(4))/4)<1e-9,r)
ok('NFL, 4 legs: 6',full('ud',B(*['nfl']*4),sp='nfl')==6)
ok('every mix with a football leg: 6',all(full('ud',B(*c))==6 for c in itertools.product(('nba','nfl'),repeat=4) if 'nfl' in c))
ok('Live now: 6',full('ud',B(*['nba']*4,live=True))==6 and full('ud',B('nba','nba','nba')+B('nba',live=True))==6)
ok('PrizePicks: 6, 3 and 10, and 1.5 on a miss',[full('pp',B(*['nba']*k)) for k in(3,4,5)]==[3,6,10] and page('pp',B(*['nba']*4))[0]['miss']==1.5)
ok('PrizePicks with made-up multipliers: as before',abs(full('pp',scr)-6*1.04*.91*.95)<1e-6)
ok('Customize payout slider: 7.2 on NBA',page('ud',scr)[1]==7.2);ok('Customize: 6 on football, 6 on PrizePicks, 12 on Standard, 3.25 and 10 elsewhere',[page('ud',B(*['nfl']*4),sp='nfl')[1],page('pp',scr)[1],page('ud',scr,fx=0)[1],page('ud',scr,sz=3)[1],page('ud',scr,sz=5)[1]]==[6,6,12,3.25,10])
# --- the engine
def eng(PP):
  N=dict(PP=PP,BASE={2:3.5,3:6.5,4:12,5:20});i=E.index('FLEX={3:(3,1)');exec(E[i:E.index('# --- what a slip',i)],N);return N
def s(r,sp='nba',d='2027-01-20',x=None,**k):return dict(date=d,sport=sp,res='',legs=[dict(r=a,x=b) for a,b in zip(r.split(),x or [1]*9)],**k)
N=eng(0);fl=N['flex'];st=N['stamp4'];w='won ';ok('not released: no date in the file, nothing stamped',N['FLEX4_DAY']=='' and (lambda q:(st(q),'fb' not in q[0])[1])([s(w*4)]))
def stamped(q,day='2027-01-20',pp=0):st([q],day,pp);return q.get('fb')
ok('released: a new NBA slip is stamped 7.2',stamped(s(w*4))==7.2);ok('a slip from before that day never is',stamped(s(w*4,d='2027-01-19')) is None and stamped(s(w*4,d='2027-01-02')) is None)
ok('football, 3 legs, 5 legs, PrizePicks: never',[stamped(s(w*4,'nfl')),stamped(s(w*3)),stamped(s(w*5)),stamped(s(w*4),pp=1)]==[None]*4);ok('a graded slip: never',stamped(dict(s(w*4),res='won')) is None)
q=dict(s(w*4),fb=9.9);st([q],'2027-01-20',0);ok('a stamp is never changed later',q['fb']==9.9)
back=lambda q:round(fl(q)[1],6)
ok('stamped, all hit: $2 pays 14.40',back(s(w*4,fb=7.2))==14.4);ok('no stamp: $2 pays 12, as Record showed it',back(s(w*4))==12)
ok('stamped, one miss: as before',back(s('lost '+w*3,fb=7.2,x=[1,1.2,1,.95]))==round(2*1.4*.95,6)==back(s('lost '+w*3,x=[1,1.2,1,.95])))
for v in('void','push'):
  ok(f'5 legs, one {v}, rest hit: still the 6 it was (never seen at Underdog)',back(s(f'{v} '+w*4))==12);ok(f'5 legs, one {v}, one miss: 1.4, as before',back(s(f'{v} lost '+w*3))==2.8)
  ok(f'stamped 4 legs, one {v}: a 3 leg Flex, 3.25 and 1.09, as before',(back(s(f'{v} '+w*3,fb=7.2)),back(s(f'{v} lost '+w*2,fb=7.2)))==(6.5,2.18));ok(f'4 legs, two {v}s: 3.5, as before',back(s(f'{v} {v} '+w*2,fb=7.2))==7)
ok('all void: the stake back',back(s('void '*4,fb=7.2))==2);ok('two misses: nothing',back(s('lost lost '+w*2,fb=7.2))==0);ok('not finished: nothing counted',fl(dict(s(w*3),legs=s(w*3)['legs']+[dict(r='',x=1)])) is None)
g=eng(1)['flex'];ok('PrizePicks record as before',[round(g(s(r))[1],6) for r in(w*3,w*4,w*5,'lost '+w*3)]==[6,12,20,3])
print('FLEX 4 TESTS',n,'failed',bad);sys.exit(bool(bad))
