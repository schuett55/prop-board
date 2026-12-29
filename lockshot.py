"""Can Locks be hotter: stricter, a third pick, better prices, more books, rushing only, a tough run defense, his recent games (his ask, Dec 28, 2026, 8:20 PM). Totals only. python lockshot.py"""
import os,sys
H=os.path.dirname(os.path.abspath(__file__));R6=open(H+'/rebuild6.py').read();exec(compile(R6[:R6.index("BK=sorted({k[1] for t in T3")],'rebuild6.py','exec'))
A_={}
for te,f in((2024,'/tmp/q2024.pkl'),(2025,'/tmp/q2025.pkl'),(2026,'/tmp/q2026.pkl'),('UD','/tmp/qm.pkl')):A_[te]=[r for r in pickle.load(open(f,'rb'))[0]]
KS_=collections.Counter((r['mk'].partition('@')[0][7:],r['s']) for v in A_.values() for r in v)
TE=T3+('UD',);ALLG={te:collections.defaultdict(set) for te in TE}
for te in TE:
  for r in A_[te]:ALLG[te][r['d']].add(r['g'])
def one(te,f):  # each bet once, averaged over the apps that had it
  z=collections.defaultdict(list);[z[r['g'],r['p'],r['mk'],r['s'],r['l']].append(r) for r in A_[te] if f(r)]
  return [(k[0],st.mean(r['y'] for r in v),st.mean(r['f'] for r in v),st.mean(1/r['dec'] for r in v),st.mean(r['y']*r['dec'] for r in v)) for k,v in z.items()]
def leg(n,f,least=40):
  v={te:one(te,f) for te in TE};A=[x for te in T3 for x in v[te]]
  if len(A)<least:return
  C=collections.defaultdict(list);[C[x[0]].append(x[4]) for x in A];c=[(sum(x),len(x)) for x in C.values()];b=sorted((lambda s:sum(p for p,_ in s)/sum(q for _,q in s))(rnd.choices(c,k=len(c))) for _ in range(300))
  print(f"  LK LEG {n:40} n {len(A):5} said {100*st.mean(x[2] for x in A):.1f} needed {100*st.mean(x[3] for x in A):.1f} hit {100*st.mean(x[1] for x in A):.1f} back {st.mean(x[4] for x in A):.2f} [{b[15]:.2f} {b[-16]:.2f}] | "+' '.join(f"{te} {st.mean(x[4] for x in v[te]):.2f} ({len(v[te])})" if len(v[te])>14 else f"{te} few ({len(v[te])})" for te in TE))
full=lambda r:'@' not in r['mk'];mk=lambda r:r['mk'].partition('@')[0][7:]
good=lambda r:full(r) and u_(r) and mk(r) not in('receptions','pass_interceptions')
def pair(n,rule,score=lambda r:r['raw']):
  o=[];AL=[]
  for te in TE:
    P=collections.defaultdict(list);[P[r['d'],r['b']].append(r) for r in A_[te] if len(ALLG[te][r['d']])>1];v=[];big=[0,0]
    for (d,b),X in P.items():
      Z=sorted((r for r in X if rule(te,r)),key=lambda r:-score(r));L=[]
      for r in Z:
        if len(L)<N_ and all(r['g']!=x['g'] and r['p']!=x['p'] for x in L):L.append(r)
      ok=len(L)==N_
      if len(ALLG[te][d])>9:big[0]+=ok;big[1]+=1
      if ok:v.append((d,int(all(x['y'] for x in L)),PF[N_]*math.prod(x['dec'] for x in L),math.prod(x['f'] for x in L)))
    if te!='UD':AL+=[(te,)+x for x in v]
    o.append(f"{te} shows {100*len(v)/max(1,len(P)):.0f}% of days, big {100*big[0]/max(1,big[1]):.0f}%, won {100*st.mean(x[1] for x in v):.0f} back {st.mean(x[1]*x[2] for x in v):.2f} ({len(v)})" if len(v)>3 else f'{te} few ({len(v)})')
  if len(AL)<10:return
  C=collections.defaultdict(list);[C[x[0],x[1]].append(x[2]*x[3]) for x in AL];c=[(sum(v),len(v)) for v in C.values()];b=sorted((lambda s:sum(p for p,_ in s)/sum(q for _,q in s))(rnd.choices(c,k=len(c))) for _ in range(400))
  print(f"  LK PAIR {n:44} all 3: won {100*st.mean(x[2] for x in AL):.1f} said {100*st.mean(x[4] for x in AL):.1f} pays {st.mean(x[3] for x in AL):.2f}x back {st.mean(x[2]*x[3] for x in AL):.2f} [{b[20]:.2f} {b[-21]:.2f}] days {len(C)} | ",' | '.join(o))

F=lambda r:r['f'];B=lambda r,lo=.56,fl=.93:good(r) and r['f']>=lo and r['raw']>=fl;R3=lambda r:'rush' in r['mk'] and 'reception' not in r['mk'];hh=lambda r:r['hh'] if r['hh'] is not None else .5
for N_ in(2,3):
  print('LK size',N_)
  for n,c in(('as built',lambda r:B(r)),('58%+',lambda r:B(r,.58)),('60%+',lambda r:B(r,.6)),('worth .97+',lambda r:B(r,.56,.97)),('worth 1.00+',lambda r:B(r,.56,1.0)),('58%+ and .97+',lambda r:B(r,.58,.97)),('5+ books',lambda r:B(r) and r['n']>=5),('rushing only',lambda r:B(r) and R3(r)),('went under in 6+ of last 10',lambda r:B(r) and hh(r)<=.4),('went under in 5 or fewer',lambda r:B(r) and hh(r)>=.5),('tough defense, 16 hardest',lambda r:B(r) and bool(r['rk']) and r['rk']>=17),('soft defense, 16 easiest',lambda r:B(r) and bool(r['rk']) and r['rk']<=16)):pair(n,lambda te,r:c(r),F)
