"""Second pass, after the check that most number changes are the feed swapping back and forth. A move now means the CHANCE moved, Underdog's own and the books', both read at one fixed number. Totals only."""
import sys,io,os,json,contextlib,collections,math,random,statistics as st
SP_=sys.argv[1];sys.argv=['x','nbawork']
import pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
  if SP_=='nba':s=open('nbastudy.py').read();s=s[:s.index('R,E=[],[]')];exec(compile(s,'nbastudy','exec'))
  else:exec(open('study.py').read().split('print(f"Games used')[0])
import clockpull as CP
J=CP.load(SP_);NW=CP.load('news');rnd=random.Random(5)
GRP={'betrivers':'betrivers'};ip_=lambda a:100/(a+100) if a>0 else -a/(-a+100);dec_=lambda a:1+(a/100 if a>0 else 100/-a);lt_=lambda x:math.log(x+.5)
def at_line(pt,q,l,mk):
  if pt==l:return q
  if not .03<q<.97 or abs(lt_(l)-lt_(pt))>=.45:return None
  return 1/(1+math.exp(MVK.get(mk,2)*(lt_(l)-lt_(pt))-math.log(q/(1-q))))
def nv(o,u):
  a,z=ip_(o),ip_(u);return a/(a+z) if 1<=a+z<1.25 else None
B=[]
for gid,g in J.items():
  d=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')]
  M=collections.defaultdict(dict)
  for b,mk,p,seg in g['r']:M[key(p),mk][b]=seg
  for (k,mk),bs in M.items():
    if 'underdog' not in bs or 'td' in mk or 'sack' in mk or len(bs)<4:continue
    if SP_=='nba':pid=k;P=PLAY.get(('nba',k),{})
    else:
      w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
      if not w:continue
      pid=w[0];P=PLAY.get(('nfl',pid),{})
    if d not in P:continue
    B.append(dict(g=gid,d=d,p=pid,mk=mk,a=STAT.get((SP_,mk,pid),{}).get(d,0),tm=P[d][3],t0=pd.Timestamp(g['t']).timestamp(),ud=bs['underdog'],bk={b:[(z[0],z[1],q) for z in s for q in [nv(z[2],z[3])] if q] for b,s in bs.items() if b!='underdog'}))
print('CLK',SP_,'games',len({b['g'] for b in B}),'days',len({b['d'] for b in B}),'bets',len(B),'Underdog changes',sum(len(b['ud'])-1 for b in B),'of them number changes',sum(x[1]!=y[1] for b in B for x,y in zip(b['ud'],b['ud'][1:])))
def last(seg,t):
  z=None
  for s in seg:
    if s[0]<=t:z=s
    else:break
  return z
def look(b,t,l=None):  # what was up at time t: Underdog, and the books' chance at its number
  u=last(b['ud'],t)
  if not u:return None
  l=u[1] if l is None else l;v=[];ages=[];ex=0
  for s in b['bk'].values():
    z=last(s,t)
    if z:
      q=at_line(z[1],z[2],l,b['mk'])
      if q is not None:v.append(q);ages.append(t-z[0]);ex+=z[1]==l
  if len(v)<3:return None
  return dict(t=t,l=l,ua=t-u[0],f=st.median(v),n=len(v),ex=ex,sp=max(v)-min(v),ba=min(ages),bm=st.median(ages),o=dec_(u[2]),u=dec_(u[3]),q=nv(u[2],u[3]) or ip_(u[2])/(ip_(u[2])+ip_(u[3])))
def ci(G,n=400):
  z=[(sum(v),len(v)) for v in G.values() if v];x=sorted((lambda k:sum(a for a,_ in k)/sum(c for _,c in k))(rnd.choices(z,k=len(z))) for _ in range(n));return x[int(.025*n)],x[int(.975*n)-1]
def row(n,q,mn=40):
  if len(q)<mn:return print('CLK',SP_,n,'few',len(q))
  G=collections.defaultdict(list);[G[r['d']].append(r['y']-r['p_']) for r in q];lo,hi=ci(G);x=''
  if 'fc' in q[0]:
    c=[r for r in q if r['fc'] is not None]
    if c:x=f" | books at the end {100*st.mean(r['fc'] for r in c):.1f}"
  print(f"CLK {SP_} {n}: {len(q)} on {len(G)} days, {len({(r['g'],r['p']) for r in q})} players, said {100*st.mean(r['p_'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f} needed {100*st.mean(1/r['x'] for r in q):.1f} gap {100*st.mean(r['y']-r['p_'] for r in q):+.1f} [{100*lo:+.1f} {100*hi:+.1f}] back {st.mean(r['y']*r['x'] for r in q):.2f}{x}")

