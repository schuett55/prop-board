"""What Locks looks at and what each limit throws out (his ask, Dec 28, 2026, 8:02 PM): every bet type, both sides, the same bet counted once, then looser versions of the pair. 2024, 2025, 2026 and Underdog's month. Totals only. python locksrev.py"""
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
print('LK 1 WHAT A DAY LOOKS LIKE, one app, days with 2+ games');CUTS=[('every bet, both sides, 3+ books',lambda r:1),('full game only',full),('books say 56%+',lambda r:r['f']>=.56),('and a fair price, worth .93+',lambda r:r['raw']>=.93),('and unders',u_),('and not catches or interceptions',lambda r:mk(r) not in('receptions','pass_interceptions'))]
for te in TE:
  P=collections.defaultdict(list);[P[r['d'],r['b']].append(r) for r in A_[te] if len(ALLG[te][r['d']])>1];o=[];Q=P
  for n,f in CUTS:Q={k:[r for r in v if f(r)] for k,v in Q.items()};o.append(f"{n} {st.mean(len(v) for v in Q.values()):.1f}")
  print(f'  LK DAY {te} days {len({k[0] for k in P})}:',' > '.join(o))
print('LK 2 LIKELY PICKS (56%+) AT A FAIR PRICE (.93+), by bet type and side')
L56=lambda r:full(r) and r['f']>=.56 and r['raw']>=.93
leg('all of them',L56);leg('all unders',lambda r:L56(r) and u_(r));leg('all overs',lambda r:L56(r) and o_(r))
for (m,s),n in KS_.most_common():leg(f"{m} {'over' if s=='o' else 'under'}",lambda r:L56(r) and mk(r)==m and r['s']==s)
print('LK 3 BY CHANCE AND PRICE')
good=lambda r:full(r) and u_(r) and mk(r) not in('receptions','pass_interceptions')
for lo,hi in((.5,.53),(.53,.56),(.56,.6),(.6,.66),(.66,.99)):
  for a,b in((.9,.93),(.93,.96),(.96,9)):
    for n,g in(('good unders',good),('catches under',lambda r:full(r) and u_(r) and mk(r)=='receptions' and r['l']>.5),('all overs',lambda r:full(r) and o_(r))):leg(f'{n} {lo} to {hi}, worth {a} to {b}',lambda r:g(r) and lo<=r['f']<hi and a<=r['raw']<b,60)
for n,f in(('early lines, unders, 56%+ .93+',lambda r:not full(r) and u_(r) and r['f']>=.56 and r['raw']>=.93),('early lines, overs, 56%+ .93+',lambda r:not full(r) and o_(r) and r['f']>=.56 and r['raw']>=.93),('pass yards overs .97+, any chance',lambda r:full(r) and o_(r) and mk(r)=='pass_yds' and r['raw']>=.97),('pass yards overs .95+, any chance',lambda r:full(r) and o_(r) and mk(r)=='pass_yds' and r['raw']>=.95)):leg(n,f)
print('LK 4 THE PAIR, looser and tighter: every app day counted once, days with 2+ games')
def kinds(te):  # bet types that beat their price in the OTHER seasons
  K=collections.defaultdict(list)
  for t in T3:
    if t!=te:
      for r in A_[t]:
        if L56(r):K[mk(r),r['s']].append(r['y']*r['dec'])
  return {k for k,v in K.items() if len(v)>=80 and st.mean(v)>=1.02}
