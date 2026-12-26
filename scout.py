import time,json,collections,gc
from common import api,LEFT,BOOKS
src=open('run.py').read();ns={};exec(src[src.index('MK={'):src.index('W=os.path')],ns);MK=ns['MK']
def flat(g):
  o={}
  for b in g['bookmakers']:
    for m in b['markets']:
      if m.get('period') and m['period'] not in('q1','h1'):continue
      for x in m['outcomes']:o[b['key'],m['key'],m.get('period'),m.get('line_type'),m.get('team'),m['description'] if m['line_type']=='milestone' else '',x['name'],x.get('description'),x.get('point')]=(x['price'],x.get('payout_multiplier'))
  return o
for sport in('basketball_nba','football_nfl'):
  sc=api(f'/sports/{sport}/scores',days_from=1) or [];live={x['id'] for x in sc if x['status']=='in_progress'};a=LEFT[0];t=time.time()
  R=api(f'/sports/{sport}/odds',markets=MK[sport],bookmakers=BOOKS,period='all');b=LEFT[0]
  print(sport,'live games',len(live),'| bulk took %.1fs'%(time.time()-t),'cost',a-b,'games',len(R or []),'live in bulk',sum(g['id'] in live or bool(g.get('live')) for g in R or []))
  ev=api(f'/sports/{sport}/events') or [];print('  events list',len(ev),'missing from bulk',len({e['id'] for e in ev if not e.get('is_outright')}-{g['id'] for g in R or []}))
  for g in sorted(R or [],key=lambda g:g['commence_time'])[:2]:
    d=api(f"/sports/{sport}/events/{g['id']}/odds",markets=MK[sport],bookmakers=BOOKS,period='all');A,B=flat(g),flat(d) if d else {};print('  one game: bulk',len(A),'single',len(B),'only single',len(set(B)-set(A)),'only bulk',len(set(A)-set(B)),'same price',sum(A[k]==B[k] for k in set(A)&set(B)),'live',g['id'] in live,'| books',len({k[0] for k in A}),len({k[0] for k in B}),'| missing kinds',collections.Counter((k[1],k[2]) for k in set(B)-set(A)).most_common(3))
  del R;gc.collect()
print('left',LEFT[0])
