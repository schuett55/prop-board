"""Prices and news for movestudy.py. One request a game, only finished games from Dec 30, 2026 on that are not saved yet. Locked, in the movelog branch. Counts only."""
import os,json,gzip,time,glob
from datetime import datetime,timezone,timedelta
from concurrent.futures import ThreadPoolExecutor
from common import api,lock,unlock,LEFT,BOOKS
import nbapast,hist,clockpull
FLOOR=1800;T=hist.T;NOW=datetime.now(timezone.utc);FIRST=datetime(2026,12,30,6,tzinfo=timezone.utc)
rd=lambda f:json.loads(gzip.decompress(unlock(json.load(open(f)))))
def wr(f,D):os.makedirs('movelog',exist_ok=True);json.dump(lock(gzip.compress(json.dumps(D,separators=(',',':')).encode())),open(f,'w'))
def raw(s):
  o={}
  for f in sorted(glob.glob(f'movelog/raw-{s}-*.json')):o.update(rd(f))
  return o
def news():return rd('movelog/news.json') if os.path.exists('movelog/news.json') else {}
def old_ids():return set(clockpull.load('nba'))|set(clockpull.load('nfl'))
def seen(d):  # when Underdog's lines were last seen, and when a whole bet type was pulled
  t0=T(d['commence_time']).timestamp();S=[];X=[];z=lambda x:round(T(x).timestamp()-t0)
  for b in d.get('bookmakers') or []:
    if b['key']!='underdog':continue
    for m in b['markets']:
      if m.get('period') or (m.get('line_type') or 'main')!='main':continue
      ps={o.get('description') or '' for o in m['outcomes']}
      for q in m.get('suspensions') or []:X.append([m['key'],ps.copy().pop() if len(ps)==1 else None,z(q['suspended_at']),z(q['reopened_at']) if q.get('reopened_at') else 10**9])
      for o in m['outcomes']:
        if o['name'] in('Over','Under') and o.get('last_seen_at'):
          for pt in {q['point'] for q in o.get('snapshots') or [] if q.get('point') is not None}:S.append([m['key'],o.get('description') or '',pt,o['name'][0].lower(),z(o['last_seen_at'])])
  return dict(seen=S,pulled=X)
def pull(s,key,I,MK,H):
  have=set(raw(s))|H;W=[i for i in I if i not in have];D={}
  def one(i):
    if LEFT[0] is not None and LEFT[0]<=FLOOR:return i,None
    d=api(f'/sports/{key}/events/{i}/odds/history',ok404=True,bookmakers=BOOKS,markets=MK,changes_only='true',relative_from='-24h',relative_to='1m');return i,dict(clockpull.compact(d),**seen(d)) if d else None
  with ThreadPoolExecutor(6) as P:
    for i,c in P.map(one,W):
      if c and c['r']:D[i]=c
  if D:wr(f"movelog/raw-{s}-{NOW:%Y%m%d%H}.json",D)
  print('MSP',s,'wanted',len(W),'saved',len(D),'left',LEFT[0],flush=True)
def rekey(old='227ddfd74bd7',new='c0891dfaec3d'):  # once, Jan 1, 2027: an EMPTY log moves to the new fingerprint and keeps both. See Changes in METHOD.md
  f='movelog/log.json'
  if not os.path.exists(f):return
  L=rd(f)
  if L['fp']==new:return
  if L['fp']!=old or L['rows'] or L['games']:raise SystemExit('MSP STOPPED: the log is not the empty one this change was approved for')
  L['fp_history']=[dict(fp=old,until='2027-01-01',rows=0,games=0),dict(fp=new,since='2027-01-01',why='collect step kept its own names, no rule changed')];L['fp']=new;wr(f,L);print('MSP empty log moved from',old,'to',new,flush=True)
if __name__=='__main__':
  rekey()
  ok=lambda t:FIRST<=T(t)<NOW-timedelta(hours=6);N=news();H=old_ids();k=lambda c:json.dumps(c,sort_keys=True)
  for s,key in(('nba','basketball_nba'),('nfl','football_nfl')):  # the feed keeps only the newest 2,000 changes, so this runs twice a week
    for w in('injuries','lineups'):
      n=[{x:c.get(x) for x in('player_name','team','team_abbr','old_status','new_status','old_role','new_role','changed_at','source_updated_at')} for c in (api(f'/sports/{key}/{w}/history',ok404=True,days=8) or {}).get('changes') or []];o=N.get(s+w) or [];had={k(c) for c in o};gap=bool(o and n and min(c['changed_at'] for c in n)>max(c['changed_at'] for c in o));N[s+w]=o+[c for c in n if k(c) not in had];print('MSP news',s,w,'new',len(N[s+w])-len(o),'total',len(N[s+w]),'back to',min((c['changed_at'] for c in n),default='-')[:16],'GAP' if gap else '')
  wr('movelog/news.json',N)
  pull('nba','basketball_nba',[str(i) for i,t in nbapast.ids() if ok(t)],nbapast.MK,H)
  pull('nfl','football_nfl',[str(i) for i,t in hist.ids() if ok(t)],hist.MK,H)
