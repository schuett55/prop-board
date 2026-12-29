"""Read only research (Dec 29, 2026, 12:25 PM): every price change by Underdog and 11 sportsbooks, to the second, for finished games of the last 30 days. One request a game. Locked, in the "clockpast" branch. Counts only."""
import os,json,gzip,time,collections
from datetime import datetime,timezone,timedelta
from concurrent.futures import ThreadPoolExecutor
from common import api,lock,unlock,LEFT,BOOKS
import nbapast,hist
FLOOR=2300;T=hist.T;NOW=datetime.now(timezone.utc)
F=lambda s:f'clockpast/{s}.json'
def load(s):return json.loads(gzip.decompress(unlock(json.load(open(F(s)))))) if os.path.exists(F(s)) else {}
def save(s,D):
  os.makedirs('clockpast',exist_ok=True);json.dump(lock(gzip.compress(json.dumps(D,separators=(',',':')).encode())),open(F(s),'w'));print(s,'saved',len(D),'games, MB',round(os.path.getsize(F(s))/1e6,1))
def compact(d):
  t0=T(d['commence_time']).timestamp();R=[];SE=[]
  for b in d.get('bookmakers') or []:
    Q=collections.defaultdict(list)
    for m in b['markets']:
      if m.get('period') or (m.get('line_type') or 'main')!='main':continue
      for o in m['outcomes']:
        if o['name'] not in('Over','Under'):continue
        k=(o.get('description') or '',m['key'])
        for s in o.get('snapshots') or []:
          t=T(s['recorded_at']).timestamp()-t0
          if s.get('point') is None or s.get('price') is None or t>30:continue
          Q[k].append((t,o['name'][0],s['point'],s['price']))
    for (p,mk),q in Q.items():
      st={};seg=[]
      for t,n,pt,pr in sorted(q):
        st[n]=(pt,pr)
        if len(st)==2 and st['O'][0]==st['U'][0]:
          z=[round(t),pt,st['O'][1],st['U'][1]]
          if seg and seg[-1][0]==z[0]:seg[-1]=z
          elif not seg or seg[-1][1:]!=z[1:]:seg.append(z)
      a=[z for z in seg if z[0]<-86400];seg=a[-1:]+[z for z in seg if z[0]>=-86400]
      if seg:R.append([b['key'],mk,p,seg])
  return dict(t=d['commence_time'],a=d['away_team'],h=d['home_team'],r=R)
def run(s,key,I,MK):
  D=load(s);t0=time.time();W=[i for i in I if i not in D]
  def one(i):
    if time.time()-t0>2700 or (LEFT[0] is not None and LEFT[0]<=FLOOR):return i,None
    try:
      d=api(f'/sports/{key}/events/{i}/odds/history',ok404=True,bookmakers=BOOKS,markets=MK,changes_only='true',relative_from='-24h',relative_to='1m');return i,compact(d) if d else None
    except Exception as e:print('skipped',type(e).__name__);return i,None
  with ThreadPoolExecutor(8) as P:
    for i,c in P.map(one,W):
      if c and c['r']:D[i]=c
  save(s,D);print('CLKP',s,'wanted',len(W),'have',len(D),'minutes',round((time.time()-t0)/60,1),'left',LEFT[0],flush=True)
if __name__=='__main__':
  ok=lambda t:NOW-timedelta(days=30)<T(t)<NOW-timedelta(hours=5)
  run('nba','basketball_nba',[str(i) for i,t in nbapast.ids() if ok(t)],nbapast.MK)
  run('nfl','football_nfl',[str(i) for i,t in hist.ids() if ok(t)],hist.MK)
  N={}
  for s,key in(('nba','basketball_nba'),('nfl','football_nfl')):
    for w in('injuries','lineups'):
      d=api(f'/sports/{key}/{w}/history',ok404=True,days=33) or {};N[s+w]=d.get('changes') or [];print('CLKP news',s,w,len(N[s+w]),'back to',min((c['changed_at'] for c in N[s+w]),default='-')[:10],'cut short',d.get('truncated'))
  save('news',N)
