"""The app's own slips since it was built: results, early exits, snap drops, Rescue, repeats (his ask, Dec 29, 2026). Read only, totals only: no names, picks or odds. python appcheck.py"""
import io,json,zipfile,subprocess,collections,re,unicodedata,statistics as st,pandas as pd
from common import unlock
subprocess.run(['git','fetch','-q','--depth','1','origin','history'],check=True)
z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(subprocess.run(['git','show','FETCH_HEAD:history.json'],check=True,capture_output=True).stdout))))
SL=json.loads(z.read('log/slips.json'));NV='https://github.com/nflverse/nflverse-data/releases/download/'
print('LK days',dict(collections.Counter((s['sport'],s['date'],s['res'] or 'open') for s in SL)))
GR=lambda n:'Best' if n in(2,3,4,5) else 'Long shot' if n in(9,94,95) else 'Price + Hot' if n in(103,104,105) else 'Game + Players' if n in(203,204,205) else 'Shuffle' if 300<n<310 else 'Game story' if 400<n<410 else str(n)
LG=lambda n:n if n<9 else 3 if n==9 else n%10
key=lambda n:re.sub(r'(jr|sr|ii|iii|iv)$','',re.sub('[^a-z ]','',unicodedata.normalize('NFKD',str(n)).encode('ascii','ignore').decode().lower()).strip()).replace(' ','')
p=pd.read_parquet(NV+'pbp/play_by_play_2026.parquet');sn=pd.read_parquet(NV+'snap_counts/snap_counts_2026.parquet');pl=pd.read_parquet(NV+'players/players.parquet')
P2G={r.pfr_id:r.gsis_id for r in pl.itertuples() if r.pfr_id and r.gsis_id};WK={}
for r in p.drop_duplicates('game_id').itertuples():
  for t in(r.home_team,r.away_team):WK[t,r.game_date]=(r.game_id,r.week)
S=collections.defaultdict(dict)
for r in sn[sn.offense_snaps>0].itertuples():
  for k in {P2G.get(r.pfr_player_id),(key(r.player),r.team)}:
    if k:S[k][r.week]=(r.offense_snaps,r.offense_pct)
Q=p[p.play_type.isin(['pass','run','qb_kneel','qb_spike','no_play'])];H1=Q[Q.qtr<=2].groupby(['game_id','posteam']).size().to_dict();T2=set()
for c in('receiver','rusher','passer','kicker'):
  x=p[(p.qtr>2)&p[c+'_player_id'].notna()];T2|=set(zip(x.game_id,x[c+'_player_id']))
off=set(p.posteam.dropna())
def look(l,date):
  g=WK.get((l['t'],date))
  if not g:return None
  a=S.get(l['pid']) or S.get((key(l['p']),l['t'])) or {};now=a.get(g[1]);old=[v[1] for w,v in sorted(a.items()) if w<g[1]][-6:]
  back=(g[0],l['pid']) in T2 or bool(now and now[0]>H1.get((g[0],l['t']),99))
  return dict(gid=g[0],snaps=now and now[0],pct=now and now[1],us=st.mean(old) if len(old)>=2 else None,back=back)
A=[s for s in SL if s['sport']=='nfl' and s['res'] in('won','lost')]
def line(n,q):
  if not q:return
  L=[l for s in q for l in s['legs'] if l.get('r') in('won','lost')];lost=[s for s in q if s['res']=='lost']
  print(f"LK {n}: slips {len(q)} won {len(q)-len(lost)} expected {sum(s['prob'] for s in q):.1f} back {sum(s['ret'] for s in q)/2/len(q):.2f} | legs {len(L)} hit {100*st.mean(l['r']=='won' for l in L):.1f} said {100*st.mean(l['f'] for l in L):.1f} | lost by one leg {sum(sum(l.get('r')=='lost' for l in s['legs'])==1 for s in lost)}")
