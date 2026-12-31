"""The saved price looks: right, timed, private, and unable to touch the alerts. Made up players, nothing asked for or sent.
python tests/test_quotelog.py ARCHIVEFOLDER [a real saved odds file for size]   (ARCHIVEFOLDER: unseal.py)"""
import base64,copy,glob,io,json,os,sys,time,urllib.error,datetime as dt
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.environ.update(PROPLINE_KEY='none',BOARD_PASS='test-only-words-here',GH_TOKEN='x',INJ_LOG='on',QUOTE_LOG='on',GITHUB_RUN_ID='77');sys.path[:0]=[HERE,sys.argv[1]]
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives import serialization as SR
k=X25519PrivateKey.generate();SEC=base64.b64encode(k.private_bytes(SR.Encoding.Raw,SR.PrivateFormat.Raw,SR.NoEncryption())).decode();os.environ['INJ_PUB']=base64.b64encode(k.public_key().public_bytes(SR.Encoding.Raw,SR.PublicFormat.Raw)).decode()
import injlog,quotelog as Q,unseal
OPEN=unseal.opener(SEC);bad=n=0
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else str(x)[:500])
z=lambda t:dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')
NOW=time.time();S='2027-01-01T00:00:00Z'
out=lambda side,price,line=4.5,**k:dict(dict(name=side,price=price,point=line,description='Fake One',player_id='nfl:1',player_team='AAA',last_seen_at=S,last_change_at=S,payout_multiplier=None),**k)
def ev(i=1,mins=60,books=None):return dict(id=i,commence_time=z(NOW+mins*60),away_team='A',home_team='B',bookmakers=books if books is not None else [dict(key='bookone',markets=[dict(key='player_receptions',line_type='main',outcomes=[out('Over',-115),out('Under',-105)])])])
row=lambda o,i=0:dict(zip(Q.FIELDS,o['games'][0]['rows'][i]));L=lambda O:Q.look(O,NOW-1,NOW)
r=row(L([ev()]));ck('both sides on one row, prices as they came, with their times',(r['book'],r['line'],r['over'],r['under'],r['over_seen'],r['off'])==('bookone','4.5',-115,-105,S,0),r)
bk=lambda *o,key='bookone',m='player_receptions',**k:[dict(key=key,markets=[dict(dict(key=m,line_type='main',outcomes=list(o)),**k)])]
r=row(L([ev(books=bk(out('Over',150)))]));ck('a missing side stays empty',(r['over'],r['under'],r['under_seen'])==(150,None,None),r)
o=L([ev(books=bk(out('Over',150,last_seen_at=None),out('Under',-180)))]);ck('a price without a time is kept and counted, no time made up',row(o)['over_seen'] is None and o['count']['no_time']==1,o)
r=row(L([ev(books=bk(out('Over',-137,payout_multiplier=1.03),out('Under',-137,payout_multiplier='0.970'),key='underdog'))]));ck('a pick em payout stays a payout and never becomes odds',(r['over'],r['under'],r['over_payout'],r['under_payout'])==(None,None,'1.03','0.970'),r)
r=row(L([ev(books=bk(out('Over',110),out('Over',120),out('Under',-130)))]));ck('two prices for one side at once are marked',r['off']==2,r)
r=row(L([ev(books=bk(out('Over',110),out('Under',-130),suspended_at=S))]));ck('a bet that was taken down is marked',r['off']==1,r)
ck('different numbers are different rows',len(L([ev(books=bk(out('Over',110),out('Under',-130),out('Over',180,5.5)))])['games'][0]['rows'])==2)
ck('two players with one name stay apart',len(L([ev(books=bk(out('Over',110),out('Under',-130,player_id='nfl:2')))])['games'][0]['rows'])==2)
o=L([ev(1,60),ev(2,-1),ev(3,101),ev(4,99.9)]);ck('only games that start in the next 100 minutes',[g['event'] for g in o['games']]==['1','4'],o['games'])
ck('quarters, halves and other bets are left out',L([ev(books=bk(out('Over',110),period='q1')+bk(out('Over',110),m='player_kicking_points'))])['count']['rows']==0)
o=L([ev(books=bk(dict(name='150+ Yards',price=-300,point=None,description='Fake One'),line_type='milestone'))]);ck('bets with only one side by nature are counted, not kept',o['count']['one_sided']==1 and o['count']['rows']==0,o)
ck('a failed answer is written down as failed',L(None)['result']=='failed');ck('an empty one is not a failure',L([])['result']=='no game close')
r=row(L([ev(books=bk(out('Over',1.87),out('Under',50)))]));ck('something that is not American odds is left empty',(r['over'],r['under'])==(None,None),r)
FILES={};MODE=['ok']
def web(req,timeout=0):
  if MODE[0]=='down':raise OSError('down')
  p=req.full_url.split('/contents/')[1];q=json.loads(req.data)
  if MODE[0]=='taken' or p in FILES:raise urllib.error.HTTPError(p,422,'x',{},None)
  assert q['branch']=='quotes';FILES[p]=base64.b64decode(q['content']);return io.BytesIO(b'{}')
