"""EARLY_MOVE_V1.md, one run. Totals only. python earlymove.py count (coverage, nothing about direction) | run"""
import collections,gzip,hashlib,json,math,re,subprocess,sys,statistics as st
import numpy as np,pandas as pd
SRC=open('nbasignal.py').read();exec(SRC[SRC.index('key=lambda'):SRC.index('NAMES=[')]);exec(next(l for l in SRC.split('\n') if l.startswith('USED=')));exec(next(l for l in SRC.split('\n') if l.startswith('good=')))
SIG=['own rate','season average','pace','minutes left open','unsteady minutes'];H12=12*3600;DONE=4*3600;ts=lambda x:pd.Timestamp(x).timestamp()
class Box:  # box scores as they could be used at a cutoff: only games scheduled to start 4+ hours before it
  def __init__(s,b,tip):
    s.G=collections.defaultdict(list);s.T=collections.defaultdict(list);s.N=collections.defaultdict(list);tm=collections.defaultdict(list)
    for r in b.to_dict('records'):
      x={c:float(r[c]) if good(r[c]) else math.nan for c in USED};x['m']=float(r['minutes_real']) if good(r['minutes_real']) and r['minutes_real']>0 else math.nan;x.update(tip=tip[r['game_id']],g=r['game_id'],t=r['team_abbreviation'],o=r['opponent_team_abbreviation'],i=r['athlete_id']);x['bad']=any(v!=v for v in [x['m'],*(x[c] for c in USED)])
      s.G[x['i']].append(x);tm[x['t'],x['g']].append(x);s.N[key(r['athlete_display_name'])].append((x['tip'],x['i'],x['t']))
    for (t,g),L in tm.items():
      p=sum(x['field_goals_attempted']+.44*x['free_throws_attempted']-x['offensive_rebounds']+x['turnovers'] for x in L);m=sum(x['m'] for x in L);s.T[t].append((L[0]['tip'],p*240/m if m else math.nan,{x['i']:x['m'] for x in L}))
    for d in(s.G,s.T):
      for k in d:d[k].sort(key=lambda z:z['tip'] if isinstance(z,dict) else z[0])
    s.all=sorted((x[0],x[1]) for L in s.T.values() for x in L)
  def who(s,k,A,H,cut):
    E=[z for z in s.N.get(k,()) if z[0]+DONE<=cut];c={i for _,i,t in E if t in(A,H)}
    if not c:return None,'no earlier game under that name for these teams'
    if len(c)>1:return None,'two men with that name on these teams'
    i=next(iter(c));t=[x for x in s.G[i] if x['tip']+DONE<=cut][-1]['t'];return (i,t) if t in(A,H) else None,'' if t in(A,H) else 'his latest earlier game was for another team'
  def feat(s,i,t,o,cut):
    E=[x for x in s.G[i] if x['tip']+DONE<=cut]
    if len(E)<8:return None,'under 8 earlier games'
    if any(x['bad'] for x in E):return None,'a missing number in his earlier games'
    a,z=[[x for x in s.T[q] if x[0]+DONE<=cut] for q in(t,o)];lg=[p for q,p in s.all if q+DONE<=cut]
    if len(a)<8 or len(z)<8 or len(lg)<60:return None,'under 8 earlier team games'
    if any(x[1]!=x[1] for x in a+z) or any(p!=p for p in lg):return None,'a missing number in an earlier team game'
    op=0
    for j in {k for q in a[-10:] for k in q[2]}:
      if j==i or j in a[-1][2]:continue
      Q=[x for x in s.G[j] if x['tip']+DONE<=cut][-10:]
      if any(x['bad'] for x in Q):return None,'a missing number for a teammate'
      if len(Q)>=5 and Q[-1]['t']==t and np.mean([x['m'] for x in Q])>=20:op+=np.mean([x['m'] for x in Q])
    mt=sum(x['m'] for x in E);m5=np.mean([x['m'] for x in E[-5:]]);m10=[x['m'] for x in E[-10:]]
    return dict(rate={k:sum(x[c] for x in E)/mt*m5 for k,c in COLS.items()},avg={k:np.mean([x[c] for x in E]) for k,c in COLS.items()},pace=np.mean([x[1] for x in a])+np.mean([x[1] for x in z])-2*np.mean(lg),open=op,uns=np.std(m10)/np.mean(m10)),''
