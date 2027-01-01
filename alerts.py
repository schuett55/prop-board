"""Phone alerts. Each phone's code (from Turn on alerts in the app) is a GitHub secret, ALERT_PHONE_1 to 4, locked with the passcode.
Usage: alerts.py keys FILE   make the app's alert key once
       alerts.py test FILE   send a test alert to every phone
       alerts.py good FILE N  send the kickoff picks kind to phone N"""
import os,sys,json,base64
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization as S
from common import lock,unlock
HOME='mailto:schuett55@users.noreply.github.com'  # contact the push services ask for; not a real inbox
b64u=lambda b:base64.urlsafe_b64encode(b).decode().rstrip('=')
def keys(path):  # the private half is saved locked; the public half goes in the page
  if os.path.exists(path):return print('Alert key already made.')
  k=ec.generate_private_key(ec.SECP256R1());raw=k.private_numbers().private_value.to_bytes(32,'big')
  json.dump(dict(pub=b64u(k.public_key().public_bytes(S.Encoding.X962,S.PublicFormat.UncompressedPoint)),key=lock(b64u(raw).encode())),open(path,'w'));print('Alert key made.')
def phones():
  P=[]
  for n in range(1,5):
    c=''.join(os.environ.get(f'ALERT_PHONE_{n}','').split())
    if not c:continue
    try:P.append((n,json.loads(unlock(json.loads(base64.b64decode(c.removeprefix('PP1.')))))))
    except Exception:print(f'Phone {n}: the saved code does not open. Copy it again from the app.')
  return P
def ppphones():return {int(x) for x in os.environ.get('PP_PHONES','').replace(',',' ').split() if x.isdigit()}  # phones that also want PrizePicks alerts, like "1". Only one of the two people here plays there
def send(path,title,body,tag='',url='./',ttl=3600,only=None):  # only: phone numbers, None = all. returns how many phones took it. Never prints the message, the code or the address
  from pywebpush import webpush,WebPushException
  k=unlock(json.load(open(path))['key']).decode();ok=0
  for n,s in phones():
    if only is not None and n not in only:continue
    try:webpush(s,json.dumps(dict(title=title,body=body,tag=tag,url=url)),vapid_private_key=k,vapid_claims={'sub':HOME},ttl=ttl,timeout=20,headers={'Urgency':'high'});ok+=1;print(f'Phone {n}: sent.')
    except WebPushException as e:
      c=getattr(e.response,'status_code',None);print(f'Phone {n}: '+('alerts were turned off there. Turn them on again in the app and save the new code.' if c in(404,410) else f'not sent, code {c}.'))
    except Exception as e:print(f'Phone {n}: not sent, {type(e).__name__}.')
  return ok
if __name__=='__main__':
  what,path=sys.argv[1:3]
  if what=='keys':keys(path)
  elif what=='test':
    n=len(phones())
    if not n:sys.exit('No phone codes saved yet. Add ALERT_PHONE_1 in Settings, Secrets and variables, Actions.')
    if send(path,'Pops & Props','Alerts are working on this phone. Tap to open Small early lines.','test','./?go=early&s=nfl')<n:sys.exit('At least one phone did not get it.')
  elif what=='good':  # the kickoff picks alert again, to one phone, to see if that kind shows up
    if not send(path,'Kickoff picks to review (test)',"This is the kind you missed at 6:53 PM. That game has started, so there's nothing to bet.",'good','./?go=good&b=ud&s=nfl',only=[int(sys.argv[3])]):sys.exit('That phone did not get it.')
  elif what=='who':  # counts only: are two saved codes the same phone, and is phone 1 the code he made at 10:22 AM on Jan 1. Sends nothing
    import hashlib
    P=phones();E=[s['endpoint'] for _,s in P];print('WHO codes saved',len(P),'numbers',[n for n,_ in P],'| different phones',len(set(E)),'| doubles',len(E)-len(set(E)))
    for n in range(1,5):
      c=''.join(os.environ.get(f'ALERT_PHONE_{n}','').split())
      if c:print('WHO phone',n,'is the 10:22 code:',hashlib.sha256(c.encode()).hexdigest()[:16]=='7ad4957980350cfa')
  elif what=='plain':  # nothing but a title and a line, with its own tag, so it can't quietly replace an older one
    import time
    if not send(path,'Pops & Props test','Plain test. If you see this one, tell Claude.',f'plain{int(time.time())}','./',only=[int(sys.argv[3])]):sys.exit('That phone did not get it.')
