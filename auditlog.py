"""How the slips and lines the app really posted have done since the start. Totals only, no names, picks or odds. python auditlog.py nfl|nba"""
import sys,os,io,json,csv,zipfile,collections,random,statistics as st
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import unlock
SP=sys.argv[1];random.seed(7)
z=zipfile.ZipFile(io.BytesIO(unlock(json.load(open('history/history.json')))))
R=[r for n in z.namelist() if 'lines-' in n for r in csv.DictReader(io.StringIO(z.read(n).decode()))];SL=json.loads(z.read(next(n for n in z.namelist() if n.endswith('slips.json'))))
A=[s for s in SL if s['sport']==SP and s['res'] in('won','lost')];print('REAL',SP,'slips graded',len(A),'days',len({s['date'] for s in A}),'columns',len(R[0]))
NM={3:'Best 3',4:'Best 4',5:'Best 5',9:'Long 3',94:'Long 4',95:'Long 5',103:'Hot 3',104:'Hot 4',105:'Hot 5',203:'Game+ 3',204:'Game+ 4',205:'Game+ 5'}
def show(n,q):
  if not q:return
  L=[l for s in q for l in s['legs'] if l.get('r') in('won','lost')];m=collections.Counter(sum(l.get('r')=='lost' for l in s['legs']) for s in q)
  print(f"  REAL {n:26} {len(q):4} slips, {len({s['date'] for s in q}):2} days, won {sum(s['res']=='won' for s in q):3}, expected {sum(s['prob'] for s in q):5.1f}, missed by one {m[1]:3} | legs {len(L)} said {100*st.mean(l['f'] for l in L):.1f} hit {100*st.mean(l['r']=='won' for l in L):.1f}")
for k,n in NM.items():show(n,[s for s in A if s['size']==k])
for ov in(0,1):
  for k in(303,304,305):show(f"Shuffle {k-300} {'overs' if ov else 'both'}",[s for s in A if s['size']==k and (s.get('ov') or 0)==ov])
u={}
for s in A:
  if s['size']<6 or 300<s['size']<400:
    for l in s['legs']:
      if l.get('r') in('won','lost'):u[s['date'],l['pid'],l['mk'],l['s']]=(l['f'],l['x'],l['r']=='won',l['mk'],l['s'],s['date'])
u=list(u.values())
def leg(n,q):
  if len(q)<20:return print(f'  LEGS {n:34} few ({len(q)})')
  print(f"  LEGS {n:34} {len(q):4}, said {100*st.mean(a[0] for a in q):.1f}, hit {100*st.mean(a[2] for a in q):.1f}, needed {100*st.mean(1/(1.87*a[1]) for a in q if a[1]):.1f}")
leg('every different leg, Best and Shuffle',u);leg('overs',[a for a in u if a[4]=='o']);leg('unders',[a for a in u if a[4]=='u'])
for a,b in((0,1.7),(1.7,1.86),(1.86,1.88),(1.88,1.96),(1.96,9)):leg(f'pays {a} to {b}x',[x for x in u if a<=1.87*x[1]<b])
for m in sorted({x[3] for x in u}):
  q=[x for x in u if x[3]==m]
  if len(q)>=20:leg(m,q)
T=collections.defaultdict(list)
for r in R:
  if r['sport']!=SP or r['res'] in('','void') or not r['line']:continue
  try:l,x,fa,b=float(r['line']),float(r['res']),float(r['fair']),float(r['books'] or 0)
  except ValueError:continue
  if x==l or b<3 or 'td' in r['market'] and 'pass' not in r['market']:continue
  for s,c in(('o','om'),('u','um')):
    m=float(r.get(c) or 0)
    if m:
      f=fa if s=='o' else 1-fa;w=f*m/.5373;T[s,next(i for i,c_ in enumerate((.88,.91,.94,.97,1.0,99)) if w<c_)].append((f,m,(x>l)==(s=='o')))
for s in'ou':
  for i,n in enumerate(('under .88','.88 to .91','.91 to .94','.94 to .97','.97 to 1','1+')):leg(f"{'overs' if s=='o' else 'unders'} on the board worth {n}",T[s,i])
