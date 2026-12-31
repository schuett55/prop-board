"""The saved price looks: right, timed, private, and unable to touch the alerts. Made up players, nothing asked for or sent.
python tests/test_quotelog.py ARCHIVEFOLDER [a real saved odds file for size]   (ARCHIVEFOLDER: unseal.py)"""
import base64,copy,glob,io,json,os,sys,time,urllib.error,datetime as dt
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.environ.update(PROPLINE_KEY='none',BOARD_PASS='test-only-words-here',GH_TOKEN='x',INJ_LOG='on',QUOTE_LOG='on',GITHUB_RUN_ID='77');sys.path[:0]=[HERE,sys.argv[1]]
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives import serialization as SR
k=X25519PrivateKey.generate();SEC=base64.b64encode(k.private_bytes(SR.Encoding.Raw,SR.PrivateFormat.Raw,SR.NoEncryption())).decode();os.environ['INJ_PUB']=base64.b64encode(k.public_key().public_bytes(SR.Encoding.Raw,SR.PublicFormat.Raw)).decode()
import hashlib,math,injlog,quotelog as Q,quoteread as QR,unseal
OPEN=unseal.opener(SEC);bad=n=0
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else str(x)[:500])
z=lambda t:dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')
NOW=time.time();S=z(NOW-20);C0=z(NOW-900)
out=lambda side,price,line=4.5,**k:dict(dict(name=side,price=price,point=line,description='Fake One',player_id='nfl:1',player_team='AAA',last_seen_at=S,last_change_at=C0,payout_multiplier=None),**k)
def ev(i=1,mins=60,books=None):return dict(id=i,commence_time=z(NOW+mins*60),away_team='A',home_team='B',bookmakers=books if books is not None else [dict(key='bookone',markets=[dict(key='player_receptions',line_type='main',last_update=S,outcomes=[out('Over',-115),out('Under',-105)])])])
row=lambda o,i=0:dict(zip(Q.FIELDS,o['games'][0]['rows'][i]));L=lambda O:Q.look(O,NOW-1,NOW)
r=row(L([ev()]));ck('both sides on one row, prices as they came, with their times',(r['book'],r['line'],r['over_price'],r['under_price'],r['over_seen'],r['over_changed'],r['over_bad'],r['under_bad'])==('bookone','4.5',-115,-105,S,C0,[],[]),r)
bk=lambda *o,key='bookone',m='player_receptions',**k:[dict(key=key,markets=[dict(dict(key=m,line_type='main',last_update=S,outcomes=list(o)),**k)])]
r=row(L([ev(books=bk(out('Over',150)))]));ck('a missing side stays empty',(r['over_price'],r['under_price'],r['under_seen'])==(150,None,None),r)
o=L([ev(books=bk(out('Over',150,last_seen_at=None),out('Under',-180)))]);ck('a price without a time is marked, no time made up',row(o)['over_seen'] is None and row(o)['over_bad']==['no_time'] and row(o)['under_bad']==[] and o['count']['marked']==1,o)
r=row(L([ev(books=bk(out('Over',-137,payout_multiplier=1.03),out('Under',-137,payout_multiplier='0.970'),key='underdog'))]));ck('a pick em payout stays a payout and never becomes odds',(r['over_price'],r['under_price'],r['over_payout'],r['under_payout'])==(None,None,'1.03','0.97'),r)
r=row(L([ev(books=bk(out('Over',110),out('Over',120),out('Under',-130)))]));ck('two prices for one side at once are marked',r['over_bad']==['twice'] and r['under_bad']==[],r)
r=row(L([ev(books=bk(out('Over',110),out('Under',-130),suspended_at=S))]));ck('a bet that was taken down is marked',r['over_bad']==r['under_bad']==['off'],r)
ck('different numbers are different rows',len(L([ev(books=bk(out('Over',110),out('Under',-130),out('Over',180,5.5)))])['games'][0]['rows'])==2)
ck('two players with one name stay apart',len(L([ev(books=bk(out('Over',110),out('Under',-130,player_id='nfl:2')))])['games'][0]['rows'])==2)
o=L([ev(1,60),ev(2,-1),ev(3,101),ev(4,99.9)]);ck('only games that start in the next 100 minutes',[g['event'] for g in o['games']]==['1','4'],o['games'])
ck('quarters, halves and other bets are left out',L([ev(books=bk(out('Over',110),period='q1')+bk(out('Over',110),m='player_kicking_points'))])['count']['rows']==0)
o=L([ev(books=bk(dict(name='150+ Yards',price=-300,point=None,description='Fake One'),line_type='milestone'))]);ck('bets with only one side by nature are counted, not kept',o['count']['one_sided']==1 and o['count']['rows']==0,o)
ck('a failed answer is written down as failed',L(None)['result']=='failed');ck('an empty one is not a failure',L([])['result']=='no game close')
r=row(L([ev(books=bk(out('Over',1.87),out('Under',50)))]));ck('something that is not American odds is left empty',(r['over_price'],r['under_price'])==(None,None),r)
# what the outside review found, Dec 31, 2026
one=lambda x=None,**k:row(L([ev(books=bk(dict(out('Over',-115),**(x or {})),out('Under',-105),**k))]))
for f in('last_seen_at','last_change_at','book_updated_at'):ck('a time in the future is marked: '+f,'future' in one({f:z(NOW+60)})['over_bad'] and 'future' not in one({f:z(NOW+60)})['under_bad'])
ck('two clocks a few seconds apart are not the future',one(dict(last_seen_at=z(NOW+2)),last_update=z(NOW+2))['over_bad']==[])
ck('a time without a zone, or no time at all',all('no_time' in one(dict(last_seen_at=v))['over_bad'] for v in('2026-12-31T10:00:00','soon',5,None)))
ck('changed after it was last seen',one(dict(last_change_at=z(NOW-5)))['over_bad']==['order'])
for v in(None,float('nan'),float('inf'),-float('inf'),'NaN','abc','',True):
  o=L([ev(books=bk(out('Over',-115,v),out('Under',-105)))]);ck('no usable number, left out and counted: '+repr(v),o['count']['no_number']==1 and all(QR.fin(x[6]) for x in o['games'][0]['rows']) and len(o['games'][0]['rows'])==1,o)
