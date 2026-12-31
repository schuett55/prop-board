"""NBA_SIGNALS.md, one look. Totals only: no names, lines or prices. Asks nothing from any provider."""
import collections,gzip,json,math,os,re,subprocess,sys,statistics as st
import numpy as np,pandas as pd
SYN=len(sys.argv)>1 and sys.argv[1]=='synthetic'
key=lambda x:re.sub(r'[^a-z]','',re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?','',x.lower()))
GR={'elabet':'bet99','sevenbet':'bet99','sportzino':'bet99','lowvig':'betonlineag','jazzsports':'heritage','ballybet':'betrivers','unibet':'betrivers','betparx':'betrivers','courtside':'draftkings','dst_propbuilder':'betonlineag'}
SKIP={'underdog','underdog_predict','kalshi','polymarket','polymarket_us','rebet','fliff','thrillzz','onyx','prophetx','prizepicks','betr','sleeper'}
MAINB={'draftkings','fanduel','betmgm','betrivers','fanatics','hardrock','thescorebet','bovada','novig','pinnacle'}
PARTS={'player_points':'P','player_rebounds':'R','player_assists':'A','player_threes':'T','player_steals':'S','player_blocks':'B','player_turnovers':'O','player_points_rebounds':'PR','player_points_assists':'PA','player_rebounds_assists':'RA','player_points_rebounds_assists':'PRA','player_blocks_steals':'BS'}
COLS=dict(P='points',R='rebounds',A='assists',T='three_point_field_goals_made',S='steals',B='blocks',O='turnovers')
ip=lambda a:100/(a+100) if a>0 else -a/(100-a)
NAMES=['own rate','season average','pace','game total','team points','minutes left open','unsteady minutes']
USED=[*COLS.values(),'field_goals_attempted','free_throws_attempted','offensive_rebounds']
good=lambda v:isinstance(v,(int,float,np.integer,np.floating)) and not isinstance(v,bool) and math.isfinite(v) and v>=0  # a real number. Blank, NaN, infinite or negative is never a 0 and never a miss
LEFT=collections.Counter()
def features(b):  # box scores -> the parts that need no line, by (player, game). Earlier days only
  b=b.copy();b['d']=b.game_date.astype(str).str[:10]
  for c in [*USED,'minutes_real','team_score']:b[c]=[float(v) if good(v) else np.nan for v in b[c]]
  b['m']=b.minutes_real;b['bad']=b[[*USED,'minutes_real']].isna().any(axis=1)|(b.m<=0)
  b['pos_']=b.field_goals_attempted+.44*b.free_throws_attempted-b.offensive_rebounds+b.turnovers
  T=b.groupby(['team_abbreviation','d','opponent_team_abbreviation']).agg(pos=('pos_',lambda v:v.sum(skipna=False)),pts=('team_score','first'),mm=('m',lambda v:v.sum(skipna=False))).reset_index();T['pos']=T.pos*240/T.mm
  TD=collections.defaultdict(list)
  for r in T.sort_values('d').itertuples():TD[r.team_abbreviation].append((r.d,r.pos,r.pts))
  G=collections.defaultdict(list)
  for r in b.sort_values('d').to_dict('records'):G[r['athlete_id']].append(r)
  on=collections.defaultdict(dict)  # team -> day -> {man: minutes}
  for r in b.itertuples():on[r.team_abbreviation].setdefault(r.d,{})[r.athlete_id]=r.m
  F={};LG=T.sort_values('d')
  days=sorted(set(T.d));cum={};p=[];s=[]
  for d in days:
    cum[d]=(np.mean(p) if len(p)>=60 else None,np.mean(s) if len(s)>=60 else None);q=T[T.d==d];p+=[x for x in q.pos if x==x];s+=[x for x in q.pts if x==x]
  for i,L in G.items():
    for n,r in enumerate(L):
      if n<8:continue
      E=L[:n]
      if any(x['bad'] for x in E):LEFT['a missing number in one of his earlier games']+=1;continue
      d,t,o=r['d'],r['team_abbreviation'],r['opponent_team_abbreviation'];mt=sum(x['m'] for x in E);m10=[x['m'] for x in E[-10:]]
      a=[x for x in TD[t] if x[0]<d];z=[x for x in TD[o] if x[0]<d]
      if len(a)<8 or len(z)<8 or cum[d][0] is None:continue
      if any(v!=v for x in a+z for v in x[1:]):LEFT['a missing number in an earlier team game']+=1;continue
      last=a[-1][0];open_=0
      for j in {k for q in a[-10:] for k in on[t][q[0]]}:
        if j==i or j in on[t][last]:continue
        H=[x for x in G[j] if x['d']<d][-10:]
        if any(x['bad'] for x in H):open_=None;break
        if len(H)>=5 and H[-1]['team_abbreviation']==t and np.mean([x['m'] for x in H])>=20:open_+=np.mean([x['m'] for x in H])
      if open_ is None:LEFT['a missing number for a teammate']+=1;continue
      F[i,d]=dict(rate={k:sum(x[c] for x in E)/mt*np.mean([x['m'] for x in E[-5:]]) for k,c in COLS.items()},avg={k:np.mean([x[c] for x in E]) for k,c in COLS.items()},pace=np.mean([x[1] for x in a])+np.mean([x[1] for x in z])-2*cum[d][0],tp=np.mean([x[2] for x in a]),open=open_,uns=np.std(m10)/np.mean(m10),t=t,o=o,lg=cum[d][1],y={k:r[c] for k,c in COLS.items()})
  return F
def people(b):  # (day, name) -> who played under that name, and (team, name) -> everybody who ever did
  on=collections.defaultdict(dict);ever=collections.defaultdict(set)
  for r in b.itertuples():k=key(r.athlete_display_name);on[str(r.game_date)[:10],k][r.athlete_id]=r.team_abbreviation;ever[r.team_abbreviation,k].add(r.athlete_id)
  return on,ever
def who(on,ever,d,k,A,H):  # one man, or the reason why not. Never a guess between two
  c=ever.get((A,k),set())|ever.get((H,k),set())
  if len(c)>1:return None,'two men with that name on these teams'
  p={i for i,t in on.get((d,k),{}).items() if t in(A,H)}
  if len(p)==1 and p==c:return next(iter(p)),''
  return None,'played that day for another team only' if on.get((d,k)) and not p else 'did not play, or the name is not in the box scores'
def strict(g):  # to the second copy: the price standing at the scheduled tip, set strictly before it. -> (player, stat) -> book -> {number: chance}
  P=collections.defaultdict(lambda:collections.defaultdict(dict))
  for b,mk,p,seg in g['r']:
    q=[z for z in seg if good(-z[0]) and z[0]<0]
    if b in SKIP or mk not in PARTS or not q:continue
    _,pt,o,u=max(q,key=lambda z:z[0]);a,z=ip(o),ip(u)
    if pt%1 and 1<=a+z<1.2:P[key(p),mk][GR.get(b,b)]={pt:a/(a+z)}
  return P
def lines(C,MV,on,ever,F,CK=None):  # CK: only prices with a proven time before the tip
  R=[];N=collections.Counter();FULL=json.load(open('p2teams.json'))
  for gid,g in C.items():
    if not g.get('r') or CK is not None and gid not in CK:continue
    d=str(pd.Timestamp(g['t']).tz_convert('America/New_York').date());A,H=[FULL.get(g[x].split()[-1]) for x in('a','h')];S=collections.defaultdict(list);tt=[];P=collections.defaultdict(lambda:collections.defaultdict(dict))
    if not A or not H:N['team not known']+=1;continue
    if CK is not None and CK[gid]['t']!=g['t']:N['games left out, two start times on file']+=1;continue
    for b,mk,p,pt,o,u in g['r']:
      if pt is None or o is None:continue
      if mk=='spreads' and abs(ip(o)-.52)<.03:S[FULL.get(p.split()[-1])].append(pt)
      if mk=='totals' and u is not None and abs(ip(o)-.52)<.03:tt.append(pt)
      if b in SKIP or mk not in PARTS or u is None or not pt%1:continue
      a,z=ip(o),ip(u)
      if 1<=a+z<1.2:P[key(p),mk][GR.get(b,b)].setdefault(pt,a/(a+z))
    for p,mk,b,seg in (MV.get(gid) or {}).get('b') or []:
      q=[z for z in seg if z[0]>0]  # hours before the scheduled tip. At or after it: not used
      if b in MAINB and mk in PARTS and q and q[-1][1]%1:P[key(p),mk][GR.get(b,b)]={q[-1][1]:q[-1][2]}
    if CK is not None:P=strict(CK[gid])
    hs=-st.median(S[H]) if S.get(H) else None;tot=st.median(tt) if tt else None
    for (k,mk),B in P.items():
      Q=collections.defaultdict(list)
      for v in B.values():
        for pt,f in v.items():Q[pt].append(f)
      Q={pt:st.median(v) for pt,v in Q.items() if len(v)>=3}
      if not Q:continue
      N['lines with 3+ books']+=1;i,why=who(on,ever,d,k,A,H);f=F.get((i,d)) if i else None
      if not i:N[why]+=1;continue
      if not f:N['no features: under 8 earlier games, or a missing number']+=1;continue
      if tot is None or hs is None:N['no spread or total']+=1;continue
      l=min(Q,key=lambda x:abs(Q[x]-.5));c=PARTS[mk];act=[f['y'][x] for x in c]
      if not all(good(v) for v in act):N['REFUSED, his own result is missing or not a number']+=1;continue
      sgn=1 if f['t']==H else -1;y=sum(act);w=math.sqrt(l+1);x=[(sum(f['rate'][x] for x in c)-l)/w,(sum(f['avg'][x] for x in c)-l)/w,f['pace'],tot-2*f['lg'],(tot+sgn*hs)/2-f['tp'],f['open'],f['uns']]
      if not all(math.isfinite(v) for v in x):N['a signal that is not a number']+=1;continue
      if y==l:N['tie']+=1;continue
      R.append(dict(g=gid,d=d,mk=mk,p=i,f=min(max(Q[l],.02),.98),y=int(y>l),x=x))
  print('NS',dict(N),'| used',len(R),'player games',len({(r['p'],r['d']) for r in R}),'days',len({r['d'] for r in R}),'games',len({r['g'] for r in R}));return R
sig=lambda z:1/(1+np.exp(-z));lo=lambda p:np.log(p/(1-p))
def fit(X,y,off,w=None,lam=1.):
  w=np.ones(len(y)) if w is None else w;t=np.zeros(X.shape[1]);L=np.eye(len(t))*lam;L[0,0]=1e-9
  for _ in range(30):
    p=sig(off+X@t);s=np.linalg.solve((X*(w*p*(1-p))[:,None]).T@X+L,X.T@(w*(y-p))-L@t);t=t+s
    if abs(s).max()<1e-9:break
  return t
def study(R,B=2000):
  rng=np.random.default_rng(1);d=np.array([r['d'] for r in R]);D,di=np.unique(d,return_inverse=True);y=np.array([r['y'] for r in R],float);f=np.array([r['f'] for r in R]);X=np.array([r['x'] for r in R],float);mk=np.array([r['mk'] for r in R]);off=lo(f)
  half=np.searchsorted(np.cumsum(np.bincount(di)),len(R)/2)+1;late=di>=half;print(f'NS days {len(D)}, first half {half} days {(~late).sum()} lines, second {late.sum()} lines | all said {100*f.mean():.1f} hit {100*y.mean():.1f}')
  mu,sd=X[~late].mean(0),X[~late].std(0);Z=np.clip((X-mu)/sd,-4,4);W=[np.bincount(rng.integers(0,len(D),len(D)),minlength=len(D))[di].astype(float) for _ in range(B)];one=np.ones(len(R))
  rg=lambda v,a:[round(float(q),2) for q in np.percentile(v,[a/2,100-a/2])]
  def coef(z,m):  # points of chance for one usual step of the signal, at an even line
    return 25*fit(np.c_[one,z][m],y[m],off[m],lam=0)[1]
  G=lambda m,w=one:100*((y-f)*w)[m].sum()/w[m].sum()
  for j,n in enumerate(NAMES):
    z=Z[:,j];F_=np.c_[one,z];r=y-f;v=f*(1-f)
    def lin(w):  # one step of the fit, plenty for effects this small, and fast
      a=(F_*(w*v)[:,None]).T@F_;return 25*np.linalg.solve(a,F_.T@(w*r))[1]
    b=[lin(w) for w in W];e,l=coef(z,~late),coef(z,late);R_=[float(q) for q in np.percentile(b,[.357,99.643])];q=np.quantile(z,[.2,.8]);ok=R_[0]*R_[1]>0 and e*l>0;R_=[round(x,3) for x in R_]  # judged before rounding
    print(f'NS {n:18} per step {coef(z,one>0):+.2f} points {R_} | first half {e:+.2f} second {l:+.2f} | bottom fifth hit less said {G(z<=q[0]):+.1f}, top fifth {G(z>=q[1]):+.1f}{"  LEAD" if ok else ""}')
    print('NS    by stat',{PARTS[m]:(round(coef(z,mk==m),2),int((mk==m).sum())) for m in sorted(set(mk)) if (mk==m).sum()>=600})
  def cmp(p,n):
    s=((p-y[late])**2-(f[late]-y[late])**2)*1e4;L=late;v=[(w[L]*s).sum()/w[L].sum() for w in W];print(f'NS {n}: score change on the second half {s.mean():+.2f} (books {1e4*((f[late]-y[late])**2).mean():.0f}, lower is better) {rg(v,5)}')
  t=fit(np.c_[one,Z][~late],y[~late],off[~late],lam=20);p=sig(off+np.c_[one,Z]@t)[late];cmp(p,'all seven together');g=abs(p-f[late]);print('NS    moves the chance by',round(100*g.mean(),2),'points on average;','top tenth of moves: said by books, by ours, hit',[round(100*float(q[g>=np.quantile(g,.9)][np.array(p>f[late])[g>=np.quantile(g,.9)]].mean()),1) for q in(f[late],p,y[late])],'when up;',[round(100*float(q[g>=np.quantile(g,.9)][np.array(p<f[late])[g>=np.quantile(g,.9)]].mean()),1) if (p<f[late])[g>=np.quantile(g,.9)].any() else None for q in(f[late],p,y[late])],'when down')
  M=[m for m in sorted(set(mk)) if (mk==m).sum()>=300];sh=np.zeros(len(R));E,Lx,V=[],[],[]
  for m in M:
    k=mk==m;v=[G(k,w) for w in W];a,b=G(k&~late),G(k&late);n=(k&~late).sum();sh[k]=a/100*n/(n+400);E.append(a);Lx.append(b);V.append((G(k),np.std(v)));print(f'NS type {PARTS[m]:4} {k.sum():5} said {100*f[k].mean():.1f} hit {100*y[k].mean():.1f} gap {G(k):+.1f} {rg(v,5)} | first {a:+.1f} second {b:+.1f}')
  chi=sum((g/s)**2 for g,s in V);print(f'NS types: spread of errors {chi:.1f} against {len(M)} expected from luck | first half against second, link {np.corrcoef(E,Lx)[0,1]:+.2f}');cmp(np.clip(f+sh,.01,.99)[late],'shift by type')
if SYN:  # planted answers: signal 1 real, others nothing, one type 4 points off
  g=np.random.default_rng(5);R=[]
  for d in range(60):
    for p in range(110):
      e=g.normal()*.25
      for m in list(PARTS)[:6]:
        x=g.normal(size=7);f=float(np.clip(g.normal(.5,.04),.35,.65));q=sig(lo(f)+.16*x[0]+e+(.16 if m=='player_threes' else 0));R.append(dict(g=d,d=f'2026-{d:03}',mk=m,p=p,f=f,y=int(g.random()<q),x=list(x)))
  study(R,300)
else:
  from common import unlock,lock
  import nbabox;from nbastore import Store
  g_=lambda *a:subprocess.run(['git',*a],capture_output=True,check=True).stdout
  def br(b,f):g_('fetch','-q','--depth','1','origin',b);return json.loads(gzip.decompress(unlock(json.loads(g_('show','FETCH_HEAD:'+f)))))
  A=Store(g_('remote','get-url','origin').decode().strip(),'nba-staging',lock,unlock,auth=g_('config','--get-all','http.https://github.com/.extraheader').decode().strip()).load();b,_=nbabox.frames(A)
  on,ever=people(b);F=features(b);print('NS features left out',dict(LEFT));C=br('nbapast','close.json');MV=br('nbapast','moves.json');CK=br('clockpast','nba.json')
  print('NS ===== A. SAME DATA AS BEFORE, WITH THE SAFEGUARDS. Closing file: no price times kept, up to 2 minutes after the scheduled tip, NOT VERIFIED PRE-TIP');A_=lines(C,MV,on,ever,F);study(A_)
  print('NS ===== B. ONLY PRICES WITH A TIME BEFORE THE SCHEDULED TIP, to the second (spread and total still from the closing file)');study(lines(C,MV,on,ever,F,CK))
  G=set(CK);print('NS ===== C. THE CLOSING FILE ON THE SAME GAMES AS B');study([r for r in A_ if r['g'] in G])
