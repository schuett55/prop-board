"""Safety for the kit: once loaded, this Python can only talk to this computer. No PropLine, no alerts, no GitHub, no page updates."""
import os,socket
os.environ['PROPLINE_KEY']='none';os.environ.setdefault('BOARD_PASS','made-up-board-only')
for k in list(os.environ):
  if k.startswith('ALERT_PHONE') or k in('GH_TOKEN','GITHUB_TOKEN','PROPLINE_BASE'):os.environ.pop(k)
for k in list(os.environ):  # a proxy on this computer would carry requests out
  if k.lower().endswith('_proxy'):os.environ.pop(k)
_c=socket.socket.connect
def connect(s,a):
  if isinstance(a,tuple) and a[0] not in('127.0.0.1','localhost','::1'):raise OSError(f'BLOCKED by kit/offline.py: {a[0]}. The kit never leaves this computer.')
  return _c(s,a)
_g=socket.getaddrinfo
def look(h,*a,**k):
  if h not in('127.0.0.1','localhost','::1',None,''):raise OSError(f'BLOCKED by kit/offline.py: {h}. The kit never leaves this computer.')
  return _g(h,*a,**k)
socket.socket.connect=connect;socket.getaddrinfo=look
