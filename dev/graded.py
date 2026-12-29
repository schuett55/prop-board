"""Counts only: how often graded slips shared a game, what multiplying said, and how many won. python dev/graded.py history.json"""
import sys,os,io,json,csv,zipfile,collections,hashlib
sys.path.insert(0,'.');os.environ.setdefault('PROPLINE_KEY','none')  # common.py wants a name there; nothing here ever calls PropLine
from common import unlock
Z=zipfile.ZipFile(io.BytesIO(unlock(json.load(open(sys.argv[1])))))
K=lambda z:'Main' if z<9 else 'Long shot' if z<100 else 'Price+Hot' if z<200 else 'Game+Players' if z<300 else 'Shuffle' if z<400 else 'Game story' if z<500 else 'Locks' if z<600 else 'NBA O+U'
for pre in('','pp/'):
  if pre+'log/slips.json' not in Z.namelist():continue
  S=json.loads(Z.read(pre+'log/slips.json'));G={}
  for f in Z.namelist():
    if f.startswith(pre+'log/lines-'):
      for r in csv.DictReader(io.StringIO(Z.read(f).decode())):G[r['date'],r['sport'],r['team']]=G[r['date'],r['sport'],r['opp']]=r['game']
  C=collections.defaultdict(lambda:[0,0,0,0.,0,0.,0]);T=collections.defaultdict(lambda:[0,0,0.,0])
  for s in S:
    g=[G.get((s['date'],s['sport'],l['t']),l['t']) for l in s['legs']];sh=len(set(g))<len(g);c=C[s['sport'],K(s['size'])];c[0]+=1
    if not s['res']:continue
    c[1]+=1;i=2 if sh else 4;c[i]+=1;c[i+1]+=s['prob']
    if s['res']=='won':T[s['sport'],sh][3]+=1
    t=T[s['sport'],sh];t[0]+=1;t[2]+=s['prob'];c[6]+=s['res']=='won' and sh
  n=pre or 'ud/';print('GRADED',n,'slips',len(S),'graded',sum(bool(s['res']) for s in S),'fingerprint of graded',hashlib.sha256(json.dumps([s for s in S if s['res']],sort_keys=True).encode()).hexdigest()[:16])
  for k,c in sorted(C.items()):print('GRADED',n,*k,'| all',c[0],'graded',c[1],'| share a game',c[2],'said',round(c[3],1),'won',c[6],'| different games',c[4],'said',round(c[5],1))
  for k,t in sorted(T.items()):print('GRADED',n,k[0],'share a game' if k[1] else 'different games',t[0],'said',round(t[2],1),'won',t[3])
