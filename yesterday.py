"""How one day's saved lines and slips came out, totals only (no names, picks or odds). python yesterday.py nfl 2026-12-27"""
import sys,os,io,json,csv,zipfile,collections,statistics as st
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import unlock
SP,DAY=sys.argv[1:3]
z=zipfile.ZipFile(io.BytesIO(unlock(json.load(open('history/history.json')))));print('files',len(z.namelist()))
R=[r for n in z.namelist() if 'lines-' in n for r in csv.DictReader(io.StringIO(z.read(n).decode()))];SL=json.loads(z.read(next(n for n in z.namelist() if n.endswith('slips.json'))))
days=sorted({r['date'] for r in R if r['sport']==SP and r['res'] not in('','void') and r['date']<DAY})
def legs(day):
  o=[]
  for r in R:
    if r['sport']!=SP or r['date']!=day or r['res'] in('','void') or not r['line']:continue
    try:l,x,fa,b=float(r['line']),float(r['res']),float(r['fair']),float(r['books'] or 0)
    except ValueError:continue
    if x==l:continue
    for s,c in(('o','om'),('u','um')):
      m=float(r.get(c) or 0)
      if m and b>=1:o.append(dict(m=r['market'],l=l,b=b,s=s,f=fa if s=='o' else 1-fa,d=m*1.87,y=(x>l)==(s=='o'),tm=r['market'] in('spreads','totals','h2h'),x=x))
  return o
def show(n,q):
  if len(q)<8:return print(f'  {n}: only {len(q)}')
  print(f"  {n}: {len(q)}, said {100*st.mean(r['f'] for r in q):.1f}, hit {100*st.mean(r['y'] for r in q):.1f}, needed {100*st.mean(1/r['d'] for r in q):.1f}")
ea=lambda r:'@' in r['m'];w=lambda r:r['f']*r['d']/1.87/.5373
for day in[DAY]+days[-1:]*0:
  Q=[r for r in legs(day) if 'td' not in r['m'] or 'pass' in r['m']];P=[r for r in Q if not r['tm']];print('DAY',day,'unsettled',sum(r['sport']==SP and r['date']==day and r['res']=='' for r in R))
  for s,n in(('o','overs'),('u','unders')):
    A=[r for r in P if r['s']==s];show('all '+n,A);show(n+' 3+ books, full game',[r for r in A if r['b']>=3 and not ea(r)]);show(n+' early',[r for r in A if ea(r)])
    show(n+' worth .95+ 3+ books',[r for r in A if w(r)>=.95 and r['b']>=3]);show(n+' worth .9 to .95',[r for r in A if .9<=w(r)<.95 and r['b']>=3])
  for m in sorted({r['m'] for r in P if not ea(r)}):show('overs '+m,[r for r in P if r['m']==m and r['s']=='o' and r['b']>=3])
K={3:'Best 3',4:'Best 4',5:'Best 5',9:'Long 3',94:'Long 4',95:'Long 5',103:'Hot 3',104:'Hot 4',105:'Hot 5',203:'Game+ 3',204:'Game+ 4',205:'Game+ 5'}
D=[s for s in SL if s['sport']==SP and s['date']==DAY]
print('SLIPS that day',len(D))
for z_,n in K.items():
  for s in D:
    if s['size']==z_:print(f"  {n}: {s['res'] or 'open'}, legs won {sum(l.get('r')=='won' for l in s['legs'])} of {len(s['legs'])}, void {sum(l.get('r')=='void' for l in s['legs'])}, chance 1 in {1/s['prob']:.0f}")
for ov in(0,1):
  q=[s for s in D if 300<s['size']<400 and s.get('ov',0)==ov];g=collections.defaultdict(list);[g[s['size']-300].append(s) for s in q]
  for k,v in sorted(g.items()):print(f"  Shuffles {'overs only' if ov else 'both'} {k} legs: {len(v)}, won {sum(s['res']=='won' for s in v)}, missed by one {sum(sum(l.get('r')=='lost' for l in s['legs'])==1 for s in v)}")
  u={(l['pid'],l['mk'],l['l'],l['s']):(l.get('r'),l['f']) for s in q for l in s['legs']};u=[x for x in u.values() if x[0] in('won','lost')]
  if u:print(f"  different legs in them: {len(u)}, said {100*st.mean(f for _,f in u):.1f}, hit {100*st.mean(r=='won' for r,_ in u):.1f}")
# every day so far, the same slips
A=[s for s in SL if s['sport']==SP and s['res'] in('won','lost')]
for lo,hi,n in((3,5,'Best'),(303,305,'Shuffle, all')):
  for z_ in range(lo,hi+1):
    q=[s for s in A if s['size']==z_]
    if q:print(f"  SO FAR {n} {z_%100}: {len(q)} graded, won {sum(s['res']=='won' for s in q)}, expected {sum(s['prob'] for s in q):.1f}, back per $1 {sum(s['ret'] for s in q)/2/len(q):.2f}")