half=lambda v:real(v) and v>0 and float(2*v).is_integer() and not float(v).is_integer()  # 0.5, 1.5, 2.5 ... Never a quarter, a whole number, zero or below
def real(v):  # a plain number a price file can hold. Never raises, whatever comes in
  return type(v) in(int,float) and abs(v)<1e12 and v==v
american=lambda v:real(v) and abs(v)>=100 and float(v).is_integer()
def stand(seg,at,strictly=False):  # the price standing at a moment -> (number, chance, when set), or None if there is none or it can't be used. The order of the list never matters
  if type(seg) not in(list,tuple) or any(type(z) not in(list,tuple) or len(z)!=4 or not real(z[0]) for z in seg):return None  # a time that can't be read: nobody knows which price stood
  q=[z for z in seg if (z[0]<at if strictly else z[0]<=at)]
  if not q:return None
  t=max(z[0] for z in q);L=[tuple(z[1:]) for z in q if z[0]==t]
  if not all(real(v) for z in L for v in z):return None  # looked at before anything is compared: a list, a word or a blank can't be a price
  L=set(L)
  if len(L)>1:return None  # two different prices at the same second: refused, not picked by order
  pt,o,u=next(iter(L))
  if not half(pt) or not american(o) or not american(u):return None
  a,z=ip(o),ip(u);return (float(pt),a/(a+z),t) if 1<=a+z<1.2 else None
def mode(v):c=collections.Counter(v);return min(c,key=lambda k:(-c[k],k)),max(c.values())
def build(C,box,FULL):
  R=[];N=collections.Counter();Q=collections.Counter();age=[]
  for g,v in C.items():
    t0=ts(v['t']);d=str(pd.Timestamp(v['t']).tz_convert('America/New_York').date())
    if not '2026-11-29'<=d<='2026-12-28':N['games outside the dates']+=1;continue
    A,H=[FULL.get(v[x].split()[-1]) for x in('a','h')]
    if not A or not H:N['team not known']+=1;continue
    N['games']+=1;cut=t0-H12;P=collections.defaultdict(lambda:collections.defaultdict(list));mem={}
    for b,m,p,seg in v['r']:
      if b not in SKIP and m in PARTS:P[key(p),m][GR.get(b,b)]+=[z for z in seg]
    for (k,m),B in P.items():
      p0={b:stand(s,-H12) for b,s in B.items()};pan=[b for b in p0 if p0[b]]
      if len(pan)<3:N['under 3 books at the cutoff']+=1;continue
      L0,n=mode([p0[b][0] for b in pan])
      if n<3:N['no 3 books on one number at the cutoff']+=1;continue
      N['lines that qualify at the cutoff']+=1;end={b:stand(s,0,True) for b,s in B.items()};sur=[b for b in pan if end[b]]
      Q['panel quotes']+=len(pan);Q['missing or not usable at the end']+=len(pan)-len(sur);Q['no change after the cutoff: still, stale or withdrawn, the file can not tell']+=sum(end[b][2]<=-H12 for b in sur);age+=[-end[b][2]/3600 for b in sur];new=[b for b in end if end[b] and not p0[b]];Q['lines where a book joined later']+=bool(new);Q['lines where no panel book changed']+=all(end[b][2]<=-H12 for b in sur)
      if k not in mem:
        w,why=box.who(k,A,H,cut)
        if w:f,why=box.feat(*w,H if w[1]==A else A,cut);mem[k]=(w[0],f,why)
        else:mem[k]=(None,None,why)
      i,f,why=mem[k]
      if not f:N['refused: '+why]+=1;continue
      if len(sur)<3:N['under 3 panel books left at the end']+=1;continue
      c=PARTS[m];w=math.sqrt(L0+1);x=[(sum(f['rate'][q] for q in c)-L0)/w,(sum(f['avg'][q] for q in c)-L0)/w,f['pace'],f['open'],f['uns']]
      if not all(math.isfinite(q) for q in x):N['refused: a signal that is not a number']+=1;continue
      a0,a1=mode([p0[b][0] for b in sur])[0],mode([end[b][0] for b in sur])[0];on=[b for b in pan if p0[b][0]==L0];both=[b for b in on if end[b] and end[b][0]==L0];med=st.median([p0[b][1] for b in on]);sgn=lambda q:(q>0)-(q<0)
      e2=[b for b in end if end[b]];n0=mode([p0[b][0] for b in pan])[0];n1=mode([end[b][0] for b in e2])[0];l2=[end[b][1] for b in e2 if end[b][0]==L0]
      N['used in A']+=1;N['used in B']+=len(both)>=3;N['left out of B: no book left on the number']+=not both;N['left out of B: 1 or 2 left']+=0<len(both)<3
      R.append(dict(d=d,g=g,p=i,m=m,x=x,p0=med-.5,a=sgn(a1-a0),b=100*(st.median([end[q][1] for q in both])-st.median([p0[q][1] for q in both])) if len(both)>=3 else math.nan,a2=sgn(n1-n0),b2=100*(st.median(l2)-med) if len(l2)>=3 else math.nan))
  age.sort();return R,N,Q,age
