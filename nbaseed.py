"""Fills this season once: every finished game on the approved schedule list, into the locked staging checkpoint. By hand. Counts only in the log.
python nbaseed.py LEFT     LEFT: what PropLine said was left today, read from the last board's log a few minutes before
Order: box scores, then one lineup list a day, then the player list. One go a game. What does not fit is held back with its reason."""
import base64,collections,hashlib,json,os,subprocess,sys,time
import nbabox as N
from nbameter import Meter,Stop,CAP
from nbastore import Store,Bad
SHA='ee1ef447f6d83702dd3f5b3677fa7895fe56813b2f3a9af1947093201bc2bbfe';EVERY=50
def plan():
  b=open('nbaseed_games.json','rb').read()
  if hashlib.sha256(b).hexdigest()!=SHA:sys.exit('SEED the schedule list is not the approved one')
  return json.loads(b)
def fill(S,W,ask,save,now):
  C=collections.Counter();n=0
  def mark():
    S['spent']=ask.spent+2*EVERY+4;S['clean']=0;save(S);S['spent']=ask.spent  # until the next save the count on file is high on purpose: a crash can only make us stop early
  S['who']=S.get('who') or {}
  try:
    mark()
    if S.get('v')!=N.V or any('qr' not in r for r in S['g'].values()):  # the first fill kept no raw quarters. Ask once more, only where quarters came but did not fit
      for w in W:
        r=S['g'].get(w['id'])
        if r and 'qr' not in r and r['noq']=='quarters do not add up' and not r.get('again'):
          r['again']=1;C['quarters: '+N.take(S,w['id'],ask(f"/sports/basketball_nba/events/{w['id']}/stats",ok404=True),w,now(),True)]+=1;n+=1
          if not S['g'][w['id']].get('lu'):S['lud'].pop(S['g'][w['id']]['d'],None)  # the box score changed, so look at that day's lineups again
          if w['id'] in S['held']:S['held'].pop(w['id']);C['quarters: kept as it was']+=1
          if n%EVERY==0:mark()
      if all(len(v)<3 for v in S['who'].values()):S['who']={}  # the player list again, with names
    for w in W:
      i=w['id']
      if i in S['g'] or i in S['held'] and S['held'][i].get('asked',0)>=2:continue
      d=ask(f'/sports/basketball_nba/events/{i}/stats',ok404=True);C[N.take(S,i,d,w,now(),True)]+=1
      if i in S['held']:S['held'][i]['asked']=S['held'][i]['n']
      n+=1
      if n%EVERY==0:mark()
    for d in sorted({r['d'] for r in S['g'].values() if not r.get('lu')}):
      if d in S['lud']:continue
      x=ask('/sports/basketball_nba/lineups',ok404=True,date=d);S['lud'][d]=int(now());C.update(N.lineup(S,x));n+=1
      if n%EVERY==0:mark()
    if not S['who']:
      d=ask('/sports/basketball_nba/players/ids',ok404=True)
      for p in (d or {}).get('players') or []:
        if p.get('player_id') and p.get('position'):S['who'][p['player_id']]=[p['position'],p.get('jersey') or '',p.get('name') or '']
    why='done'
  except Stop as e:why='stopped: '+str(e)
  S['spent']=ask.spent;S['clean']=1;save(S,True);return C,why
def main():
  from common import lock,unlock,KEY
  W=plan();h=subprocess.run(['git','config','--get-all','http.https://github.com/.extraheader'],capture_output=True,text=True).stdout.strip();url=subprocess.run(['git','remote','get-url','origin'],capture_output=True,text=True).stdout.strip()
  st=Store(url,'nba-staging',lock,unlock,auth=h,seal=seal);S=st.load(dict(N.new(),spent=0,clean=1) if 'start' in sys.argv else None)
  if type(S.get('spent')) is not int:sys.exit('SEED the count so far is not known')
  had=len(S['g']);ask=Meter(KEY,S['spent'],int(sys.argv[1]));print('SEED begin: games',had,'| counted so far',S['spent'],'of',CAP,'| said to be left',sys.argv[1],flush=True)
  C,why=fill(S,W,ask,st.save,time.time)
  Q=collections.Counter(r['noq'] or 'yes' for r in S['g'].values());print('SEED',why,'| games',len(S['g']),'of',len(W),'| held back',dict(collections.Counter(h['why'] for h in S['held'].values())),'| tries this run',ask.here,'all',ask.spent,'of',CAP,'| left today',ask.left,'lowest seen',ask.low)
  print('SEED quarters',dict(Q),'| men and stats without quarters in the games that have them',sum(r.get('qno',0) for r in S['g'].values() if r['q']),'| overtime',sum(r['ot']>0 for r in S['g'].values()),'| minutes exact to rounding',sum(r['tight'] for r in S['g'].values()),'| lineups',dict(collections.Counter(r.get('lu') or 'none' for r in S['g'].values())),'| inactive',sum(len(r['sat']) for r in S['g'].values()),'| dressed, not in the box',sum(len(r.get('dressed',{})) for r in S['g'].values()));print('SEED',dict(C),'| checkpoint',st.at[:8])
def seal(b):  # a second lock on the same bytes, for the private check. Only the private workspace can open it
  from cryptography.hazmat.primitives.ciphers.aead import AESGCM
  from cryptography.hazmat.primitives import serialization,hashes
  from cryptography.hazmat.primitives.asymmetric import padding
  k,v=AESGCM.generate_key(256),os.urandom(12);p=serialization.load_pem_public_key(open('nbaseed_pub.pem','rb').read());e=lambda x:base64.b64encode(x).decode()
  return dict(key=e(p.encrypt(k,padding.OAEP(padding.MGF1(hashes.SHA256()),hashes.SHA256(),None))),iv=e(v),data=e(AESGCM(k).encrypt(v,b,None)))
if __name__=='__main__':main()