for v in(float('inf'),-float('inf'),float('nan'),None,'-115',True,-115.5,10**400):
  r=one(dict(price=v));ck('odds that are not odds never raise: '+str(v)[:9],r['over_price'] is None and r['over_bad']==['no_price'] and r['under_bad']==[],r)
ck('a payout that is not a number',all(row(L([ev(books=bk(out('Over',-137,payout_multiplier=v),key='underdog'))]))['over_bad']==['no_price'] for v in(float('inf'),float('nan'),None,0,-1,'x')))
ck('one side taken down, the other stands',(lambda r:(r['over_bad'],r['under_bad']))(one(dict(suspended_at=S)))==(['off'],[]))
ck('a side the book stopped sending is marked, the other stands',(lambda r:(r['over_bad'],r['under_bad']))(one(dict(last_seen_at=z(NOW-300))))==(['gone'],[]))
ck('no last update on the bet: nobody can say it was offered','no_time' in one(last_update=None)['over_bad'])
r=one(dict(book_updated_at=z(NOW-60),last_change_at=None));ck("the book's own time is never called a price change",r['over_changed'] is None and r['over_book_time']==z(NOW-60) and r['over_bad']==[],r)
ck('every look can be written as plain JSON',all(json.dumps(L([ev(books=bk(out('Over',v,w,payout_multiplier=v)))]),allow_nan=False) for v in(float('nan'),float('inf')) for w in(4.5,float('nan'))))
FILES={};MODE=['ok']
sha=lambda b:hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
def web(req,timeout=0):
  if MODE[0]=='down':raise OSError('down')
  p=req.full_url.split('/contents/')[1].split('?')[0]
  if req.get_method()=='GET':return io.BytesIO(json.dumps(dict(sha=sha(FILES[p]) if p in FILES else 'other')).encode())
  q=json.loads(req.data);b=base64.b64decode(q['content'])
  if MODE[0]=='taken' or p in FILES:raise urllib.error.HTTPError(p,422,'x',{},None)
  assert q['branch']=='quotes'
  if MODE[0]=='liar':return io.BytesIO(b'{}')  # says yes, does not say what it saved
  FILES[p]=b
  if MODE[0]=='lost':MODE[0]='ok';raise OSError('the answer got lost')
  return io.BytesIO(json.dumps(dict(content=dict(sha=sha(b)))).encode())
