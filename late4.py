"""Stand-in for late posted players on 2024, 2025 and 2026: small receiving numbers few sportsbooks bothered to post. Totals only. python late4.py"""
import collections,statistics as st,random,re,unicodedata,pandas as pd,lastyear as LY,past as PAST
rnd=random.Random(2);NV='https://github.com/nflverse/nflverse-data/releases/download/';ip=lambda a:100/(a+100) if a>0 else -a/(-a+100)
key=lambda n:re.sub(r'(jr|sr|ii|iii|iv)$','',re.sub('[^a-z ]','',unicodedata.normalize('NFKD',str(n)).encode('ascii','ignore').decode().lower()).strip()).replace(' ','')
G=LY.games();g=G.set_index('game_id');SN={};ST={};HS=collections.defaultdict(list)
for y in(2024,2025,2026):
  for r in pd.read_parquet(NV+f'snap_counts/snap_counts_{y}.parquet').itertuples():
    SN[r.game_id,key(r.player)]=(r.offense_snaps,r.offense_pct,r.position);HS[y,key(r.player)].append((r.week,r.offense_pct))
  for r in pd.read_parquet(NV+f'stats_player/stats_player_week_{y}.parquet').itertuples():ST[y,r.week,key(r.player_display_name)]=(r.receptions or 0,r.receiving_yards or 0,r.position)
print('LK snaps',len(SN),'stats',len(ST));P=collections.defaultdict(dict);GR={'espnbet':'thescorebet','hardrockbet':'hardrock'}
M={'player_receptions':0,'player_reception_yds':1}
for i,v in LY.load().items():
  for p,n,m,b,l,o,u,t in v:
    if m in M and n and l is not None and o and u:P[i,key(n),m].setdefault(GR.get(b,b),(l,ip(o)/(ip(o)+ip(u))))
IX={(LY.NICK[r.away_team],LY.NICK[r.home_team],r.gameday):r.Index for r in g.itertuples()}
for v in PAST.load()['g'].values():
  i=IX.get((v['a'].split()[-1],v['h'].split()[-1],pd.Timestamp(v['t']).tz_convert('America/New_York').strftime('%Y-%m-%d')))
  if not i:continue
  for b,m,p,l,o,u in v.get('r') or []:
    if m in M and b!='underdog' and l is not None and o and u:P[i,key(p),m].setdefault(b,(l,ip(o)/(ip(o)+ip(u))))
NB=collections.defaultdict(set)
for (i,k,m),q in P.items():NB[i]|=set(q)
R=[];nos=0
for (i,k,m),q in P.items():
  s=SN.get((i,k));r=g.loc[i]
  if not s or s[0]<=0:nos+=1;continue
  a=(ST.get((r.season,r.week,k)) or (0,0,s[2]));l=st.median_low([z[0] for z in q.values()]);f=st.median(z[1] for z in q.values() if z[0]==l) if any(z[0]==l for z in q.values()) else None
  if f is None or a[M[m]]==l:continue
  h=[z for w,z in HS[r.season,k] if w<r.week][-4:]
  R.append(dict(g=i,s=r.season,m=m,l=l,f=1-f,y=int(a[M[m]]<l),n=len(q),big=len(NB[i]),pos=s[2],h=st.mean(h) if len(h)>1 else None))
print('LK rows',len(R),'left out, no snaps',nos)
def row(n,q):
  if len(q)<25:return print('LK',n,'few',len(q))
  D=collections.defaultdict(list);[D[r['g']].append(r['y']-r['f']) for r in q];v=list(D.values());b=sorted((lambda c:sum(map(sum,c))/sum(map(len,c)))(rnd.choices(v,k=len(v))) for _ in range(300))
  print(f"LK {n:52} {len(q):5} unders said {100*st.mean(r['f'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f} gap {100*st.mean(r['y']-r['f'] for r in q):+.1f} [{100*b[15]:+.1f} {100*b[-16]:+.1f}] | "+' '.join(f"{y} {100*st.mean(r['y']-r['f'] for r in z):+.1f} ({len(z)})" for y in(2024,2025,2026) for z in [[r for r in q if r['s']==y]] if z))
for m,cut in(('player_reception_yds',10),('player_receptions',1)):
  A=[r for r in R if r['m']==m and r['big']>=4]
  for w,c in(('all',lambda r:1),('small number',lambda r:r['l']<cut)):
    for nn,d in(('1 or 2 books',lambda r:r['n']<=2),('3 or 4 books',lambda r:3<=r['n']<=4),('5+ books',lambda r:r['n']>=5)):row(f"{m[7:]} {w}, {nn}",[r for r in A if c(r) and d(r)])
  for ps in(('TE',),('RB','FB','HB'),('WR',)):
    row(f"{m[7:]} small, {ps[0]}",[r for r in A if r['l']<cut and r['pos'] in ps]);row(f"{m[7:]} small, {ps[0]}, 1 or 2 books",[r for r in A if r['l']<cut and r['pos'] in ps and r['n']<=2])
  row(f"{m[7:]} small, TE or RB, under 45% of snaps lately, 1 or 2 books",[r for r in A if r['l']<cut and r['pos'] in('TE','RB','FB','HB') and r['h'] is not None and r['h']<.45 and r['n']<=2])