def uq(b,t,l):
  z=last(b['ud'],t);
  if not z:return None
  a,c=ip_(z[2]),ip_(z[3]);q=a/(a+c);return q if z[1]==l else at_line(z[1],q,l,b['mk'])
def bq(b,t,l):
  v=[q for s in b['bk'].values() for z in [last(s,t)] if z for q in [at_line(z[1],z[2],l,b['mk'])] if q is not None];return st.median(v) if len(v)>=3 else None
NEWS=collections.defaultdict(list);fl={}
for w in('injuries','lineups'):
  for c in NW.get(SP_+w) or []:
    t=pd.Timestamp(c['changed_at']).timestamp();fl[w]=min(fl.get(w,9e18),t);tm=TM.get((c.get('team') or '').split()[-1] if c.get('team') else '',c.get('team_abbr'))
    if w=='injuries' and c['new_status'] in('Out','Doubtful','Available','Questionable') and c['new_status']!=c['old_status']:NEWS[tm].append(t)
    if w=='lineups' and c['new_status']=='confirmed' and (c['new_role']=='starter')!=(c['old_role']=='starter'):NEWS[tm].append(t)
FL=max(fl.values()) if fl else 9e18
news=lambda b,t:any(b['t0']+t-1800<=x<=b['t0']+t+600 for x in NEWS[b['tm']])
# 1 real moves: 4+ points inside 5 minutes that still stand (half or more) 30 minutes later. Who else moved, and when
GR_=[-i*300 for i in range(144,-1,-1)];EV={'Underdog':[],'the books':[]}
for b in B:
  l=b['ud'][-1][1];U=[uq(b,t,l) for t in GR_];K=[bq(b,t,l) for t in GR_]
  for nm,A_,O_ in(('Underdog',U,K),('the books',K,U)):
    lt0=-99
    for i in range(12,len(GR_)-12):
      if A_[i] is None or A_[i-1] is None or None in A_[i-12:i+13] or None in O_[i-12:i+13]:continue
      m=A_[i]-A_[i-1]
      if abs(m)<.04 or i-lt0<12 or abs(A_[i+6]-A_[i-1])<.5*abs(m) or (A_[i+6]-A_[i-1])*m<0:continue
      lt0=i;s=1 if m>0 else -1;o=[s*(O_[i+j]-O_[i-1]) for j in(-12,-6,-3,-1,0,1,3,6,12)];w=[s*(A_[i+j]-A_[i-1]) for j in(-12,-6,-3,-1,0,1,3,6,12)];EV[nm].append(dict(d=b['d'],t=GR_[i],m=abs(m),o=o,w=w,nw=news(b,GR_[i]) if b['t0']-43200>FL else None,b=b,s=s,late=0))
for nm,q in EV.items():
  for tag,c in(('all',lambda e:1),('3h+ out',lambda e:e['t']<-10800),('inside 3h',lambda e:e['t']>=-10800)):
    z=[e for e in q if c(e)]
    if len(z)<30:print('CLK2',SP_,nm,tag,'real moves few',len(z));continue
    n=lambda e:-e['o'][0]>=.02;a=lambda e:e['o'][8]>=.02;C=collections.Counter('other side was already there' if n(e) and not a(e) else 'both' if n(e) else 'other side followed inside the hour' if a(e) else 'other side never moved' for e in z);f=[e for e in z if a(e) and not n(e)]
    print(f"CLK2 {SP_} REAL moves by {nm}, {tag}: {len(z)}, size {100*st.mean(e['m'] for e in z):.1f} pts | "+', '.join(f'{k} {100*v/len(z):.0f}%' for k,v in C.most_common())+" | other side at -60 -30 -15 -5 0 +5 +15 +30 +60 min: "+' '.join(f"{100*st.mean(e['o'][i] for e in z):+.1f}" for i in range(9))+f" | followers ({len(f)}) share of the hour's move done at 0 5 15 30: "+(' '.join(f"{100*sum(e['o'][i] for e in f)/sum(e['o'][8] for e in f):.0f}%" for i in(4,5,6,7)) if f else '-'))
  z=[e for e in q if e['nw'] is not None]
  if len(z)>=30:print(f"CLK2 {SP_} NEWS on his team 30 min before to 10 after, real moves by {nm}: {100*st.mean(e['nw'] for e in z):.0f}% ({len(z)}), random times {100*st.mean(news(e['b'],-rnd.uniform(900,43200)) for e in z for _ in range(5)):.0f}%")