injlog.urllib.request.urlopen=web;wait=lambda:Q.T['job'] and Q.T['job'].join(10)
A=[ev()];B=copy.deepcopy(A);Q.saw(A,NOW-1);wait();f=list(FILES)[0];g=OPEN(f,FILES[f]);ck('it lands on its own branch and only the private key opens it',g['games'][0]['rows'][0][0]=='bookone' and b'bookone' not in FILES[f],g);ck('the answer the alerts use is not touched',A==B)
MODE[0]='down';Q.saw([ev()],NOW);wait();Q.saw([ev()],NOW);wait();ck('GitHub down: nothing raised, both looks wait',len(Q.WAIT)==2 and len(FILES)==1,Q.WAIT);MODE[0]='ok';Q.saw([ev()],NOW);wait();ck('back up: all of them are saved, once each',len(FILES)==4 and not Q.WAIT,len(FILES))
MODE[0]='taken';old=dict(FILES);Q.saw([ev()],NOW);wait();ck('a taken name is never written over',FILES==old and Q.N['refused']==1,Q.N);MODE[0]='ok'
k0=len(FILES);a0=Q.N['saved'];MODE[0]='lost';Q.saw([ev()],NOW);wait();Q.saw([ev()],NOW);wait();ck('saved but the answer got lost: found again, one file, counted once',len(FILES)==k0+2 and Q.N['saved']==a0+2 and not Q.WAIT,(len(FILES)-k0,Q.N))
a0=Q.N['saved'];MODE[0]='liar';Q.saw([ev()],NOW);wait();ck('a yes that does not prove the file is there is not a save',Q.N['saved']==a0 and len(Q.WAIT)==1,Q.N);MODE[0]='ok';Q.saw([ev()],NOW);wait();ck('and it is tried again',Q.N['saved']==a0+2 and not Q.WAIT,Q.N)
for junk in ('x',[1],[{}],[dict(commence_time=z(NOW+600),bookmakers=[{}])],{'a':1}):Q.saw(junk,NOW)
wait();ck('a broken answer never reaches the alerts',Q.N['errors']>=3,Q.N);ck('and is written down as a broken look',sum(OPEN(f,b).get('result')=='broken' for f,b in FILES.items())>=3)
c=len(FILES);Q.ON=False;Q.saw([ev()],NOW);ck('switched off, it does nothing',len(FILES)==c);Q.ON=True
MODE[0]='down'
for _ in range(Q.MOST+5):
  with Q.M:pass
  Q.saw([ev()],NOW)
