"""The real app's own saved lines and slips: what worth it showed and how they did. Totals only."""
import io,csv,json,zipfile,subprocess,collections,statistics as st
from common import unlock
subprocess.run(['git','fetch','-q','--depth','1','origin','history'],check=True)
z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(subprocess.run(['git','show','FETCH_HEAD:history.json'],check=True,capture_output=True).stdout))))
R=[r for n in z.namelist() if n.startswith('log/lines-') for r in csv.DictReader(io.StringIO(z.read(n).decode()))];F=lambda v:float(v) if v not in('',None) else None
for sp in('nba','nfl'):
  Q=[]
  for r in R:
    if r['sport']!=sp or (F(r['books']) or 0)<3 or r['market'] in('spreads','totals','h2h') or '@' in r['market'] or 'td' in r['market']:continue
    for s,c in(('o','om'),('u','um')):
      m=F(r[c]);f=F(r['fair'])
      if m:
        f=f if s=='o' else 1-f;y=None if r['res'] in('','void') or float(r['res'])==float(r['line']) else int((float(r['res'])>float(r['line']))==(s=='o'));Q.append((f*m/.5373,f,y,m,r['date']))
  w=sorted(q[0] for q in Q);print(f"REAL {sp} sides {len(Q)} days {len({q[4] for q in Q})}, worth middle {w[len(w)//2]:.3f}, top 1% {w[-len(w)//100]:.3f}, best {w[-1]:.3f}, over 1.00: {sum(x>=1 for x in w)}, over 1.04: {sum(x>=1.04 for x in w)}")
  for a,b in((.9,.93),(.93,.95),(.95,.98),(.98,1.01),(1.01,1.04),(1.04,9)):
    q=[x for x in Q if a<=x[0]<b and x[2] is not None]
    if len(q)>=30:print(f"REAL {sp} worth {a} to {b}: {len(q)} on {len({x[4] for x in q})} days said {100*st.mean(x[1] for x in q):.1f} hit {100*st.mean(x[2] for x in q):.1f} back {st.mean(x[2]*x[3]/.5373 for x in q):.2f}")
  L={(s['date'],l['pid'],l['mk'],l['l'],l['s']):l for s in json.loads(z.read('log/slips.json')) if s['sport']==sp and (s['size'] in(2,3,4,5) or s['size'] in(603,604,605)) for l in s['legs'] if l.get('r') in('won','lost')}
  if L:print(f"REAL {sp} main slip legs graded {len(L)} on {len({k[0] for k in L})} days said {100*st.mean(l['f'] for l in L.values()):.1f} hit {100*st.mean(l['r']=='won' for l in L.values()):.1f}, worth {st.mean(l['f']*(l['x'] or 0)/.5373 for l in L.values()):.3f}, best {max(l['f']*(l['x'] or 0)/.5373 for l in L.values()):.3f}")