DYS=sorted({b['d'] for b in B});HALF=DYS[len(DYS)//2]
def two_(n,q,mn=30):
  row(n,q,mn);a,z=[r for r in q if r['d']<HALF],[r for r in q if r['d']>=HALF]
  if len(a)>=20 and len(z)>=20:print(f"CLK {SP_}     halves of {n}: {100*st.mean(r['y']-r['p_'] for r in a):+.1f} ({len(a)}) {100*st.mean(r['y']-r['p_'] for r in z):+.1f} ({len(z)})")
# 2 the edge, at set times: who really moved in the hour before (3+ points)
def why(b,t,l):
  u=[uq(b,t-60*k,l) for k in(0,15,30,45,60)];k_=[bq(b,t-60*k,l) for k in(0,15,30,45,60)]
  if None in u or None in k_:return None
  return max(abs(x-u[0]) for x in u)>=.03,max(abs(x-k_[0]) for x in k_)>=.02
Q=[]
for b in B:
  for h in(4,3,2,1,.5,.25):
    t=-h*3600;c=look(b,t)
    if not c or b['a']==c['l']:continue
    w_=None
    for sd in 'ou':
      p_=c['f'] if sd=='o' else 1-c['f'];w=p_*c[sd]
      if w<.95:continue
      if w_ is None:w_=why(b,t,c['l']) or 0
      if w_==0:continue
      Q.append(dict(c,g=b['g'],d=b['d'],p=b['p'],mk=b['mk'],sd=sd,p_=p_,x=c[sd],w=w,y=int((b['a']>c['l'])==(sd=='o')),um=w_[0],bm_=w_[1],nw=news(b,t) if b['t0']-43200>FL else None,fc=(lambda e:None if not e else e['f'] if sd=='o' else 1-e['f'])(look(b,0,c['l']))))
for lo,hi in((1.0,9),(1.04,9),(.95,1.0)):
  for n,c in(('all',lambda r:1),('Underdog moved, books did not',lambda r:r['um'] and not r['bm_']),('books moved, Underdog did not',lambda r:r['bm_'] and not r['um']),('both moved',lambda r:r['um'] and r['bm_']),('neither',lambda r:not r['um'] and not r['bm_']),('3 to 5 books',lambda r:r['n']<6),('6+ books',lambda r:r['n']>=6),('books within 6',lambda r:r['sp']<.06),('books 6+ apart',lambda r:r['sp']>=.06),('under 3 books on his number',lambda r:r['ex']<3)):
    for sd in('ou','o','u') if n in('all','Underdog moved, books did not','books moved, Underdog did not','neither') else('ou',):
      S_={}
      for r in Q:
        if lo<=r['w']<hi and c(r) and r['sd'] in sd:S_.setdefault((r['g'],r['p'],r['mk'],r['sd']),r)
      two_(f"REAL worth {lo} to {hi}, {n}{'' if sd=='ou' else ', overs' if sd=='o' else ', unders'}",list(S_.values()))
# 3 all signs side by side in one fit: miss = y - books' chance, on worth 1.0+
import numpy as np
S_={}
for r in Q:
  if r['w']>=1.0:S_.setdefault((r['g'],r['p'],r['mk'],r['sd']),r)
R_=list(S_.values());nm=['base','Underdog moved alone','books moved','under 6 books','books 6+ apart','under 3 on his number','over','each 4% of extra worth']
Xm=lambda q:np.array([[1,r['um'] and not r['bm_'],r['bm_'],r['n']<6,r['sp']>=.06,r['ex']<3,r['sd']=='o',(r['w']-1)/.04] for r in q],float);ym=lambda q:np.array([r['y']-r['p_'] for r in q],float)
if len(R_)>200:
  fit=lambda q:np.linalg.lstsq(Xm(q),ym(q),rcond=None)[0];BD=collections.defaultdict(list);[BD[r['d']].append(r) for r in R_];f0=fit(R_);bs=np.array([fit([r for d in rnd.choices(list(BD),k=len(BD)) for r in BD[d]]) for _ in range(300)])
  for i,n in enumerate(nm):print(f"CLK2 {SP_} FIT {n}: {100*f0[i]:+.1f} [{100*np.percentile(bs[:,i],2.5):+.1f} {100*np.percentile(bs[:,i],97.5):+.1f}] ({len(R_)})")