wait();ck('a long outage cannot fill the memory',len(Q.WAIT)<=Q.MOST and Q.N['dropped']+Q.N['refused']>1,(len(Q.WAIT),Q.N));MODE[0]='ok';Q.done()
E=[OPEN(f,b) for f,b in FILES.items()];e=[x for x in E if x['kind']=='end'];ck('the run ends with a count of its looks',len(e)==1 and e[0]['looks']==Q.T['n'],e)
_,rep=QR.read({f:OPEN(f,b) for f,b in FILES.items()});h=rep['holes'][injlog.RUN];ck('every look that was not saved shows as a hole',len(h['missing'])==Q.T['n']-(len(E)-1) and h['missing'] and h['ended'],(Q.T['n'],len(E),len(h['missing'])))
# the door to research
def lk(n,O,got=NOW,run='r1',**k):o=Q.look(O,got-1,got);o.update(run=run,n=n,file=f'{run}-{n}.json');o.update(k);return o
def door(*o):return QR.read({x['file']:x for x in o})
sd,rep=door(lk(1,A));ck('a clean look goes through, both sides',len(sd)==2 and rep['prices']==2 and not rep['refused'],rep)
sd,rep=door(lk(1,A),lk(2,A,NOW+5));ck('the same price in the next look is not a second price',len(sd)==4 and len(QR.prices(sd))==2,rep)
A2=copy.deepcopy(A);A2[0]['bookmakers'][0]['markets'][0]['outcomes'][0].update(price=-125,last_change_at=z(NOW-30));sd,_=door(lk(1,A),lk(2,A2,NOW+5));ck('a changed price is',[e['price'] for e in QR.prices(sd)]==[-115,-105,-125],sd)
A3=copy.deepcopy(A);A3[0]['bookmakers'][0]['markets'][0]['outcomes'][0]['book_updated_at']=z(NOW-2);ck("a new book time alone is not a new price",len(QR.prices(door(lk(1,A),lk(2,A3,NOW+5))[0]))==2)
x=lk(1,A);y=dict(copy.deepcopy(x),file='copy.json');sd,rep=door(x,y);ck('a copied look is refused',len(sd)==2 and rep['refused']=={'file: the same look twice':1},rep)
y=lk(1,A,run='r2');sd,rep=door(x,y);ck('two watchers at one moment count once',len(sd)==2 and rep['refused']=={'side: seen twice at one moment':2},rep)
y=copy.deepcopy(x);y['games'][0]['rows']*=2;ck('a row twice in one look: neither goes through',door(y)[0]==[])
ck('failed and broken looks give nothing and stay holes',all((lambda q:q[0]==[] and q[1]['holes']['r1']['unusable']==[1])(door(lk(1,None,result=w))) for w in('failed','broken')))
sd,rep=QR.read({'r1-1.json':x,'r1-2.json':None,'r1-4.json':lk(4,A,NOW+9)});ck('a file that will not open, and numbers that are missing',len(sd)==4 and rep['refused']=={'file: would not open':1} and rep['holes']['r1']['missing']==[2,3] and not rep['holes']['r1']['ended'],rep)
ck('a file under another name, an old version',QR.read({'z.json':x})[0]==[] and all(door(dict(x,v=v))[0]==[] for v in(1,2,3,None,'4')))
bads=[dict(last_seen_at=z(NOW+60)),dict(last_seen_at=None),dict(price=float('inf')),dict(price=None),dict(suspended_at=S),dict(last_seen_at=z(NOW-300)),dict(point=None),dict(point=float('nan')),dict(last_change_at=z(NOW+60))]
for q in bads:
  O=copy.deepcopy(A);O[0]['bookmakers'][0]['markets'][0]['outcomes'][0].update(q);sd,rep=door(lk(1,O));ck('refused at the door: '+str(q)[:45],[e['side'] for e in sd]==['under'],rep)
y=copy.deepcopy(x);R0=y['games'][0]['rows'][0];R0[Q.FIELDS.index('over_seen')]=z(NOW+60);ck('the door does not trust a missing mark',[e['side'] for e in door(y)[0]]==['under']);ck('writer and door agree on the layout',Q.FIELDS==QR.FIELDS)
# second outside review, Dec 31, 2026
F=Q.FIELDS.index
for v in('4.50',4.5,'4.500','45e-1'):
  y=lk(2,A,NOW+5,run='r1');y['games'][0]['rows'][0][F('line')]=v;sd,rep=door(x,y);ck('one threshold however it is written: '+repr(v),len(sd)==4 and len(QR.prices(sd))==2 and {e['line'] for e in sd}=={'4.5'},rep)
