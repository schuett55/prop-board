"""ONE request (Matt's yes, Dec 31, 2026, 5:28 PM): can PropLine's live answer tell an unchanged line that is up from one that is stale or gone? Every NBA game at once. Counts only, nothing saved."""
import collections,time,urllib.request,urllib.parse,json,sys,gzip
from datetime import datetime
import common as K
MK='player_points,player_rebounds,player_assists,player_threes,player_steals,player_blocks,player_turnovers,player_points_rebounds_assists,player_points_rebounds,player_points_assists,player_rebounds_assists,player_blocks_steals';n=[0];op=urllib.request.urlopen
def once(*a,**k):
  n[0]+=1
  if n[0]>1:raise SystemExit('FE a second request was stopped')
  return op(*a,**k)
urllib.request.urlopen=once;t0=time.time();D=K.api('/sports/basketball_nba/odds',ok404=True,markets=MK,bookmakers=K.BOOKS) or [];now=time.time();T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
print('FE requests made',n[0],'| seconds',round(now-t0,1),'| left today',K.LEFT[0],'| games',len(D),'| hours to tip',sorted({round((T(e['commence_time'])-now)/3600,1) for e in D}))
C=collections.Counter();B=collections.defaultdict(collections.Counter);age=collections.defaultdict(list);L=collections.defaultdict(lambda:collections.defaultdict(dict))
for e in D:
  h=(T(e['commence_time'])-now)/3600
  if h<=0:C['games already started, left out']+=1;continue
  C['games']+=1
  for b in e.get('bookmakers') or []:
    for m in b['markets']:
      if m.get('period') or (m.get('line_type') or 'main')!='main' or not m['key'].startswith('player_'):continue
      sus=bool(m.get('suspended_at'));up=T(m['last_update']) if m.get('last_update') else None
      for o in m['outcomes']:
        if o.get('name') not in('Over','Under') or o.get('point') is None:continue
        c=B[b['key']];c['quotes']+=1;s=T(o['last_seen_at']) if o.get('last_seen_at') else None;ch=T(o['last_change_at']) if o.get('last_change_at') else None
        c['no last seen time']+=s is None;c['market marked suspended']+=sus
        if s is None:continue
        a=now-s;age[b['key']].append(a);old=up is not None and s<up-1;fresh=a<=300 and not sus and not old;c['PROVEN UP: seen within 5 min']+=fresh;c['missed its market\'s latest delivery']+=old;c['seen 5 to 60 min ago']+=300<a<=3600;c['seen over an hour ago']+=a>3600;c['proven up and unchanged for 1+ hour']+=fresh and ch is not None and now-ch>=3600;c['has a multiplier']+=o.get('payout_multiplier') is not None
        L[e['id'],o.get('description'),m['key']][b['key'],o['point']][o['name']]=fresh
for b in sorted(B,key=lambda b:-B[b]['quotes']):a=sorted(age[b]);print('FE',b,{k:v for k,v in B[b].items() if v},'| age in seconds: middle',round(a[len(a)//2]) if a else None,'90th',round(a[int(.9*(len(a)-1))]) if a else None)
A=sum((B[b] for b in B if b!='underdog'),collections.Counter());print('FE sportsbooks together',dict(A),f"| proven {100*A['PROVEN UP: seen within 5 min']/max(1,A['quotes']):.1f}%")
q=p3=0
for k,v in L.items():
  pts=collections.Counter(pt for (b,pt),s in v.items() if b!='underdog' and len(s)==2);ok=collections.Counter(pt for (b,pt),s in v.items() if b!='underdog' and len(s)==2 and all(s.values()))
  q+=any(x>=3 for x in pts.values());p3+=any(x>=3 for x in ok.values())
print('FE lines with 3+ sportsbooks on a number',q,'| of those, with 3+ proven up on it',p3,f'{100*p3/max(1,q):.1f}%');print('FE',dict(C))
