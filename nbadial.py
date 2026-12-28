"""The payout dial on the NBA. Totals only. python nbadial.py"""
import os
HERE_=os.path.dirname(os.path.abspath(__file__));S=open(HERE_+'/nbarecipe.py').read();S=S[:S.index("for top in(1,2):")]
a="o.append(dict(d=r['d'],";assert S.count(a)==1
exec(compile(S.replace(a,a+"l=r['l'],a=STAT.get(('nba',r['mk'],r['p']),{}).get(r['d'],0),"),'nbarecipe.py','exec'))
import numpy as np
BM=collections.defaultdict(dict)
for q in list(S1.values())+list(S2.values()):
  for r in q:BM[r['mk']][r['d'],r['p'],r['l']]=(r['l'],r['a'],r['late'])
BM={m:list(v.values()) for m,v in BM.items()};GP={};CUT_=0
def gain(m,l,d,h):
  c=(m,l,d,h)
  if c not in GP:
    q=[x for x in BM[m] if x[2]!=h and .7*l<=x[0]<=1.4*l];GP[c]=st.mean((v>a-d)-(v>a) for a,v,_ in q) if len(q)>=80 else None
  return GP[c]
def opts(r):
  c=r['sc']*.5373/r['x'];e=c-r['f'];o=[(min(.95,max(.02,c)),1.87*r['x'],r['y'],0)];s=max(1,round(.15*r['l']))
  for k in(-2,-1,1,2):
    n=r['l']+k*s
    if n<.5:continue
    g=gain(r['mk'],r['l'],r['l']-n,r['late'])
    if g is None:continue
    f=r['f']+(g if r['s']=='o' else -g)
    if abs(f-r['f'])<.02 or not .2<f<.9:continue
    o.append((min(.95,max(.02,f+e)),(.93-CUT_)/f,int((r['a']>n)==(r['s']=='o')),1 if f>r['f'] else -1))
  return o
W_=.02
def solve(P,z,lo=8,hi=10.5):
  kf=lambda r:r['g']
  if len({kf(r) for r in P})<z:kf=lambda r:(r['g'],r['t'])
  by=collections.defaultdict(list)
  for r in P:
    for o in opts(r):by[kf(r)].append((o,r))
  if len(by)<z:return None
  nb=int(math.log(hi)/W_)+2;A=np.full((z+1,nb),-1e9);A[0,0]=0;back=[]
  for g,O in by.items():
    O=sorted(O,key=lambda x:-x[0][0]*x[0][1])[:50];N=A.copy();ch=np.full((z+1,nb),-1)
    for i,(o,r) in enumerate(O):
      s=int(round(math.log(o[1])/W_))
      if s<=0 or s>=nb:continue
      c=A[:-1,:nb-s]+math.log(o[0]);t=N[1:,s:];m=c>t;t[m]=c[m];ch[1:,s:][m]=i
    back.append((O,ch));A=N
  a_=math.ceil(math.log(lo)/W_);row=A[z,a_:]
  if row.max()<-1e8:return None
  k=int(row.argmax())+a_;q=z;L=[]
  for O,ch in back[::-1]:
    i=ch[q,k]
    if i>=0:
      o,r=O[i];L.append((o,r));q-=1;k-=int(round(math.log(o[1])/W_))
      if q==0:break
  return L if q==0 else None
def pool(q,oo,used):return [r for r in q if (r['s']=='o' and r['x']*1.87<=1.951 or r['s']=='u' and not oo) and r['p'] not in used]
def one(w,q,oo,z,used):
  if w=='a':
    X_=two_([r for r in q if r['p'] not in used],z,.01,0,oo)
    if not X_:return None
    L=X_[0];return all(r['y'] for r in L),PAYZ[z]*math.prod(r['x'] for r in L),{r['p'] for r in L},z-sum(r['y'] for r in L)
  L=solve(pool(q,oo,used),z)
  return L and (all(o[2] for o,_ in L),math.prod(o[1] for o,_ in L),{r['p'] for _,r in L},z-sum(o[2] for o,_ in L))