injlog.urllib.request.urlopen=web;wait=lambda:Q.T['job'] and Q.T['job'].join(10)
A=[ev()];B=copy.deepcopy(A);Q.saw(A,NOW-1);wait();f=list(FILES)[0];g=OPEN(f,FILES[f]);ck('it lands on its own branch and only the private key opens it',g['games'][0]['rows'][0][0]=='bookone' and b'bookone' not in FILES[f],g);ck('the answer the alerts use is not touched',A==B)
MODE[0]='down';Q.saw([ev()],NOW);wait();Q.saw([ev()],NOW);wait();ck('GitHub down: nothing raised, both looks wait',len(Q.WAIT)==2 and len(FILES)==1,Q.WAIT);MODE[0]='ok';Q.saw([ev()],NOW);wait();ck('back up: all of them are saved, once each',len(FILES)==4 and not Q.WAIT,len(FILES))
MODE[0]='taken';old=dict(FILES);Q.saw([ev()],NOW);wait();ck('a taken name is never written over',FILES==old and Q.N['refused']==1,Q.N);MODE[0]='ok'
for junk in ('x',[1],[{}],[dict(commence_time=z(NOW+600),bookmakers=[{}])],{'a':1}):Q.saw(junk,NOW)
wait();ck('a broken answer never reaches the alerts',Q.N['errors']>=3,Q.N)
c=len(FILES);Q.ON=False;Q.saw([ev()],NOW);ck('switched off, it does nothing',len(FILES)==c);Q.ON=True
MODE[0]='down'
for _ in range(Q.MOST+5):
  with Q.M:pass
  Q.saw([ev()],NOW)
wait();ck('a long outage cannot fill the memory',len(Q.WAIT)<=Q.MOST and Q.N['dropped']+Q.N['refused']>1,(len(Q.WAIT),Q.N));MODE[0]='ok';Q.done()
src=open(HERE+'/quotelog.py').read();ck('it has no way to ask PropLine',"api(" not in src and 'prop-line' not in src);news=open(HERE+'/news.py').read();ck('the price check is still one request',news.count("api('/sports/football_nfl/odds'")==1)
if len(sys.argv)>2:
  D=[json.load(open(x)) for x in sorted(glob.glob(sys.argv[2]))];D=[d for d in D if d.get('sport_key')=='football_nfl']
  for q,d in enumerate(D):d['commence_time']=z(NOW+3600)
  for many in(1,min(9,len(D))):
    t=time.time();o=L(D[:many]);o['file']='x';b=injlog.shut(o);print('SIZE',many,'games at once:',o['count'],'| locked file',round(len(b)/1024),'KB | made in',round(time.time()-t,2),'s')
print(f'{n-bad} of {n} right');sys.exit(bool(bad))
