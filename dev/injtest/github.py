"""One real round trip through GitHub with made up players, on a test branch. No injury or odds request."""
import os,sys,time,json,base64,datetime as dt
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives import serialization as SR
k=X25519PrivateKey.generate();SEC=base64.b64encode(k.private_bytes(SR.Encoding.Raw,SR.PrivateFormat.Raw,SR.NoEncryption())).decode();os.environ['INJ_PUB']=base64.b64encode(k.public_key().public_bytes(SR.Encoding.Raw,SR.PublicFormat.Raw)).decode()  # thrown away after this run
sys.path[:0]=[os.getcwd(),os.path.dirname(os.path.abspath(__file__))];import injlog as J,common,collect,pregame,unseal,urllib.error
OPEN=unseal.opener(SEC)
assert J.BRANCH=='injuries-test' and common.KEY=='none'
now=time.time();iso=lambda t:dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ');tip=now+7200
B=dict(at=iso(now-60),sports={s:dict(games=[dict(k='UTA@PHX',n='Jazz at Suns',t=iso(tip))]) for s in('nba','nfl')});P=lambda s:dict(players=[dict(player_name='Test Person',team='Utah Jazz',status=s,status_source='espn',status_since=iso(now-9000),source_updated_at=iso(now-9000))]);S=dict(rel={})
for s in('Questionable',None,'Out'):
  J.saw('nba',P(s) if s else None,time.time());J.keep(S,B,time.time());J.T['job'].join();time.sleep(1.1)
T=json.loads(collect.get(f'https://api.github.com/repos/{collect.SRC}/git/trees/{collect.BR}?recursive=1'));mine=[x['path'] for x in T['tree'] if J.RUN in x['path']]
raw=collect.get(f'https://api.github.com/repos/{collect.SRC}/contents/{mine[0]}?ref={collect.BR}');b=base64.b64decode(json.loads(raw)['content'])
w=dict(o=dict(file=mine[0]),b=b,no=0);n=dict(J.N);same=J.push(w) and J.N['already']==n['already']+1  # the very same file again: GitHub refuses, we look, it is ours
w=dict(o=dict(file=mine[0]),b=b+b' ',no=0);other=J.push(w) is False and w['o']['file']!=mine[0]  # other bytes under a taken name
gone_=J.there('2020/01/01/nothing.json',b)=='none';ok=same and other and gone_;print('IT same file again proven ours:',same,'| other file under that name refused and renamed:',other,'| a file that is not there is seen as not there:',gone_)
J.done(time.time());print('IT files of this run',len(mine),'| ok:',ok)
def MINE():  # only this run's files, older ones have older locks
  g=collect.get
  def h(u):
    b=g(u)
    if 'git/trees' in u:t=json.loads(b);t['tree']=[x for x in t['tree'] if J.RUN in x['path']];return json.dumps(t).encode()
    return b
  return collect.main(h,OPEN)
for _ in range(5):
  time.sleep(5)
  if MINE()[2]==0:break
print('IT second copy adds',MINE()[0]);L=pregame.folder(collect.OUT,OPEN);g=[x for x in L.tips][-1];a=L.at(g,'testperson','UTA',time.time());b=L.at(g,'testperson','UTA',now+1.5);print('IT reads back',a['state'],a.get('word'),'| earlier it said',b.get('word'),'| missed looks counted',b['missed'])
print('IT RESULT','PASS' if ok and a.get('word')=='out' and len(mine)==4 else 'FAIL')
