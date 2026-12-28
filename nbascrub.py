"""The full scrub and his 2 or 3 slips a day plan on the NBA, by size of the night. Alt chances learned from the other half only. Totals only. python nbascrub.py"""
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
A4,B4,A3=('s',1,4),('s',0,4),('a',1,3)
PL={'app today: 4 overs, 4 both':[('a',1,4),('a',0,4)],'app today: 3 overs, 3 both':[A3,('a',0,3)],'ONE scrub: 4 overs':[A4],'ONE scrub: 4 both':[B4],'TWO scrub: 4 overs, 4 both':[A4,B4],'THREE scrub: overs, both, overs':[A4,B4,A4],'SIX scrub':[A4,B4]*3,'TWO scrub, alt prices 3% worse':[A4,B4,.03]}
for tag,D in(('season',S1),('UNDERDOG',S2)):
  gm={d:len({r['g'] for (dd,b),q in D.items() if dd==d for r in q}) for d in {k[0] for k in D}}
  print('  NBA PAIR',tag,'nights',len(gm),'with 8+ games',sum(v>=8 for v in gm.values()))
  for n,pl in PL.items():
    CUT_=next((x for x in pl if isinstance(x,float)),0);by=collections.defaultdict(list)
    for k,q in D.items():
      used=set();R=[]
      for x in pl:
        if isinstance(x,float):continue
        s=one(x[0],q,x[1],x[2],used)
        if s:R.append((int(s[0]),s[1],s[3]));used|=s[2]
      if R:by[k[0]].append(R)
    def row(ds):
      if len(ds)<5:return 'few'
      m=lambda f:st.mean(st.mean(f(R) for R in by[d]) for d in ds)
      return f"{100*m(lambda R:any(a for a,_,_ in R)):4.1f}% win, one off {100*m(lambda R:any(c==1 for _,_,c in R)):3.0f}%, back {m(lambda R:sum(a*b for a,b,_ in R))/m(len):.2f} ({len(ds)})"
    ds=sorted(by);h=len(ds)//2
    print(f"  NBA PAIR {tag} {n:34} pays {st.mean(b for v in by.values() for R in v for _,b,_ in R):4.1f}x | all {row(ds)} | first half {row(ds[:h])} | second {row(ds[h:])} | 8+ games {row([d for d in ds if gm[d]>=8])} | fewer {row([d for d in ds if gm[d]<8])}")
