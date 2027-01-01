"""Fingerprints of the board that is up now. Nothing of the board itself is printed."""
import os,json,hashlib,urllib.request,random
os.environ.setdefault('PROPLINE_KEY','none');import common as K
U='https://schuett55.github.io/prop-board/';g=lambda f:urllib.request.urlopen(urllib.request.Request(U+f+'?'+str(random.random()),headers={'Cache-Control':'no-cache'}),timeout=60).read()
h=lambda x:hashlib.sha256(x).hexdigest()[:16];b=json.loads(g('board.json'));p=K.unlock(b);d=json.loads(p);print('SEAL at',b.get('at'),'| ver',b.get('ver'),'| everything inside',h(p))
def w(k,x,n):
  print('SEAL',k,h(json.dumps(x,sort_keys=True).encode()))
  if n and isinstance(x,dict):
    for q in sorted(x):w(k+'.'+q,x[q],n-1)
w('board',d,2)
i=g('index.html');print('SEAL page',h(i));print('SEAL files',*(h(g(f)) for f in('sw.js','manifest.webmanifest','icon-180.png')))