y=copy.deepcopy(x);w=copy.deepcopy(y['games'][0]['rows'][0]);w[F('line')]='4.50';w[F('over_price')]=-130;y['games'][0]['rows'].append(w);ck('4.5 and 4.50 in one look: neither is chosen',door(y)[0]==[] and door(y)[1]['refused']=={'row: twice in one look':2})
ck('the collector writes one way',[row(L([ev(books=bk(out('Over',-115,v),out('Under',-105,v)))]))['line'] for v in(4.5,'4.50',5,'5.0',50,-0.0)]==['4.5','4.5','5','5','50','0'])
ck('4.5 and 4.50 at the collector are one bet',len(L([ev(books=bk(out('Over',-115,4.5),out('Under',-105,'4.50')))])['games'][0]['rows'])==1)
y=lk(1,A,run='r2');y['games'][0]['rows'][0][F('over_price')]=-140
for o in((x,y),(y,x)):
  sd,rep=door(*o);ck('two prices for one moment: neither is used, the other side stays',[e['side'] for e in sd]==['under'] and rep['refused'].get('side: two answers for one moment')==1,rep)
y=lk(1,A,run='r2');y['games'][0]['rows'][0][F('over_bad')]=['off'];ck('one watcher says taken down, the other gives a price: not used',[e['side'] for e in door(x,y)[0]]==['under'])
y=lk(1,A,run='r2');y['games'][0]['rows'][0][F('over_changed')]=z(NOW-400);ck('same price, other change time: not used',[e['side'] for e in door(x,y)[0]]==['under'])
r=row(L(A));ck('the last update is kept',r['over_updated']==S and r['under_updated']==S)
y=copy.deepcopy(x);y['games'][0]['rows'][0][F('over_updated')]=None;ck('no last update: refused',[e['side'] for e in door(y)[0]]==['under'])
y=copy.deepcopy(x);y['games'][0]['rows'][0][F('over_updated')]=z(NOW-5);ck('the door finds a stale side by itself',[e['side'] for e in door(y)[0]]==['under'] and door(y)[1]['refused'].get('side: gone')==1)
# third outside review, Dec 31, 2026
y=copy.deepcopy(x);y['file']='b.json';y['games'][0]['rows'][0][F('over_price')]=-135
for o in((x,y),(y,x)):sd,rep=door(*o);ck('one look number, two contents: nothing from either, and it is a hole',sd==[] and rep['refused']=={'file: one look, two contents':2} and rep['holes']['r1']['unusable']==[1],rep)
y=lk(1,A,run='r2');y['games'][0]['rows'][0][F('player')]='Fake One Jr.';y['games'][0]['rows'][0][F('over_price')]=-135;sd,rep=door(x,y);ck('another spelling of one man does not hide a conflict',[e['side'] for e in sd]==['under'] and sd[0]['names']==['Fake One','Fake One Jr.'],rep)
y=lk(1,A,run='r2');R1=y['games'][0]['rows'][0];R1[F('over_seen')]=R1[F('over_updated')]=z(NOW-600);sd,rep=door(x,y);o_=[e for e in sd if e['side']=='over'];ck('same price, two ages: the older one counts, and it says so',len(o_)==1 and abs(o_[0]['age']-600)<1 and o_[0]['older_of'] and not [e for e in sd if e['side']=='under'][0]['older_of'],sd)
ck('the order of the files changes nothing',json.dumps(QR.read({k:v for k,v in [('r2-1.json',y),('r1-1.json',x)]}),sort_keys=True)==json.dumps(door(x,y),sort_keys=True))
y=lk(1,A,run='r2');y['games'][0]['rows'][0][F('player_id')]='espn:77';ck('one name with two player numbers: nothing of either',door(x,y)[0]==[] and door(y)[0]!=[])
ck('another sport is refused',door(dict(x,sport='nba'))[0]==[])
for f,v in(('market','player_anytime_td'),('market','player_receptions@q1'),('line_type',None),('line_type','milestone'),('player_id',None),('player_id','Fake One'),('player_id','nba:1'),('player_id','')):
  y=copy.deepcopy(x);y['games'][0]['rows'][0][F(f)]=v;ck(f'refused: {f} {v!r}',door(y)[0]==[])
