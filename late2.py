"""Second look at late posted players: catching unders, are they real? Totals only. python late2.py"""
import os
HERE0=os.path.dirname(os.path.abspath(__file__));exec(open(HERE0+'/early.py').read().split('\nimport itertools')[0])
FULL=lambda mk:not('@' in mk or 'td' in mk or 'sacks' in mk or 'interception' in mk or 'targets' in mk)
post=collections.defaultdict(float)
for gid,g in U.items():
  for p,mk,seg in g['r']:
    if seg and FULL(mk):post[gid,key(p)]=max(post[gid,key(p)],max(z[0] for z in seg))
NK=lambda x:post.get((x['g'],key(x['p'])),0) or max(z[0] for z in x['seg'])
tm=lambda x:(PLAY.get(('nfl',x['p']),{}).get(x['d']) or [None]*4)[3]
team=collections.defaultdict(dict)
XX=[x for x in X if FULL(x['mk']) and x['seg']]
for x in XX:team[x['g'],tm(x)][x['p']]=NK(x)
def loads(x):  # his work that day against his last 4 games
  c=STAT.get(('nfl','player_rush_attempts',x['p']),{});r=STAT.get(('nfl','player_receptions',x['p']),{});D=[z for z in sorted(PLAY.get(('nfl',x['p']),{})) if z<x['d']][-4:]
  return (c.get(x['d'],0)+r.get(x['d'],0),st.mean(c.get(z,0)+r.get(z,0) for z in D)) if len(D)>2 else None
EK={(x['g'],x['p'],x['mk']):k for k,(x,_,_) in enumerate(E)}
B=[]
for x in XX:
  sg=x['seg'];f=sg[0];t=NK(x);oth=[v for p,v in team[x['g'],tm(x)].items() if p!=x['p']]
  if len(oth)<3:continue
  gap=st.median(oth)-t;own=t-max(z[0] for z in sg);pt=lambda h:at(sg,h) or f
  B.append(dict(x=x,g=x['g'],p=x['p'],d=x['d'],mk=x['mk'],t=t,gap=gap,own=own,f=f,h=pt(max(0,f[0]-.5)),l=sg[-1]))
def side(b,w,s):
  z=b[w];l=z[1];o,u=(z[2],z[3]) if w!='l' else (z[4],z[5])
  if not o or not u or b['x']['a']==l:return None
  m=slipx(o,u)[s=='u']
  return (int((b['x']['a']>l)==(s=='o')),1/(1.866*m),1.866*m) if m else None
def row(n,R):
  if len(R)<25:print(f"LK {n:44} {len(R)} bets, too few");return
  for w,wn in(('f','first number'),('l','last number')):
    o=[]
    for s in 'ou':
      G=collections.defaultdict(list)
      for b in R:
        z=side(b,w,s)
        if z:G[b['g']].append(z)
      v=list(G.values());A=[z for q in v for z in q]
      if not A:continue
      bk=sorted((lambda q:sum(z[0]*z[2] for c in q for z in c)/sum(map(len,q)))(random.choices(v,k=len(v))) for _ in range(500))
      ds=sorted(G,key=lambda g:KO[g]);h=len(ds)//2;hh=[(lambda a:round(st.mean(z[0]*z[2] for z in a),2) if len(a)>9 else '-')([z for g in q for z in G[g]]) for q in(ds[:h],ds[h:])]
      o.append(f"{'over' if s=='o' else 'under'} {100*st.mean(z[0] for z in A):.1f} hit, {100*st.mean(z[1] for z in A):.1f} needed, back {st.mean(z[0]*z[2] for z in A):.2f} [{bk[25]:.2f} {bk[-26]:.2f}] halves {hh[0]} {hh[1]}")
    print(f"LK {n:44} {wn:12} {len(R)} bets {len({(b['g'],b['p']) for b in R})} players {len({b['g'] for b in R})} games | "+' | '.join(o))

LATE=lambda b,h:b['gap']>=h
C=lambda b:'recep' in b['mk'] and 'rush' not in b['mk'] and 'longest' not in b['mk'] or b['mk']=='player_reception_longest'
Ca=[b for b in B if C(b)];Lt=[b for b in Ca if LATE(b,24)];On=[b for b in Ca if b['gap']<12]
print('LK how the player counts as having played: late, day in his game list',sum(b['d'] in PLAY.get(('nfl',b['p']),{}) for b in Lt),'of',len(Lt))
import urllib.request
SNP={}
try:
  sc=pd.read_parquet('https://github.com/nflverse/nflverse-data/releases/download/snap_counts/snap_counts_2026.parquet');print('LK snaps file',len(sc),'weeks',sc.week.max())
  sch=pd.read_csv('https://github.com/nflverse/nfldata/raw/master/data/games.csv');gd=dict(zip(sch.game_id,sch.gameday))
  for r in sc.itertuples():SNP[key(r.player),str(gd.get(r.game_id,''))]=(r.offense_snaps,r.offense_pct)
