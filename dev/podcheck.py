"""Prop of the Day, today's board: how many lines pass each step of the rule. Counts only, no names, no prices."""
import json,os,sys,urllib.request,datetime as D,statistics as st,collections as C
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))));import common
B=json.loads(common.unlock(json.loads(urllib.request.urlopen('https://schuett55.github.io/prop-board/board.json?'+os.urandom(4).hex()).read())));T=(D.datetime.now(D.timezone.utc)-D.timedelta(hours=6)).strftime('%Y-%m-%d');BE=.5373
print('POD board',B.get('asof'),'today',T)
for sp in('nfl','nba'):
  X=B['sports'][sp];R=X['rows'];s=X.get('star') or {};print('POD',sp,'| games listed',len(X['games']),'| star says day',s.get('d'),'games today',s.get('on'),'pick',bool(s.get('cur')),'| lines by day',dict(C.Counter(r['d'] for r in R)))
  P=[r for r in R if r['d']==T and not r.get('tm')];far={r['g'] for r in R if r.get('tm') and r['m']=='Spread' and abs(r['l'])>=12} if sp=='nba' else set()
  S=[('player lines today',lambda r:True),('3+ sportsbooks and a price',lambda r:r['n']>=3 and r['om']),('over at 60% or better',lambda r:r['f']>=.6),('pays 1.25x to 1.95x',lambda r:1.25<=r['om']*1.87<=1.951),('price worth .90 or better',lambda r:r['f']*r['om']/BE>=.90),('no injury, weather or touchdown flag',lambda r:not any(r.get(k) for k in('q','z','td','tm','pd','sk','wx','tp','ru','cu'))),('not a regular with a 12+ spread',lambda r:not(r['g'] in far and r.get('sn') and st.mean(r['sn'])>=26))]
  Z=P
  for n,f in S:Z=[r for r in Z if f(r)];print('POD  ',sp,n,len(Z))
  Q=[r for r in P if r['n']>=3 and r['om'] and r['f']>=.6]
  if Q:print('POD  ',sp,'the 60 percent overs: best worth %.3f'%max(r['f']*r['om']/BE for r in Q),'| paying under 1.25x',sum(r['om']*1.87<1.25 for r in Q),'| worth under .90',sum(r['f']*r['om']/BE<.9 for r in Q))
  Q=[r['f'] for r in P if r['n']>=3 and r['om']];print('POD  ',sp,'highest over chance %.1f'%(100*max(Q)) if Q else 'no lines')
