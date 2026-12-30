"""After the release: is everything saved before still the same? Counts only."""
import json,io,csv,zipfile,sys,collections
from common import unlock
def Z(f):return zipfile.ZipFile(io.BytesIO(unlock(json.load(open(f)))))
a,b=Z('/tmp/hb.json'),Z('/tmp/hn.json')
def lost(x,y):
  if isinstance(x,dict):return any(k not in y or lost(v,y[k]) for k,v in x.items())
  if isinstance(x,list):return len(x)!=len(y) or any(lost(p,q) for p,q in zip(x,y))
  return x!=y
bad=0
for app in('','pp/'):
  x,y=[json.loads(z.read(app+'log/slips.json')) for z in(a,b)];key=lambda s:json.dumps([s.get(k) for k in('date','sport','size','k','ov','g')]);Y={key(s):s for s in y};g=[s for s in x if s['res']];c=sum(key(s) not in Y or lost(s,Y[key(s)]) for s in g);o=[s for s in x if not s['res']]
  lk=lambda s:[(l.get('pid'),l.get('mk'),l.get('l'),l.get('s')) for l in s['legs']]
  print('POST',app or 'underdog','slips before',len(x),'now',len(y),'| graded before',len(g),'changed',c,'| open before',len(o),'gone',sum(key(s) not in Y for s in o),'picks moved with fresh prices',sum(key(s) in Y and lk(s)!=lk(Y[key(s)]) for s in o));bad+=c
  R=[{(r['date'],r['sport'],r['pid'] or r['player'],r['market']):r for n in z.namelist() if n.startswith(app+'log/lines-') for r in csv.DictReader(io.StringIO(z.read(n).decode()))} for z in(a,b)];g=[k for k,r in R[0].items() if r['res']!=''];c=sum(k not in R[1] or any(R[1][k].get(q)!=v for q,v in R[0][k].items()) for k in g);print('POST',app or 'underdog','lines before',len(R[0]),'now',len(R[1]),'| graded before',len(g),'changed',c,'| lines gone',sum(k not in R[1] for k in R[0]));bad+=c
  s,t=[json.loads(z.read(app+'log/star.json')) if app+'log/star.json' in z.namelist() else [] for z in(a,b)];print('POST',app or 'underdog','prop of the day entries',len(s),len(t),'graded changed',sum(bool(p.get('res')) and lost(p,q) for p,q in zip(s,t)))
print('POST new files',sorted(set(b.namelist())-set(a.namelist())),'files gone',sorted(set(a.namelist())-set(b.namelist())));print('POST RESULT','PASS' if not bad else 'FAIL');sys.exit(bool(bad))
