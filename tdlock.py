"""True locks (his ask, Dec 28, 2026, 9:21 PM: "like a Gibbs touchdown", stacked to 3x and higher). Players the books make likely to score, and favorites to win, alone and together, 2024 to 2026. Totals only. python tdlock.py"""
import collections,statistics as st,random,itertools,re,unicodedata,pandas as pd,lastyear as LY,past as PAST
rnd=random.Random(2);NV='https://github.com/nflverse/nflverse-data/releases/download/';ip=lambda a:100/(a+100) if a>0 else -a/(-a+100)
key=lambda n:re.sub(r'(jr|sr|ii|iii|iv)$','',re.sub('[^a-z ]','',unicodedata.normalize('NFKD',str(n)).encode('ascii','ignore').decode().lower()).strip()).replace(' ','')
G=LY.games();E=LY.load();O=PAST.load()['g'];ST={}
for y in(2024,2025,2026):
  d=pd.read_parquet(NV+f'stats_player/stats_player_week_{y}.parquet')
  for r in d.itertuples():ST[y,r.week,key(r.player_display_name)]=(int((r.rushing_tds or 0)+(r.receiving_tds or 0)+(getattr(r,'special_teams_tds',0) or 0)>0),r.position,r.team,(r.carries or 0)+(r.targets or 0))
print('LK stats',len(ST));P=collections.defaultdict(lambda:collections.defaultdict(list));NK={v:k for k,v in LY.NICK.items()};g=G.set_index('game_id')
for i,v in E.items():
  for p,n,m,b,l,o,u,t in v:
    if m=='player_anytime_td' and n and o is not None and l in(None,.5):P[i][key(n)].append((b,o))
IX={(r.season,LY.NICK[r.away_team],LY.NICK[r.home_team],r.gameday):r.Index for r in g.itertuples()}
for v in O.values():
  for r in v.get('r') or []:
    if r[1]=='player_anytime_td' and r[4] is not None and r[3] in(None,.5) and r[0]!='underdog':
      d=(pd.Timestamp(v['t']).tz_convert('America/New_York')).strftime('%Y-%m-%d');i=IX.get((2026,v['a'].split()[-1],v['h'].split()[-1],d))
      if i:P[i][key(r[2])].append((r[0],r[4]))
TD=[];ML=[]
for i,Q in P.items():
  r=g.loc[i]
  for k,v in Q.items():
    q=dict(v);s=ST.get((r.season,r.week,k))
    if len(q)>=3 and s and s[3]>0:
      f=st.median(ip(o)*.95 for o in q.values());fav=r.spread_line if s[2]==r.home_team else -r.spread_line
      if f>=.35:TD.append(dict(g=i,d=r.gameday,y=s[0],f=f,x=st.median(1/ip(o) for o in q.values()),k='td',s=r.season,pos=s[1],fav=fav,t=s[2],p=k))
for r in G.itertuples():
  if r.home_moneyline!=r.home_moneyline or r.home_score==r.away_score:continue
  a,h=ip(r.away_moneyline),ip(r.home_moneyline);f=h/(a+h);w=r.home_score>r.away_score
  for q,y,t in((f,w,r.home_team),(1-f,not w,r.away_team)):
    if q>.5:ML.append(dict(g=r.game_id,d=r.gameday,y=int(y),f=q,x=.961/q,k='ml',s=r.season,t=t,p=t))
ci=lambda v:(lambda b:f'[{b[10]:.2f} {b[-11]:.2f}]')(sorted(st.mean(rnd.choices(v,k=len(v))) for _ in range(300)))
def leg(n,q):
  if len(q)<20:return print('LK TD',n,'few',len(q))
  v=[r['y']*r['x'] for r in q];print(f"LK TD {n}: {len(q)} said {100*st.mean(r['f'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f} pays {st.mean(r['x'] for r in q):.2f} back {st.mean(v):.2f} {ci(v)} | "+' '.join(f"{y} {100*st.mean(r['y'] for r in z):.0f}% {st.mean(r['y']*r['x'] for r in z):.2f} ({len(z)})" for y in(2024,2025,2026) for z in [[r for r in q if r['s']==y]] if len(z)>7))
