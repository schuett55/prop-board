"""Was Underdog's line really up at the look? Old sample from Dec 7 on. One Underdog request a game. Counts only."""
import sys;SP=sys.argv[1];sys.argv=['x','discovery',SP]
import movestudy as M,clockpull as CP,collections,statistics as st,pandas as pd
from concurrent.futures import ThreadPoolExecutor
from common import api,LEFT
import nbapast,hist
J=CP.load(SP);B,_=M.props(SP,J,CP.load('news'));R=[r for b in B for r in [M.pick(b)] if r and r['d']>='2026-12-08'];K='basketball_nba' if SP=='nba' else 'football_nfl';MK=nbapast.MK if SP=='nba' else hist.MK;T=lambda s:hist.T(s).timestamp();C=collections.Counter()
def one(g):
  if LEFT[0] is not None and LEFT[0]<2400:return g,None
  d=api(f'/sports/{K}/events/{g}/odds/history',ok404=True,bookmakers='underdog',markets=MK,changes_only='true',relative_from='-24h',relative_to='1m')
  if not d:return g,None
  t0=T(d['commence_time']);o=collections.defaultdict(lambda:dict(sus=[],pts=collections.defaultdict(dict)))
  for b in d['bookmakers']:
    for m in b['markets']:
      if m.get('period') or (m.get('line_type') or 'main')!='main':continue
      ps={x.get('description') or '' for x in m['outcomes']};C['markets']+=1;C['markets with one player']+=len(ps)==1;C['markets ever pulled']+=bool(m.get('suspensions'));C['pulls']+=len(m.get('suspensions') or [])
      for x in m['outcomes']:
        z=o[M.key(x.get('description') or ''),m['key']];z['sus']+=[(T(s['suspended_at'])-t0,T(s['reopened_at'])-t0 if s.get('reopened_at') else 1e9) for s in m.get('suspensions') or []]
        for s in x.get('snapshots') or []:
          if s.get('point') is not None and x.get('last_seen_at'):z['pts'][s['point']][x['name'][0]]=max(z['pts'][s['point']].get(x['name'][0],-1e9),T(x['last_seen_at'])-t0)
  return g,{k:dict(sus=v['sus'],pts=v['pts']) for k,v in o.items()}
with ThreadPoolExecutor(6) as P:S={g:v for g,v in P.map(one,sorted({r['g'] for r in R})) if v}
print('UPC',SP,'games',len(S),dict(C),'left',LEFT[0])
nm={}
if SP=='nfl':
  for (s,k,t),w in M.WHO.items() if hasattr(M,'WHO') else []:
    if s=='nfl':nm[w[0]]=k
for r in R:
  v=(S.get(r['g']) or {}).get((r['p'] if SP=='nba' else nm.get(r['p']),r['mk']));t=-r['min']*60
  if not v:r['up']='not found';continue
  r['up']='down' if any(a-30<=t<b for a,b in v['sus']) else 'gone after' if v['pts'].get(r['l'],{}).get(r['s'].upper(),1e9)<t else 'up'
  r['soon']=any(t<a<=t+300 for a,b in v['sus'])
def row(n,q):
  if len(q)<15:return print('UPC',SP,n,'few',len(q))
  a=M.rng(q,lambda r:r['y']-r['need']);print(f"UPC {SP} {n}: {len(q)}, said {100*st.mean(r['said'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f} | listed needed {100*st.mean(r['need'] for r in q):.1f}, over it {100*st.mean(r['y']-r['need'] for r in q):+.1f} [{100*a[0]:+.1f} {100*a[1]:+.1f}] | slip needed {100*st.mean(r['needslip'] for r in q):.1f}, over it {100*st.mean(r['y']-r['needslip'] for r in q):+.1f}")
R=[r for r in R if r['y'] is not None]
for g in M.GRPS:
  q=[r for r in R if r['grp']==g];print('UPC',SP,g,dict(collections.Counter(r['up'] for r in q)),'pulled within 5 min after',sum(r.get('soon',0) for r in q));row(g+', everything since Dec 8',q)
  for u in('up','down','gone after'):row(f'{g}, line {u}',[r for r in q if r['up']==u])