line('ALL',A);line('ALL but shuffles',[s for s in A if GR(s['size'])!='Shuffle'])
for g in('Best','Long shot','Price + Hot','Game + Players','Shuffle','Game story'):line(g,[s for s in A if GR(s['size'])==g])
for n in(2,3,4,5):line(f'Best {n}',[s for s in A if s['size']==n])
for d in sorted({s['date'] for s in A}):line('day '+d,[s for s in A if s['date']==d]);line('  day '+d+' without shuffles',[s for s in A if s['date']==d and GR(s['size'])!='Shuffle'])
def exam(n,q):
  U={}
  for s in q:
    for l in s['legs']:
      if l.get('r') in('won','lost') and l.get('pid') and not l.get('say'):U.setdefault((s['date'],l['pid'],l['mk'],l['l'],l['s']),l)
  R=[]
  for k,l in U.items():
    v=look(l,k[0])
    if v:R.append((k,l,v))
  X=[r for r in R if r[1]['r']=='lost'];print(f"LK {n}: different player legs {len(U)}, found {len(R)}, hit {100*st.mean(l['r']=='won' for l in U.values()):.1f}, said {100*st.mean(l['f'] for l in U.values()):.1f}, needed {100*st.mean(1/(1.861*l['x']) for l in U.values() if l['x']):.1f}, lost {len(X)}")
  sd=lambda r:r[1]['s'];ea=lambda r:'@' in r[0][2];dr=lambda r:r[2]['pct'] is not None and r[2]['us'] and r[2]['pct']/r[2]['us']
  for w,s in(('over','o'),('under','u')):
    x=[r for r in R if sd(r)==s]
    if not x:continue
    l=[r for r in x if r[1]['r']=='lost'];print(f"LK   {w}s {len(x)} hit {100*st.mean(r[1]['r']=='won' for r in x):.1f} said {100*st.mean(r[1]['f'] for r in x):.1f} | lost {len(l)}: snaps 25%+ under usual {sum(bool(dr(r)) and dr(r)<=.75 for r in l)}, no snap found {sum(r[2]['snaps'] is None for r in l)}, not seen after the half {sum(not r[2]['back'] for r in l)}, of those under 60% of usual snaps {sum(not r[2]['back'] and bool(dr(r)) and dr(r)<.6 for r in l)}")
    for a,b,t in((0,.75,'snaps 25%+ under usual'),(.75,1.15,'about usual'),(1.15,99,'15%+ over')):
      y=[r for r in x if dr(r) and a<=dr(r)<b]
      if y:print(f"LK     {w}s, {t}: {len(y)} hit {100*st.mean(r[1]['r']=='won' for r in y):.1f} said {100*st.mean(r[1]['f'] for r in y):.1f}")
    y=[r for r in x if ea(r)]
    if y:print(f"LK     {w}s, 1Q and 1H lines: {len(y)} hit {100*st.mean(r[1]['r']=='won' for r in y):.1f} said {100*st.mean(r[1]['f'] for r in y):.1f}")
  c=collections.Counter((r[0][0],r[2]['gid']) for r in X);print('LK   lost legs by game, most first',[v for _,v in c.most_common(6)],'games',len(c))
  return {k for k,_,v in X if not v['back'] and k[4]=='o' and '@' not in k[2]}
B=[s for s in A if GR(s['size'])!='Shuffle'];ex=exam('EXAM all but shuffles',B);ex|=exam('EXAM with shuffles',A);exam('EXAM Best only',[s for s in A if s['size'] in(2,3,4,5)])
one=[s for s in A if s['res']=='lost' and sum(l.get('r')=='lost' for l in s['legs'])==1]
print('LK RESCUE: overs that may not have come back',len(ex),'| slips lost by just that leg',sum(any(l.get('r')=='lost' and (s['date'],l.get('pid'),l['mk'],l['l'],l['s']) in ex for l in s['legs']) for s in one),'of',len(one))
for n,q in(('all but shuffles',B),('with shuffles',A)):
  c=collections.Counter();t=collections.Counter()
  for s in q:
    if s['res']!='lost':continue
    t[s['date']]+=1
    for u in {(l.get('pid')) for l in s['legs'] if l.get('r')=='lost'}:c[s['date'],u]+=1
  print('LK REPEATS',n,{d:f"{v} lost slips, the most missed player was on {max(x for (e,_),x in c.items() if e==d)}, top 3 {sorted((x for (e,_),x in c.items() if e==d),reverse=True)[:3]}" for d,v in t.items()})
  gm=[max(collections.Counter(WK.get((l['t'],s['date']),(l['t'],))[0] for l in s['legs']).values()) for s in q];print('LK   slips with 2+ legs from one game',sum(x>1 for x in gm),'of',len(gm))
# the few that may not have come back: how sure is it (no names)
hurt=p[p.desc.fillna('').str.contains('was injured')]
nm_={r.gsis_id:r.display_name for r in pl.itertuples()}
for k in sorted(ex,key=lambda k:(k[0],k[2])):
  l=next(l for s in A for l in s['legs'] if s['date']==k[0] and l.get('pid')==k[1] and l['mk']==k[2] and l['s']==k[4]);v=look(l,k[0]);h1=H1.get((v['gid'],l['t']));n=nm_.get(k[1],l['p']);w=n.split()
  t1=sum((p[(p.game_id==v['gid'])&(p.qtr<=2)][c+'_player_id']==k[1]).sum() for c in('receiver','rusher','passer'))
  hu=hurt[(hurt.game_id==v['gid'])&hurt.desc.str.contains(re.escape(w[0][0]+'.'+' '.join(w[1:]).replace(' Jr.','').replace(' Sr.',''))+r'[^.]{0,4} was injured')]
  sl=[s for s in one if any(l2.get('pid')==k[1] and l2.get('r')=='lost' for l2 in s['legs']) and s['date']==k[0]]
  print('LK CHECK',k[0],'snaps',v['snaps'],'share',v['pct'],'usual',round(v['us'] or 0,2),'team 1st half plays',h1,'touches or targets 1H',t1,'listed hurt in quarters',sorted(set(hu.qtr)),'| slips lost by just him',[GR(s['size']) for s in sl])
F=[s for s in A if s['date']<'2026-12-28'];line('FULL DAYS ONLY',F);line('FULL DAYS ONLY, no shuffles',[s for s in F if GR(s['size'])!='Shuffle'])
