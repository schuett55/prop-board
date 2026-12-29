"""Shared by run.py (hourly board) and live.py (games under way): settings, the PropLine calls, and the passcode lock."""
import os,sys,json,gzip,time,base64,urllib.request,urllib.error,urllib.parse
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
KEY=os.environ.get('PROPLINE_KEY','').strip();PASS=os.environ.get('BOARD_PASS','').strip();API=os.environ.get('PROPLINE_BASE','https://api.prop-line.com/v1')
if not KEY:sys.exit('Add the PROPLINE_KEY secret first (Settings, Secrets and variables, Actions).')
if len(PASS)<12:sys.exit('BOARD_PASS must be at least 12 characters. Three or four random words works well.')
ITER=600000;LEFT=[None,None]  # requests left today and when that resets, as PropLine reports them
BOOKS='underdog,pinnacle,fanduel,draftkings,betmgm,betrivers,fanatics,bovada,betonlineag,novig,hardrock,thescorebet'
SP={'basketball_nba':'nba','football_nfl':'nfl'}
def kdf(salt,it):return PBKDF2HMAC(hashes.SHA256(),32,salt,it).derive(PASS.encode())
def lock(b):
  s,i=os.urandom(16),os.urandom(12);e=lambda x:base64.b64encode(x).decode();return dict(v=1,iter=ITER,salt=e(s),iv=e(i),data=e(AESGCM(kdf(s,ITER)).encrypt(i,b,None)))
def unlock(o):
  d=base64.b64decode;return AESGCM(kdf(d(o['salt']),o['iter'])).decrypt(d(o['iv']),d(o['data']),None)
def api(path,ok404=False,**q):
  url=API+path+('?'+urllib.parse.urlencode(q) if q else '')
  for n in range(4):
    try:
      r=urllib.request.urlopen(urllib.request.Request(url,headers={'X-API-Key':KEY,'Accept-Encoding':'gzip','User-Agent':'prop-board/1.0'}),timeout=120);b=r.read();q_=r.headers.get('X-Daily-Remaining');LEFT[0]=int(q_) if q_ and q_.isdigit() else LEFT[0];LEFT[1]=r.headers.get('X-Daily-Reset') or LEFT[1]
      return json.loads(gzip.decompress(b) if r.headers.get('Content-Encoding')=='gzip' else b)
    except urllib.error.HTTPError as e:
      if e.code==404 and ok404:return None
      if e.code==401:sys.exit('PropLine did not accept the key. Check the PROPLINE_KEY secret.')
      err=f'HTTP {e.code}';wait=min(int(e.headers.get('Retry-After') or 5),60)
    except Exception as e:err=type(e).__name__;wait=5
    time.sleep(wait)
  print('SKIPPED',path,err);return None

# AUDIT EXPORT BRANCH: nothing here may ask PropLine for anything
def api(*a,**k):raise SystemExit("export makes no requests")