y=copy.deepcopy(x);w=copy.deepcopy(y['games'][0]['rows'][0]);w[F('line_type')]='alternate';w[F('over_price')]=-150;y['games'][0]['rows'].append(w);ck('a main and an alternate bet stay two bets',len(door(y)[0])==4)
y=copy.deepcopy(x);y['games'][0]['rows'][0][F('over_book_time')]='not a time';ck('a broken book time is not the same as none',[e['side'] for e in door(y)[0]]==['under']);ck('the collector marks it too',one(dict(book_updated_at='not a time'))['over_bad']==['no_time'] and one(dict(book_updated_at=None))['over_bad']==[] and any('no_id' in (x[F('over_bad')] or []) for x in L([ev(books=bk(out('Over',-115,player_id=None)))])['games'][0]['rows']))
for f in('over_seen','over_changed','over_updated','over_book_time'):
  y=copy.deepcopy(x);y['games'][0]['rows'][0][F(f)]=z(NOW+2);ck('research takes nothing from later than the look, not by 2 seconds: '+f,[e['side'] for e in door(y)[0]]==['under'])
y=lk(1,A,run='r2');w=copy.deepcopy(y['games'][0]['rows'][0]);w[F('over_price')]=-160;y['games'][0]['rows'].append(w);ck('a bet doubled in one file is not saved by a clean copy in another',door(x,y)[0]==[])
y=lk(1,A,run='r2');[y['games'][0]['rows'][0].__setitem__(F('over_'+f),None) for f in Q.SIDE];ck('one file has no over, the other gives a price for the same moment: not used',[e['side'] for e in door(x,y)[0]]==['under'])
D_=lambda *o:{x_['file']:x_ for x_ in o}
AS=lambda t,*o,**k:sorted((e['side'],e['price']) for e in QR.asof(D_(*o),t,**k)[0])
def later(g_,**ch):  # the same bet in a later look, with something changed on the over
  O=copy.deepcopy(A);[(m_.update(last_update=z(g_-9)),[o_.update(last_seen_at=z(g_-9)) for o_ in m_['outcomes']]) for m_ in O[0]['bookmakers'][0]['markets']];O[0]['bookmakers'][0]['markets'][0]['outcomes'][0].update(ch);return O
T1,T2,T3=NOW+300,NOW+600,NOW+900;both=[('over',-115),('under',-105)];un=[('under',-105)]
ck('at a moment: nothing later, and the last price',AS(NOW+1,lk(1,A),lk(2,later(T1,price=-125,last_change_at=z(T1-30)),T1))==both and AS(T1+1,lk(1,A),lk(2,later(T1,price=-125,last_change_at=z(T1-30)),T1))==[('over',-125),('under',-105)] and AS(NOW-1,lk(1,A))==[])
for nm,ch in(('taken down',dict(suspended_at=z(T1-20))),('no longer sent',dict(last_seen_at=z(T1-300))),('no price',dict(price=None)),('a time from the future',dict(last_change_at=z(T1+99)))):
  ck('an old price does not come back after it was: '+nm,AS(T1+1,lk(1,A),lk(2,later(T1,**ch),T1))==un and AS(T1-1,lk(1,A),lk(2,later(T1,**ch),T1))==both,AS(T1+1,lk(1,A),lk(2,later(T1,**ch),T1)))