TG=(3,4,5,6,8,10,15,20);PF={2:1.0,3:.994,4:.981,5:.875}
def sall(P,cap=60):  # one pass, every payout and 2 to 5 legs: target -> best slip
  out={};ng=len({r['g'] for r in P})
  for kf,zs in((lambda r:r['g'],[z for z in(2,3,4,5) if z<=ng]),(lambda r:(r['g'],r['t']),[z for z in(2,3,4,5) if z>ng])):
    if not zs:continue
    by=collections.defaultdict(list)
    for r in P:
      for o in OPT(r):by[kf(r)].append((o,r))
    nb=int(math.log(29)/.02)+2;A=np.full((6,nb),-1e9);A[0,0]=0;back=[]
    for g,O in by.items():
      O=sorted(O,key=lambda x:-x[0][0]*x[0][1])[:cap];N=A.copy();ch=np.full((6,nb),-1)
      for i,(o,r) in enumerate(O):
        s=int(round(math.log(o[1])/.02))
        if s<=0 or s>=nb:continue
        c=A[:-1,:nb-s]+math.log(o[0]);t=N[1:,s:];m=c>t;t[m]=c[m];ch[1:,s:][m]=i
      back.append((O,ch));A=N
    for t in TG:
      for z in zs:
        lo=math.ceil(math.log(t/PF[z])/.02);hi=int(math.log(t*1.25/PF[z])/.02)+1;row=A[z,lo:min(hi,nb)]
        if not len(row) or row.max()<-1e8:continue
        k=int(row.argmax())+lo;v=float(row.max());q=z
        if t in out and out[t][0]>=v:continue
        L=[]
        for O,ch in back[::-1]:
          i=ch[q,k]
          if i>=0:
            o,r=O[i];L.append((o,r));q-=1;k-=int(round(math.log(o[1])/.02))
            if q==0:break
        if q==0:out[t]=(v,L)
  return {t:v[1] for t,v in out.items()}
def report(tag,D,pools):
  for oo in(1,0):
    for nm,pf in pools:
      if nm=='ours + any under' and oo:continue
      R=collections.defaultdict(lambda:collections.defaultdict(list));gm=collections.defaultdict(set)
      for k,q in D.items():
        gm[k[0]]|={r['g'] for r in q}
        for t,L in sall(pf(k,q,oo)).items():R[t][k[0]].append((int(all(o[2] for o,_ in L)),PF[len(L)]*math.prod(o[1] for o,_ in L),len(L),math.exp(sum(math.log(o[0]) for o,_ in L)),st.mean(o[3]==0 for o,_ in L)))
      for t in TG:
        B=R[t];ds=sorted(B)
        if len(ds)<8:continue
        m=lambda f,z=None:st.mean(st.mean(f(x) for x in B[d]) for d in (z or ds));bk=lambda z:f"{m(lambda x:x[0]*x[1],z):.2f}" if len(z)>=4 else 'few';h=len(ds)//2
        print(f"  PAIR {tag} {'OVERS' if oo else 'BOTH '} {nm:17} {t:2}x days {len(ds)} legs {m(lambda x:x[2]):.1f} pays {m(lambda x:x[1]):4.1f} said {100*m(lambda x:x[3]):.0f} won {100*m(lambda x:x[0]):4.1f}% back {bk(ds)} halves {bk(ds[:h])} {bk(ds[h:])} | busy {bk([d for d in ds if len(gm[d])>=8])} fewer {bk([d for d in ds if len(gm[d])<8])} | regular {100*m(lambda x:x[4]):.0f}%")

OPT=opts
good=lambda k,q,oo:pool(q,oo,())
every=lambda k,q,oo:[dict(r,sc=r['raw']) for r in q if r['s']=='o' or not oo]
for tag,D in(('NBA season',S1),('NBA UNDERDOG',S2)):report(tag,D,(('ours',good),('every prop',every)))
