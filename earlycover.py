"""What earlier-in-the-day sportsbook prices do we already hold for the NBA? Counts and price moves only: no results opened, no names, lines or prices printed, nothing asked from any provider. The frozen who-moved log is not read."""
import collections,gzip,json,re,subprocess,statistics as st
import pandas as pd
from common import unlock
g_=lambda *a:subprocess.run(['git',*a],capture_output=True,check=True).stdout
def br(b,f):g_('fetch','-q','--depth','1','origin',b);return json.loads(gzip.decompress(unlock(json.loads(g_('show','FETCH_HEAD:'+f)))))
SKIP={'underdog','underdog_predict','kalshi','polymarket','polymarket_us','rebet','fliff','thrillzz','onyx','prophetx','prizepicks','betr','sleeper'}
GR={'elabet':'bet99','sevenbet':'bet99','sportzino':'bet99','lowvig':'betonlineag','jazzsports':'heritage','ballybet':'betrivers','unibet':'betrivers','betparx':'betrivers','courtside':'draftkings','dst_propbuilder':'betonlineag'}
CORE={'player_points','player_rebounds','player_assists','player_threes'}
ip=lambda a:100/(a+100) if a>0 else -a/(100-a);day=lambda t:str(pd.Timestamp(t).tz_convert('America/New_York').date());pct=lambda v,q:sorted(v)[int(q*(len(v)-1))]
H=(24,12,10,8,6,4,3,2,1,.5,0)
def study(nm,G,ud):  # G: game -> (start, {(player, stat): {book: [[hours before, number, chance]...]}})
  D=collections.defaultdict(lambda:collections.defaultdict(set));N=collections.Counter();T=collections.defaultdict(list);F=collections.defaultdict(list);C=collections.Counter();tip=[];first=[]
  for g,(t,P) in G.items():
    d=day(t);tip.append(pd.Timestamp(t).tz_convert('America/Chicago').hour)
    for k,B in P.items():
      B={GR.get(b,b):s for b,s in B.items() if b not in SKIP}
      if len(B)>=3:N['props ever with 3+ books']+=1;first.append(sorted((s[0][0] for s in B.values()),reverse=True)[2])
      at={}
      for h in H:
        q={}
        for b,s in B.items():
          z=next((x for x in reversed(s) if x[0]>=h),None)
          if z:q[b]=z[1:]
        nums=collections.defaultdict(list);[nums[l].append(f) for l,f in q.values()]
        top=max(nums,key=lambda l:(len(nums[l]),-abs(st.median(nums[l])-.5)),default=None)
        if len(q)>=3:C[h,'any']+=1
        if top is not None and len(nums[top])>=3:C[h,'same']+=1;C[h,'core']+=k[1] in CORE;D[h]['p'].add((g,k[0]));D[h]['d'].add(d);at[h]=(top,st.median(nums[top]),{b for b in q})
      if 0 in at:
        for h in H[:-1]:
          if h in at:
            T[h].append((at[h][0]==at[0][0],abs(at[h][1]-at[0][1]) if at[h][0]==at[0][0] else None,abs(at[h][0]-at[0][0])/max(1,at[0][0]),k[1] in CORE))
  days={day(t) for t,_ in G.values()};print(f'EC {nm}: games {len(G)}, days {len(days)} from {min(days)} to {max(days)}, props with 3+ books at some time {N["props ever with 3+ books"]}, 3rd book first seen, hours before: middle {pct(first,.5):.1f}, a quarter by {pct(first,.75):.1f}, three quarters by {pct(first,.25):.1f}')
  print('EC   tips by Central hour',dict(sorted(collections.Counter(tip).items())))
  for h in H:
    v=T.get(h) or [];same=[x[1] for x in v if x[0]]
    print(f'EC   {h:>4} h before | 3+ books on any number {C[h,"any"]}, on the same number {C[h,"same"]} (points, rebounds, assists, threes {C[h,"core"]}) | player games {len(D[h]["p"])}, days {len(D[h]["d"])}'+(f' | later at the start: number moved {100*(1-sum(x[0] for x in v)/len(v)):.0f}%, chance moved 2+ points on the same number {100*sum(x>=.02 for x in same)/len(same):.0f}%, middle move {100*pct(same,.5):.1f}, 90th {100*pct(same,.9):.1f}' if v else ''))
M=br('nbapast','moves.json');G={}
for g,v in M.items():
  if not v.get('b') or not v.get('t'):continue
  P=collections.defaultdict(dict)
  for p,mk,b,seg in v['b']:
    if '@' not in mk and mk.startswith('player_') and seg:P[p,mk][b]=seg
  G[g]=(v['t'],P)
study('archive, number changes, full history',G,0);Z1=set(G)
C_=br('clockpast','clockpast/nba.json') if 1 else {};G={}
for g,v in C_.items():
  P=collections.defaultdict(dict)
  for b,mk,p,seg in v['r']:
    s=[[-z[0]/3600,z[1],ip(z[2])/(ip(z[2])+ip(z[3]))] for z in seg if z[1]%1 and 1<=ip(z[2])+ip(z[3])<1.2]
    if s and mk.startswith('player_'):P[p,mk][b]=s
  G[g]=(v['t'],P)
study('to the second, every price change, last 24 hours',G,0);print('EC games in both',len(Z1&set(G)),'only archive',len(Z1-set(G)),'only to the second',len(set(G)-Z1))
c=br('nbapast','close.json');E=[g for g,v in c.items() if v.get('r')];print('EC closing lines only',len(E),'games, days',len({day(c[g]["t"]) for g in E}),'| of those with any earlier price',len(set(E)&(Z1|set(G))))
