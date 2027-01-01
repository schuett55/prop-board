"""After the visual release: is every picture really on the live site, the same bytes as main, and is the page main's page. Reads only, no PropLine."""
import glob,hashlib,json,os,re,subprocess,time,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as T
S='https://schuett55.github.io/prop-board/';M='/tmp/rel';subprocess.run(['git','clone','-q','--depth','1','https://github.com/schuett55/prop-board',M],check=True)
g=lambda p:u.urlopen(S+p+f'?{time.time():.0f}',timeout=40).read()
b=json.loads(g('board.json'));p=g('index.html').decode();m=open(M+'/index.html').read()
print('BOARD at',b.get('at'),'| page is main',re.sub(r"VER='[^']*'","VER='x'",p)==re.sub(r"VER='[^']*'","VER='x'",m))
F=sorted(glob.glob(M+'/cast/*'))
def one(f):
  try:return hashlib.sha256(g('cast/'+os.path.basename(f))).digest()==hashlib.sha256(open(f,'rb').read()).digest()
  except Exception as e:return False
r=list(T(8).map(one,F));print('CAST files',len(F),'same on the live site',sum(r));raise SystemExit(0 if F and all(r) else 1)
