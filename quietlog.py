"""The quiet football test against the slips the app shows, same days and sizes. Totals only. python quietlog.py"""
import os,sys,io,json,zipfile,statistics as st
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import unlock
z=zipfile.ZipFile(io.BytesIO(unlock(json.load(open('history/history.json')))));g=lambda n:json.loads(z.read('log/'+n)) if 'log/'+n in z.namelist() else []
Q,S=g('quiet.json'),[s for s in g('slips.json') if s['sport']=='nfl'];print('QUIET saved',len(Q),'graded',sum(bool(s['res']) for s in Q))
for n in(3,4,5):
  A,B=[],[]
  for q in Q:
    if q['size']!=n or q['res'] not in('won','lost'):continue
    b=next((s for s in S if s['date']==q['date'] and s['res'] in('won','lost') and (s['size']==n and q['k']==0 or s['size']==300+n and s['k']==q['k'] and not s['ov'])),None)
    if b:A.append(q);B.append(b)
  for t,X in(('quiet',A),('shown',B)):
    if X:
      L=[l for s in X for l in s['legs'] if l.get('r') in('won','lost')];print(f"QUIET {n} legs {t}: {len(X)} slips on {len({s['date'] for s in X})} days, won {sum(s['res']=='won' for s in X)}, expected {sum(s['prob'] for s in X):.1f}, back per $1 {sum(s['ret'] for s in X)/2/len(X):.2f}, legs said {100*st.mean(l['f'] for l in L):.1f} hit {100*st.mean(l['r']=='won' for l in L):.1f}, unders {100*st.mean(l['s']=='u' for l in L):.0f}%")