for a,b in((.35,.45),(.45,.5),(.5,.55),(.55,.6),(.6,.65),(.65,.9)):leg(f'{a} to {b}',[r for r in TD if a<=r['f']<b])
T5=[r for r in TD if r['f']>=.5];leg('50+ all',T5);leg('55+ all',[r for r in TD if r['f']>=.55]);leg('50+ running back',[r for r in T5 if r['pos']=='RB']);leg('50+ receiver or tight end',[r for r in T5 if r['pos'] in('WR','TE')]);leg('50+ quarterback',[r for r in T5 if r['pos']=='QB'])
leg('50+ back, favored by 7+',[r for r in T5 if r['pos']=='RB' and r['fav']>=7]);leg('50+ back, favored by 3 to 6.5',[r for r in T5 if r['pos']=='RB' and 3<=r['fav']<7]);leg('50+ back, not favored by 3',[r for r in T5 if r['pos']=='RB' and r['fav']<3]);leg('GIBBS alone',[r for r in TD if r['p']=='jahmyrgibbs'])
M={(r['g'],r['t']):r['y'] for r in ML};z=[r for r in T5 if (r['g'],r['t']) in M];w=[r for r in z if M[r['g'],r['t']]];l=[r for r in z if not M[r['g'],r['t']]]
print('LK TD favorite and he scores, same game: team wins',len(w),'he scored',round(100*st.mean(r['y'] for r in w),1),'| team loses',len(l),'he scored',round(100*st.mean(r['y'] for r in l),1))
D=collections.defaultdict(list);days={r['d'] for r in TD}
for r in TD+ML:
  if r['d'] in days and r['f']>=.5:D[r['d']].append(r)
def stack(n,c,z,lo,hi,need=None):
  A=[];N=0
  for d,v in sorted(D.items()):
    if len({r['g'] for r in v})<z:continue
    N+=1;L=sorted((r for r in v if c(r)),key=lambda r:-r['f'])[:24];b=None
    for C in itertools.combinations(L,z):
      if len({r['g'] for r in C})<z or need and not need(C):continue
      x=f=1
      for r in C:x*=r['x'];f*=r['f']
      if lo<=x<=hi and (b is None or f>b[0]):b=(f,x,int(all(r['y'] for r in C)),C[0]['s'])
    if b:A.append(b)
  if len(A)<10:return print('LK 3X',n,z,'few',len(A))
  w=[a[1]*a[2] for a in A];print(f"LK 3X {n}, {z} picks, {lo} to {hi}x: {len(A)} of {N} days won {100*st.mean(a[2] for a in A):.0f}% said {100*st.mean(a[0] for a in A):.0f}% pays {st.mean(a[1] for a in A):.2f} back {st.mean(w):.2f} {ci(w)} | "+' '.join(f"{y} {sum(a[2] for a in q)} of {len(q)}" for y in(2024,2025,2026) for q in [[a for a in A if a[3]==y]]))
mx=lambda C:0<sum(r['k']=='td' for r in C)<len(C)
for z in(2,3,4):
  for lo,hi in((2.8,3.5),(3.5,5)):
    stack('favorites only',lambda r:r['k']=='ml',z,lo,hi);stack('touchdowns only',lambda r:r['k']=='td',z,lo,hi);stack('favorites + touchdowns',lambda r:True,z,lo,hi,mx)

FB=lambda r:r['k']=='td' and r['pos']=='RB' and r['fav']>=3
leg('BACK, favored by 3+, 50+',[r for r in T5 if FB(r)]);leg('BACK, favored by 3+, 55+',[r for r in T5 if FB(r) and r['f']>=.55]);leg('BACK, favored by 3+, 40 to 50',[r for r in TD if FB(r) and .4<=r['f']<.5])
for z in(2,3,4):
  for lo,hi in((2.8,3.5),(3.5,5)):
    stack('favored backs + favorites',lambda r:r['k']=='ml' or FB(r),z,lo,hi,mx);stack('ONE favored back + favorites',lambda r:r['k']=='ml' or FB(r),z,lo,hi,lambda C:sum(r['k']=='td' for r in C)==1);stack('favored backs only',FB,z,lo,hi)