def cover(R,N,Q,age):
  print('EM rows',dict(N));q=Q['panel quotes'];print('EM quotes',{k:(v,f'{100*v/(q if "lines" not in k else N["lines that qualify at the cutoff"]):.1f}%') for k,v in Q.items()});print('EM hours since the end price last changed: middle',round(age[len(age)//2],1),'90th',round(age[int(.9*len(age))],1),'| player games',len({(r['p'],r['g']) for r in R}),'games',len({r['g'] for r in R}),'days',len({r['d'] for r in R}))
def soft(X,T):E=np.exp(np.c_[X@T[:,0],np.zeros(len(X)),X@T[:,1]]);return E/E.sum(1,keepdims=True)  # up, same, down
def multi(X,a,lam):  # up and down against same
  k=X.shape[1];T=np.zeros((k,2));Y=np.c_[a==1,a==-1].astype(float);L=np.r_[0,np.full(k-1,lam)]
  for _ in range(60):
    P=soft(X,T)[:,[0,2]];g=np.r_[X.T@(Y[:,0]-P[:,0])-L*T[:,0],X.T@(Y[:,1]-P[:,1])-L*T[:,1]];h=lambda i,j:(X*(P[:,i]*((i==j)-P[:,j]))[:,None]).T@X+(np.diag(L+1e-9) if i==j else 0);s=np.linalg.solve(np.block([[h(0,0),h(0,1)],[h(1,0),h(1,1)]]),g);T+=s.reshape(2,k).T
    if abs(s).max()<1e-9:break
  return T
def lad(X,y):  # least absolute error
  t=np.zeros(X.shape[1])
  for _ in range(300):
    w=1/np.maximum(abs(y-X@t),1e-4);n=np.linalg.solve((X*w[:,None]).T@X+1e-9*np.eye(len(t)),X.T@(w*y))
    if abs(n-t).max()<1e-8:break
    t=n
  return t
def study(R,B=4000,say=print):
  OUT={};days=sorted({r['d'] for r in R});say(f'EM days {len(days)}, first {min(14,len(days)//2)} fit, the rest score');first=set(days[:min(14,len(days)//2)])
  for o,nm in(('a','A NUMBER'),('b','B CHANCE, same number, same books')):
    Q=[r for r in R if r[o]==r[o]];y=np.array([r[o] for r in Q],float);y2=np.array([r[o+'2'] for r in Q],float);X=np.array([r['x'] for r in Q],float);p0=10*np.array([r['p0'] for r in Q]);tr=np.array([r['d'] in first for r in Q]);mu,sd=X[tr].mean(0),X[tr].std(0);Z=np.clip((X-mu)/sd,-4,4);one=np.ones(len(Q));u={}
    for w in('d','g'):n,ix=np.unique([r[w] for r in Q],return_inverse=True);u[w]=(len(n),ix)
    if o=='a':say(f'EM {nm}: {len(Q)} lines | up {100*(y>0).mean():.1f}% same {100*(y==0).mean():.1f}% down {100*(y<0).mean():.1f}%')
    else:say(f'EM {nm}: {len(Q)} lines | average move {y.mean():+.2f} points, middle size {np.median(abs(y)):.2f}, no move at all {100*(y==0).mean():.0f}%')
    te=~tr;D0=np.c_[one,p0];D1=np.c_[one,p0,Z]
    if o=='a':
      hit=np.c_[y==1,y==0,y==-1].astype(float);br=lambda P:((P-hit)**2).sum(1);mv=(y[tr]!=0).mean();S=[br(np.tile([mv/2,1-mv,mv/2],(len(y),1))),br(soft(D0,multi(D0[tr],y[tr],0))),br(soft(D1,multi(D1[tr],y[tr],1.)))]
    else:S=[abs(y),abs(y-D0@lad(D0[tr],y[tr])),abs(y-D1@lad(D1[tr],y[tr]))]
    say(f'EM   last days, {"Brier" if o=="a" else "average miss in points"}: no movement {S[0][te].mean():.5f}, plain drift {S[1][te].mean():.5f}, with the five signals {S[2][te].mean():.5f}');ok=[]
    for n,s in(('no movement',S[0]),('plain drift',S[1])):
      e=(S[2]-s)[te];z={}
      for w in('d','g'):
        _,ix=np.unique(u[w][1][te],return_inverse=True);a,c=np.bincount(ix,e),np.bincount(ix);k=np.random.default_rng(1).integers(0,len(c),(B,len(c)));z[w]=np.percentile(a[k].sum(1)/c[k].sum(1),[2.5,97.5])
      ok.append(z['d'][1]<0);say(f'EM   signals against {n}: {e.mean():+.5f} ({100*e.mean()/s[te].mean():+.2f}%) days [{z["d"][0]:+.5f}, {z["d"][1]:+.5f}] games [{z["g"][0]:+.5f}, {z["g"][1]:+.5f}]')
    OUT[o]=all(ok);say(f'EM   TOGETHER {"PASSES" if all(ok) else "does not pass"}')
    k_=100 if o=='a' else 1;bar=5 if o=='a' else .5
    for j,n in enumerate(SIG):
      z=Z[:,j];F=np.c_[one,p0,z]
      def slope(y,m=None):m=one>0 if m is None else m;return k_*np.linalg.lstsq(F[m],y[m],rcond=None)[0][2]
      rg={}
      for w in('d','g'):
        c,ix=u[w];xx=np.array([(F[ix==i].T@F[ix==i]) for i in range(c)]);xy=np.array([F[ix==i].T@y[ix==i] for i in range(c)]);kk=np.random.default_rng(1).integers(0,c,(B,c));rg[w]=np.percentile([k_*np.linalg.solve(xx[q].sum(0),xy[q].sum(0))[2] for q in kk],[.25,99.75])
      q=np.quantile(z,[.2,.8]);lo,hi=z<=q[0],z>=q[1];gap=k_*(y[hi].mean()-y[lo].mean());b,e,l=slope(y),slope(y,tr),slope(y,te);v=y2==y2
      off=rg['d'][0]*rg['d'][1]>0 and e*l>0 and b*gap>0;res='LEAD' if off and abs(gap)>=bar else 'real but too small' if off else 'nothing';OUT[o,n]=res
      say(f'EM   {n:18} slope {b:+.3f} days [{rg["d"][0]:+.3f}, {rg["d"][1]:+.3f}] games [{rg["g"][0]:+.3f}, {rg["g"][1]:+.3f}] | first {e:+.3f} last {l:+.3f} | top fifth less bottom {gap:+.2f} ({lo.sum()}, {hi.sum()}) | with later books {slope(np.where(v,y2,0),v):+.3f} | {res}')
  return OUT
if __name__=='__main__':
  for f in('EARLY_MOVE_V1.md','earlymove.py','nbasignal.py','test_earlymove.py'):print('EM file',f,hashlib.sha256(open(f,'rb').read()).hexdigest()[:16])
  from common import unlock,lock
  import nbabox;from nbastore import Store
  g_=lambda *a:subprocess.run(['git',*a],capture_output=True,check=True).stdout;g_('fetch','-q','--depth','1','origin','clockpast');C=json.loads(gzip.decompress(unlock(json.loads(g_('show','FETCH_HEAD:nba.json')))))
  A=Store(g_('remote','get-url','origin').decode().strip(),'nba-staging',lock,unlock,auth=g_('config','--get-all','http.https://github.com/.extraheader').decode().strip()).load();b,_=nbabox.frames(A);T=build(C,Box(b,{i:ts(r['tip']) for i,r in A['g'].items()}),json.load(open('p2teams.json')));cover(*T)
  if sys.argv[1:]==['run']:study(T[0])
