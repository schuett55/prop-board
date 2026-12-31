"""ROLETEST.md, run. Totals only."""
import sys,io,contextlib,collections,math,random,statistics as st
sys.argv=['x','nbawork']
with contextlib.redirect_stdout(io.StringIO()):s=open('nbastudy.py').read();exec(compile(s[:s.index('R,E=[],[]')],'nbastudy','exec'))
import glob;b=pd.read_parquet(sorted(glob.glob(f'**/nba{NBAY}.parquet',recursive=True))[0]);b=b[b.season_type.isin([2,3])];m_=pd.to_numeric(b.minutes,errors='coerce');q=b[~(m_>0)&(b.did_not_play!=True)];MAY=collections.defaultdict(set);[MAY[key(n)].add(str(d)[:10]) for n,d in zip(q.athlete_display_name,q.game_date)]
Q=b[m_>0];k_=Q.athlete_display_name.map(key);d_=Q.game_date.astype(str).str[:10]
for (k,d),n in collections.Counter(zip(k_,d_)).items():
  if n>1:MAY[k].add(d)
def ctx(k,d,tm):
  P=PLAY.get(('nba',k),{});D=[z for z in sorted(P) if z<d];T=sorted(z for z in TG[tm] if z<d)
  if len(T)<10:return None,'under 10 team games'
  if len(D)<5:return None,'under 5 games played'
  L=D[-10:]
  if any(P[z][3]!=tm for z in L):return None,'not all for this team'
  mn=st.mean(P[z][2] for z in L)
  if mn<20:return None,'under 20 minutes'
  if any(z>=L[0] for z in MAY.get(k,()) if z<d):return None,'nobody can say if he played one night'
  return dict(miss=sum(z>D[-1] for z in T),mn=mn,L=L),''
GRPS=[('none',0,0),('1',1,1),('2 to 4',2,4),('5 to 9',5,9),('10+',10,999)];gr=lambda n:next(g for g,a,z in GRPS if a<=n<=z);R=[];why=collections.Counter();sat=collections.Counter();N=collections.Counter();seen=set()
for gid,g in C.items():
  if not g.get('r'):continue
  t0=pd.Timestamp(g['t']);d=t0.tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')]
  if not A or not H or d not in TG[H]:continue
  P=books(g,gid);who={}
  for (k,mk),B in P.items():
    if '@' in mk:continue
    if k not in who:
      p=PLAY.get(('nba',k),{});tm=p[d][3] if d in p else (lambda D:p[D[-1]][3] if D else None)([z for z in sorted(p) if z<d]);c,w=ctx(k,d,tm) if tm in(A,H) else (None,'team not known');who[k]=c
      if c is None:why[w]+=1
      elif d in p:N[gr(c['miss'])]+=1
      else:sat[gr(c['miss'])]+=1
    c=who[k]
    if c is None or d not in PLAY['nba',k]:continue
    V=STAT.get(('nba',mk,k),{});n=collections.Counter(p for v in B.values() for p in v);C_=[p for p in n if n[p]>=3]
    if not C_ or d not in V or any(z not in V for z in c['L']):continue
    l=min(C_,key=lambda p:abs(st.median(v[p][0] for v in B.values() if p in v)-.5));f=st.median(x[l][0] for x in B.values() if l in x);av=st.mean(V[z] for z in c['L']);R.append(dict(k=k,d=d,mk=mk,l=l,f=f,a=V[d],y=int(V[d]>l),av=av,g=gr(c['miss']),dm=PLAY['nba',k][d][2]-c['mn'],mn=c['mn']))
print('RT players with a line, played:',dict(N),'| had a line and sat:',{g:f'{sat[g]} of {sat[g]+N[g]}' for g,_,_ in GRPS},'| left out',dict(why))
S=collections.defaultdict(list)
for r in R:
  if r['g']=='none':S[r['mk']].append((r['l'],r['a']-r['l']))
def sd(mk,l):
  q=sorted(S[mk],key=lambda z:abs(z[0]-l))[:400];return st.pstdev([z[1] for z in q]) or 1
SD_={}
for r in R:
  k=(r['mk'],r['l']);SD_[k]=SD_.get(k) or sd(*k);r['z']=(r['a']-r['l'])/SD_[k]