except Exception as e:print('LK snaps failed',type(e).__name__)
sn=lambda b:SNP.get((key(b['p']),b['d']))
def zero(n,R):
  P={(b['g'],b['p']):b for b in R};z=[b for b in R if b['x']['a']==0];s=[sn(b) for b in P.values()];k=[q for q in s if q]
  print(f"LK CHECK {n}: {len(R)} bets, {len(P)} players, finished on zero {100*len(z)/max(1,len(R)):.0f}% of bets, snap count found {len(k)}, with no offense snaps {sum(q[0]==0 for q in k)}, middle share of snaps {100*st.median(q[1] for q in k) if k else 0:.0f}%, middle number yards {st.median([b['f'][1] for b in R if b['mk']=='player_reception_yds'] or [0])}")
zero('late',Lt);zero('on time',On)
ok=lambda b:(sn(b) or (0,0))[0]>0
row('catching, late 24 h+',Lt);row('catching, late, snaps confirmed',[b for b in Lt if ok(b)]);row('catching, late, NO snaps found',[b for b in Lt if not ok(b)])
row('catching, on time',On);row('catching, on time, snaps confirmed',[b for b in On if ok(b)])
row('catching, late, finished above zero only',[b for b in Lt if b['x']['a']>0])
Lt=[b for b in Lt if ok(b)];On=[b for b in On if ok(b)]
for n,m in(('receptions','player_receptions'),('receiving yards','player_reception_yds'),('longest catch','player_reception_longest')):
  for w,R in(('late',Lt),('on time',On)):row(n+', '+w,[b for b in R if b['mk']==m])
for lo,hi in((0,10),(10,20),(20,35),(35,60),(60,200)):
  for w,R in(('late',Lt),('on time',On)):row(f'receiving yards number {lo} to {hi}, {w}',[b for b in R if b['mk']=='player_reception_yds' and lo<=b['f'][1]<hi])
for ps in('RB','WR','TE'):
  for w,R in(('late',Lt),('on time',On)):row(f'{ps} catching, {w}',[b for b in R if b['x']['pos']==ps])
def share(b):
  V=[SNP[key(b['p']),z][1] for z in sorted(PLAY.get(('nfl',b['p']),{})) if z<b['d'] and (key(b['p']),z) in SNP][-4:];return st.mean(V) if len(V)>1 else None
for lab,lo,hi in(('under 35% of snaps lately',0,.35),('35 to 60%',.35,.6),('60%+',.6,2)):
  for w,R in(('late',Lt),('on time',On)):row(f'{lab}, {w}',[b for b in R if share(b) is not None and lo<=share(b)<hi])
# against the sportsbooks, last look
for w,R in(('late',Lt),('on time',On)):
  o=[]
  for b in R:
    k=EK.get((b['g'],b['p'],b['mk']));r=rowof(k,KO[b['g']]-300,'u') if k is not None else None
    if r:o.append(r)
  if o:
    print(f"LK BOOKS {w}, unders with 3+ books just before kickoff: {len(o)}, said {100*st.mean(r['f'] for r in o):.1f}, hit {100*st.mean(r['y'] for r in o):.1f}, back {st.mean(r['y']*r['dec'] for r in o)/1.87*1.866:.2f}")
    for lo,hi in((0,.9),(.9,.97),(.97,9)):
      q=[r for r in o if lo<=r['raw']<hi]
      if len(q)>9:print(f"LK BOOKS   worth {lo} to {hi}: {len(q)}, said {100*st.mean(r['f'] for r in q):.1f}, hit {100*st.mean(r['y'] for r in q):.1f}, back {st.mean(r['y']*r['dec'] for r in q)/1.87*1.866:.2f}")
none=[b for b in Lt if b['mk'] and (b['g'],b['p'],b['mk']) not in EK];row('late, never had 3 books',none);row('late, had 3 books at some point',[b for b in Lt if (b['g'],b['p'],b['mk']) in EK])
WK=collections.defaultdict(list)
for b in Lt:
  z=side(b,'f','u')
  if z:WK[pd.Timestamp(b['d']).isocalendar()[1]].append(z)
for w,v in sorted(WK.items()):print(f"LK WEEK {w}: {len(v)} bets, hit {100*st.mean(z[0] for z in v):.0f}, back {st.mean(z[0]*z[2] for z in v):.2f}")
