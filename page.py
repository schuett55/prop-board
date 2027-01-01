"""Puts a new index.html live with the lines that are already up. Uses no PropLine requests and no secrets."""
import os,json,time,shutil,hashlib,urllib.request
SITE=os.environ.get('SITE','https://schuett55.github.io/prop-board/')
b=json.loads(urllib.request.urlopen(f'{SITE}board.json?{int(time.time())}',timeout=60).read())
if not all(b.get(k) for k in('iv','salt','data')):raise SystemExit('The live board did not look right, so nothing was changed.')
shutil.rmtree('site',ignore_errors=True);os.makedirs('site')
for f in('index.html','sw.js','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'):shutil.copy(f,'site')
if os.path.isdir('cast'):shutil.copytree('cast','site/cast')
page=open('index.html').read();ver=hashlib.sha256(page.encode()).hexdigest()[:12]
assert page.count("VER='PAGEVER'")==1
open('site/index.html','w').write(page.replace("VER='PAGEVER'",f"VER='{ver}'"));b['ver']=ver;json.dump(b,open('site/board.json','w'));print('Page swapped, lines kept from',b.get('at'))