O=later(T1);O[0]['bookmakers'][0]['markets'][0]['suspended_at']=z(T1-9);ck('the whole bet taken down',AS(T1+1,lk(1,A),lk(2,O,T1))==[]);ck('taken down and put back: the new price counts',AS(T2+1,lk(1,A),lk(2,O,T1),lk(3,later(T2,price=-120,last_change_at=z(T2-30)),T2))==[('over',-120),('under',-105)])
O=later(T1);O[0]['bookmakers'][0]['markets'][0]['outcomes'].pop(0);ck('one side left out of the next look',AS(T1+1,lk(1,A),lk(2,O,T1))==un)
O=later(T1);O[0]['bookmakers']=[dict(key='booktwo',markets=O[0]['bookmakers'][0]['markets'])];ck('the book left out of the next look: its price is gone, the other book stands',{e['book'] for e in QR.asof(D_(lk(1,A),lk(2,O,T1)),T1+1)[0]}=={'booktwo'})
O=later(T1);[o_.update(point=5.5) for o_ in O[0]['bookmakers'][0]['markets'][0]['outcomes']];ck('the number moved: the old number is gone',{e['line'] for e in QR.asof(D_(lk(1,A),lk(2,O,T1)),T1+1)[0]}=={'5.5'})
y1=lk(2,later(T1),T1,run='r2');y1['games'][0]['rows'][0][F('over_price')]=-160;ck('two answers that disagree later on: the older one does not come back',AS(T1+1,lk(1,A),lk(2,later(T1),T1),y1)==un)
O2=[dict(ev(2),commence_time=z(NOW+3600))];ck('the game itself left out of the next look',AS(T1+1,lk(1,A),lk(2,[dict(copy.deepcopy(later(T1)[0]),id=2)],T1))==both and {e['event'] for e in QR.asof(D_(lk(1,A),lk(2,[dict(copy.deepcopy(later(T1)[0]),id=2)],T1)),T1+1)[0]}=={'2'})
ck('a failed look says nothing, and a last look that is too old says nothing',AS(T1+1,lk(1,A),lk(2,None,T1))==both and AS(NOW+601,lk(1,A))==[] and AS(NOW+599,lk(1,A))==both and AS(NOW+601,lk(1,A),most=700)==both)
ck('nothing at or after kickoff',AS(NOW+3601,lk(1,A),most=9999)==[] and AS(NOW+3599,lk(1,A),most=9999)==both)
O=later(T1);O[0]['commence_time']=z(NOW+400);ck('kickoff moved up: the earlier time counts',AS(NOW+401,lk(1,A),lk(2,O,T1))==[])
import random;rn=random.Random(8);wr=0
for _ in range(400):  # against a plain replay: walk the looks in order and keep only what the last one offers
  L_=[];now_={}
  for q in range(rn.randint(1,6)):
    g_=NOW+q*300;O=later(g_);st=rn.choice(('ok','off','gone','drop','price'));b_=O[0]['bookmakers'][0]['markets'][0];p_=rn.choice((-110,-120,-130))
    if st=='off':b_['outcomes'][0]['suspended_at']=z(g_-5)
    if st=='gone':b_['outcomes'][0]['last_seen_at']=z(g_-400)
    if st=='drop':b_['outcomes'].pop(0)
    if st=='price':b_['outcomes'][0].update(price=p_,last_change_at=z(g_-30))
    L_.append(lk(q+1,O,g_));now_[g_]=None if st in('off','gone','drop') else p_ if st=='price' else -115
  c_=NOW+rn.uniform(0,1700);w_=max((t for t in now_ if t<=c_),default=None);want=[] if w_ is None or c_-w_>600 else ([('over',now_[w_])] if now_[w_] else [])+un
  wr+=AS(c_,*L_)!=want
ck('400 random days against a plain replay: the same every time',wr==0,wr)
K=NOW+99*60
def day_(skip=(),bad_=()):
  L_=[]
  for j in range(20):
    if j in skip:continue
    g_=NOW+j*300;O=[ev(1)];O[0]['commence_time']=z(K);[[o_.update(last_seen_at=z(g_-9),last_change_at=z(g_-99)) for o_ in m_['outcomes']] or m_.update(last_update=z(g_-9)) for b_ in O[0]['bookmakers'] for m_ in b_['markets']];L_.append(lk(j+1,O if j not in bad_ else None,g_))
  return {o_['file']:o_ for o_ in L_}
