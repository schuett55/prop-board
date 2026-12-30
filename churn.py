"""How much do open slips move from one board to the next? Old version against itself, and across the release. Counts only."""
import json,io,csv,zipfile,collections,os,glob
from common import unlock
M=json.load(open('/tmp/kb/MANIFEST.json'));F=lambda h:'/tmp/kb/files/'+h
def hist(f):
  z=zipfile.ZipFile(io.BytesIO(unlock(json.load(open(f)))));return json.loads(z.read('log/slips.json')),{(r['date'],r['sport'],r['pid'] or r['player'],r['market']):r for n in z.namelist() if n.startswith('log/lines-') for r in csv.DictReader(io.StringIO(z.read(n).decode()))}
key=lambda s:json.dumps([s.get(k) for k in('date','sport','size','k','ov','g')]);lk=lambda s:sorted(json.dumps([l.get('pid'),l.get('mk'),l.get('l'),l.get('s')]) for l in s['legs'])
def cmp(n,a,b,gap):
  (x,L),(y,N)=a,b;Y={key(s):s for s in y};o=[s for s in x if not s['res'] and key(s) in Y and not Y[key(s)]['res']];mv=[s for s in o if lk(s)!=lk(Y[key(s)])]
  p=[k for k,r in L.items() if r['res']=='' and k in N and N[k]['res']==''];ch=[k for k in p if any(L[k][q]!=N[k][q] for q in('line','fair','om','um','books'))]
  legs=sum(len(s['legs']) for s in o);kept=sum(len(set(lk(s))&set(lk(Y[key(s)]))) for s in o)
  print(f"CHURN {n} minutes apart {gap} | open slips {len(o)}, moved {len(mv)} | legs kept {round(100*kept/max(1,legs))}% | open lines {len(p)}, with a new price, chance or book count {round(100*len(ch)/max(1,len(p)))}%")
from datetime import datetime
T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'));S={}
for e in M['copies']:
  h=e['files'].get('history.json') or next((f for n,f in e['files'].items() if n.endswith('history.json')),None);b=next((f for n,f in e['files'].items() if n.endswith('board.json')),None)
  if h and b:S.setdefault(b['board_made'],h['sha256'])
K=sorted(S);print('CHURN history copies at different board times',len(K))
for a,b in zip(K,K[1:]):
  g=round((T(b)-T(a)).total_seconds()/60)
  if g<=60:cmp('old version, saved copies',hist(F(S[a])),hist(F(S[b])),g)
cmp('ACROSS THE RELEASE',hist('/tmp/hb.json'),hist('/tmp/hn.json'),8)