KD={te:kinds(te) for te in TE}
def pair(n,rule,score=lambda r:r['raw']):
  o=[];AL=[]
  for te in TE:
    P=collections.defaultdict(list);[P[r['d'],r['b']].append(r) for r in A_[te] if len(ALLG[te][r['d']])>1];v=[];big=[0,0]
    for (d,b),X in P.items():
      Z=sorted((r for r in X if rule(te,r)),key=lambda r:-score(r));L=Z[:1]+[r for r in Z if Z and r['g']!=Z[0]['g'] and r['p']!=Z[0]['p']][:1];ok=len(L)==2
      if len(ALLG[te][d])>9:big[0]+=ok;big[1]+=1
      if ok:v.append((d,int(L[0]['y'] and L[1]['y']),L[0]['dec']*L[1]['dec'],L[0]['f']*L[1]['f']))
    if te!='UD':AL+=[(te,)+x for x in v]
    o.append(f"{te} shows {100*len(v)/max(1,len(P)):.0f}% of days, big {100*big[0]/max(1,big[1]):.0f}%, won {100*st.mean(x[1] for x in v):.0f} back {st.mean(x[1]*x[2] for x in v):.2f} ({len(v)})" if len(v)>3 else f'{te} few ({len(v)})')
  if len(AL)<10:return
  C=collections.defaultdict(list);[C[x[0],x[1]].append(x[2]*x[3]) for x in AL];c=[(sum(v),len(v)) for v in C.values()];b=sorted((lambda s:sum(p for p,_ in s)/sum(q for _,q in s))(rnd.choices(c,k=len(c))) for _ in range(400))
  print(f"  LK PAIR {n:44} all 3: won {100*st.mean(x[2] for x in AL):.1f} said {100*st.mean(x[4] for x in AL):.1f} pays {st.mean(x[3] for x in AL):.2f}x back {st.mean(x[2]*x[3] for x in AL):.2f} [{b[20]:.2f} {b[-21]:.2f}] days {len(C)} | ",' | '.join(o))
G=lambda te,r:good(r);notiny=lambda r:not(mk(r)=='receptions' and r['l']<=.5)
pair('AS PLANNED 56% .93',lambda te,r:good(r) and r['f']>=.56 and r['raw']>=.93)
pair('same, likeliest first',lambda te,r:good(r) and r['f']>=.56 and r['raw']>=.93,lambda r:r['f'])
for lo,fl in((.54,.93),(.55,.93),(.58,.93),(.6,.92),(.56,.9),(.56,.91),(.54,.95),(.52,.97)):pair(f'good unders {lo} {fl}',lambda te,r:good(r) and r['f']>=lo and r['raw']>=fl)
pair('+ catches unders 56% .93',lambda te,r:full(r) and u_(r) and mk(r)!='pass_interceptions' and notiny(r) and r['f']>=.56 and r['raw']>=.93)
pair('+ catches unders only at .96+',lambda te,r:(good(r) and r['raw']>=.93 or full(r) and u_(r) and mk(r)=='receptions' and r['l']>.5 and r['raw']>=.96) and r['f']>=.56)
pair('+ pass yards overs .97+',lambda te,r:good(r) and r['f']>=.56 and r['raw']>=.93 or full(r) and o_(r) and mk(r)=='pass_yds' and r['raw']>=.97)
pair('+ interceptions',lambda te,r:full(r) and u_(r) and mk(r)!='receptions' and r['f']>=.56 and r['raw']>=.93)
pair('EVERY PROP, both sides 56% .93',lambda te,r:full(r) and notiny(r) and r['f']>=.56 and r['raw']>=.93)
pair('every prop, both sides 60% .93',lambda te,r:full(r) and notiny(r) and r['f']>=.6 and r['raw']>=.93)
pair('every prop, likeliest first 56% .93',lambda te,r:full(r) and notiny(r) and r['f']>=.56 and r['raw']>=.93,lambda r:r['f'])
pair('overs only 56% .93',lambda te,r:full(r) and o_(r) and r['f']>=.56 and r['raw']>=.93)
pair('bet types that won in the OTHER seasons',lambda te,r:L56(r) and notiny(r) and (mk(r),r['s']) in KD[te])
pair('one good under + best other pick 56% .95',lambda te,r:good(r) and r['f']>=.56 and r['raw']>=.93 or full(r) and notiny(r) and r['f']>=.56 and r['raw']>=.97)
pair('good unders 54% .93, else 52% .97',lambda te,r:good(r) and (r['f']>=.56 and r['raw']>=.93 or r['f']>=.52 and r['raw']>=.98))
print('LK bet types that won in the other seasons:',{str(t):sorted(f"{m} {s}" for m,s in v) for t,v in KD.items()})