c=QR.coverage(day_(),{'1':K});ck('a full watch: 20 looks, no hole',c['1']['looks']==20 and c['1']['complete'],c)
c=QR.coverage(day_(skip=(7,8,9)),{'1':K});ck('three looks that never happened are a hole, though no number is missing on file',c['1']['holes']==[(69.0,49.0)] and not c['1']['complete'],c);c=QR.coverage(day_(bad_=(3,)),{'1':K});ck('a failed answer is a hole',len(c['1']['holes'])==1,c)
c=QR.coverage(day_(skip=(18,19)),{'1':K,'2':K});ck('stopped before kickoff, and a game nobody ever saw',not c['1']['complete'] and c['1']['last_look_minutes_before']==14.0 and c['2']['looks']==0 and c['2']['looks_without_this_game']==18,c)
e=door(x)[0][0];ck('both ages come out',abs(e['age']-20)<.2 and abs(e['update_age']-20)<.2,e)
import random;rnd=random.Random(5);JUNK=[None,[],{},'x',5,float('nan'),float('inf'),True,[[]],{'a':1},'',-1,10**400,b'x','2026-13-45T00:00:00Z','0001-01-01T00:00:00+14:00'];hit=0;less=0
def poke(o,depth=0):  # break one thing anywhere
  if isinstance(o,dict) and o and (depth<1 or rnd.random()<.8):k=rnd.choice(list(o));o[k]=rnd.choice(JUNK) if rnd.random()<.25 else poke(o[k],depth+1);return o
  if isinstance(o,list) and o and (depth<1 or rnd.random()<.9):i=rnd.randrange(len(o));o[i]=rnd.choice(JUNK) if rnd.random()<.25 else poke(o[i],depth+1);return o
  return rnd.choice(JUNK)
full={json.dumps({k:v for k,v in e.items()},sort_keys=True) for e in door(x)[0]};wrong=0
for _ in range(20000):
  y=poke(copy.deepcopy(x))
  try:sd,rep=QR.read({'r1-1.json':y});json.dumps(rep)
  except Exception as e:hit+=1;last_=(repr(e),str(y)[:300]);continue
  for e in sd:wrong+=not(QR.fin(e['line']) and (e['price'] is None or type(e['price']) is int) and e['age']>=-5 and e['update_age']>=-5 and e['mins']>0)
ck('20,000 broken looks: never an error',hit==0,hit and last_);ck('and nothing unusable gets through',wrong==0,wrong)
for y in(dict(x,games=None),dict(x,games=[None]),dict(x,games=[dict(x['games'][0],rows=[None,5,[1],'x',{}])]),dict(x,games=[dict(x['games'][0],event=None)]),dict(x,games=x['games']*2)):ck('a broken part is refused and counted',door(y)[0]==[] and door(y)[1]['refused'],door(y)[1])
ck('junk instead of a look, a broken end',QR.read({'a':5,'b':[],'c':'x',7:None})[0]==[] and all(door(dict(v=4,sport='nfl',kind='end',file='e',run='r1',looks=v))[1]['refused'] for v in(None,'5',-1,float('nan'))))
y=lk(1,A);y['games'][0]['kickoff']=z(NOW-1);ck('a game that had started is refused',door(y)[0]==[])
src=open(HERE+'/quotelog.py').read();ck('it has no way to ask PropLine',"api(" not in src and 'prop-line' not in src);news=open(HERE+'/news.py').read();ck('the price check is still one request',news.count("api('/sports/football_nfl/odds'")==1)
if len(sys.argv)>2:
  D=[json.load(open(x)) for x in sorted(glob.glob(sys.argv[2]))];D=[d for d in D if d.get('sport_key')=='football_nfl']
  for q,d in enumerate(D):d['commence_time']=z(NOW+3600)
  for many in(1,min(9,len(D))):
    t=time.time();got=max(QR.ts(m['last_update']) for d in D for b in d['bookmakers'] for m in b['markets'])+1;[d.update(commence_time=z(got+3600)) for d in D];o=Q.look(D[:many],got-1,got);o['file']='x';b=injlog.shut(o);print('SIZE',many,'games at once:',o['count'],'| locked file',round(len(b)/1024),'KB | made in',round(time.time()-t,2),'s');o.update(run='r',n=1);print('DOOR',QR.read({'x':o})[1])
print(f'{n-bad} of {n} right');sys.exit(bool(bad))
