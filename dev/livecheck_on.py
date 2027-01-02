"""The page walks with the 4 leg Flex switch ON, on a COPY of the board that is up. Reads only, asks PropLine nothing, results only in the log. python dev/livecheck_on.py DAY [BOARD.json]"""
import sys,os,json,subprocess,urllib.request
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(H,'..'))
from common import lock,unlock
o=json.load(open(sys.argv[2])) if len(sys.argv)>2 else json.load(urllib.request.urlopen('https://schuett55.github.io/prop-board/board.json',timeout=90));b=json.loads(unlock(o));print('ON board',o.get('at'),{k:(len(v['rows']),len(v['games'])) for k,v in b['sports'].items()});b['flex4']=dict(v=1,pay=7.2,start=sys.argv[1],stop='')
json.dump(dict(lock(json.dumps(b).encode()),**{k:o[k] for k in('ver','at') if k in o}),open('/tmp/on.json','w'));bad=0
for x in('step1.py','step3.py','iphone.py','clock.py','trans.py'):
  r=subprocess.run([sys.executable,f'{H}/{x}',f'{H}/../index.html','/tmp/on.json']+(['4'] if x=='trans.py' else []),capture_output=True,text=True);L=[l for l in r.stdout.split('\n') if 'RESULT' in l or 'engine' in l];bad+=r.returncode!=0 or not any('PASS' in l for l in L);print('ON',x,r.returncode,L[-2:],r.stderr[-200:] if r.returncode else '')
print('ON RESULT','PASS' if not bad else f'FAIL {bad}');sys.exit(bool(bad))