def votes(Q):  # one vote a player a night
  G=collections.defaultdict(list);[G[r['d'],r['k']].append(r) for r in Q];return [dict(d=d,g=v[0]['g'],dm=v[0]['dm'],z=st.mean(x['z'] for x in v),e=100*st.mean(x['y']-x['f'] for x in v),f=100*st.mean(x['f'] for x in v),y=100*st.mean(x['y'] for x in v)) for (d,k),v in G.items()]
rnd=random.Random(5)
def diff(a,b,f):  # a less b, days redrawn together
  D=sorted({x['d'] for x in b});A,B=[collections.defaultdict(lambda:[0,0]) for _ in '12']
  for X,q in((A,a),(B,b)):
    for x in q:X[x['d']][0]+=x[f];X[x['d']][1]+=1
  o=[]
  for _ in range(4000):
    s=rnd.choices(D,k=len(D));p=[sum(X[d][i] for d in s if d in X) for X in(A,B) for i in(0,1)]
    if p[1]:o.append(p[0]/p[1]-p[2]/p[3])
  o.sort();return st.mean(x[f] for x in a)-st.mean(x[f] for x in b),o[int(.025*len(o))],o[int(.975*len(o))]
def table(t,Q):
  V=votes(Q);b=[x for x in V if x['g']=='none'];print('RT',t)
  for n,F in [(g,lambda x,g=g:x['g']==g) for g,_,_ in GRPS]+[('2+ together',lambda x:x['g'] in('2 to 4','5 to 9','10+'))]:
    a=[x for x in V if F(x)]
    if not a:continue
    h=f"RT   {n:11} {len(a):5} player nights, {len({x['d'] for x in a})} days | minutes {st.mean(x['dm'] for x in a):+.1f} | said {st.mean(x['f'] for x in a):.1f} hit {st.mean(x['y'] for x in a):.1f} | result less line {st.mean(x['z'] for x in a):+.3f}"
    if n=='none':print(h+' | the yardstick');continue
    z,e=diff(a,b,'z'),diff(a,b,'e');print(h+f" | against the yardstick: {z[0]:+.3f} [{z[1]:+.3f} {z[2]:+.3f}], hit {e[0]:+.1f} [{e[1]:+.1f} {e[2]:+.1f}]"+('  TOO FEW TO READ' if len(a)<60 else ''))
pts=[r for r in R if r['mk']=='player_points'];print('RT lines',len(R),'points',len(pts));table('C. MAIN, points',pts);table('C. all full-game stats, one vote a player a night',R)
print('RT B. DID THE BOOKS CUT THE LINE? points, against his last 10 average')
for g,_,_ in GRPS:
  q=[r for r in pts if r['g']==g and r['av']>0]
  if q:print(f"RT   {g:7} {len(q):5} | his average {st.mean(r['av'] for r in q):.1f}, line {st.mean(r['l'] for r in q):.1f} ({100*(sum(r['l'] for r in q)/sum(r['av'] for r in q)-1):+.0f}%), scored {st.mean(r['a'] for r in q):.1f} ({100*(sum(r['a'] for r in q)/sum(r['av'] for r in q)-1):+.0f}%) | minutes {100*(sum(r['dm'] for r in q)/sum(r['mn'] for r in q)):+.0f}%")
V=votes(pts);print('RT E. HINDSIGHT, nobody knows it before tip: points on nights his minutes fell 5+')
for n,F in(('none',lambda x:x['g']=='none'),('2+',lambda x:x['g'] in('2 to 4','5 to 9','10+'))):
  for t,c in(('fell 5+',lambda x:x['dm']<=-5),('did not',lambda x:x['dm']>-5)):
    q=[x for x in V if F(x) and c(x)]
    if q:print(f"RT   {n:5} {t:8} {len(q):5} | said {st.mean(x['f'] for x in q):.1f} hit {st.mean(x['y'] for x in q):.1f}")
a=[x for x in V if x['g'] in('2 to 4','5 to 9','10+')];b=[x for x in V if x['g']=='none'];z=diff(a,b,'e');w=(z[2]-z[1])/3.92;n=len(a);print(f"RT to see a 5 point gap in points overs for 2+: about {n*(2.8*w/5)**2:.0f} player nights, there are {n}")
