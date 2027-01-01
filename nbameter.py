"""The only way the season fill talks to PropLine. Every try is counted BEFORE it is sent, retries and failures too, and the count is saved with the games.
It stops, for good, when the next try could pass the cap or touch what the app needs today, when it does not know what is left, or when PropLine says slow down. Box scores, lineups and the player list only."""
import gzip,json,re,time,urllib.error,urllib.parse,urllib.request
CAP=700;KEEP=2500;SPARE=250  # KEEP is for the app. SPARE: what the board, the alerts and Live now could use between two of our own tries
OK=re.compile(r'/sports/basketball_nba/(players/ids|lineups|events/\d+/stats)$')
class Stop(BaseException):pass  # not an Exception, so nothing that catches errors can swallow it
class Meter:
  def __init__(s,key,spent,left,cap=CAP,keep=KEEP,spare=SPARE,base='https://api.prop-line.com/v1',open_=None,sleep=time.sleep,gap=.35):
    s.key,s.spent,s.left,s.cap,s.keep,s.spare,s.base,s.sleep,s.gap=key,spent,left,cap,keep,spare,base,sleep,gap;s.open=open_ or urllib.request.urlopen;s.here=0;s.low=left
    if type(spent) is not int or spent<0:raise Stop('the count so far is not known')
  def check(s):
    if s.spent+1>s.cap:raise Stop('the cap of %d is reached'%s.cap)
    if type(s.left) is not int:raise Stop('what is left today is not known')
    if s.left-1<s.keep+s.spare:raise Stop('the rest of today is for the app')
  def head(s,h):
    v=h.get('X-Daily-Remaining') if h else None
    if v is not None and str(v).isdigit():s.left=int(v);s.low=min(s.low,s.left);return True
    return False
  def __call__(s,path,ok404=False,**q):
    if not OK.search(path):raise Stop('not allowed here: '+re.sub(r'\d+','N',path))
    for n in range(2):  # one retry
      s.check();s.spent+=1;s.here+=1;s.left-=1  # counted first. If the answer never comes it stays counted
      try:
        x=s.open(urllib.request.Request(s.base+path+('?'+urllib.parse.urlencode(q) if q else ''),headers={'X-API-Key':s.key,'Accept-Encoding':'gzip','User-Agent':'prop-board/1.0'}),timeout=60);b=x.read()
        if not s.head(x.headers):s.left=None  # then the next check stops
        s.sleep(s.gap);return json.loads(gzip.decompress(b) if x.headers.get('Content-Encoding')=='gzip' else b)
      except urllib.error.HTTPError as e:
        s.head(e.headers)
        if e.code==404 and ok404:return None
        if e.code in(401,402,403,429):raise Stop('PropLine said %d'%e.code)
      except (OSError,ValueError,EOFError):pass
      s.sleep(5)
    return None
