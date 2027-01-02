"""Every picture and the picture script that is up, against the release. Counts only."""
import hashlib,os,sys,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
U='https://schuett55.github.io/prop-board/';F=sorted(os.path.join(d,f) for d,_,x in os.walk('cast') for f in x)+['icon-180.png','icon-192.png','icon-512.png','manifest.webmanifest','sw.js']
def one(f):
  for i in range(3):
    try:return hashlib.sha256(urllib.request.urlopen(f'{U}{f}?{time.time():.0f}',timeout=60).read()).digest()==hashlib.sha256(open(f,'rb').read()).digest()
    except Exception:time.sleep(2)
R=list(ThreadPoolExecutor(8).map(one,F));print('ART files',len(F),'same',sum(r is True for r in R),'different',sum(r is False for r in R),'missing',sum(r is None for r in R),'| RESULT','PASS' if all(R) else 'FAIL');sys.exit(not all(R))
