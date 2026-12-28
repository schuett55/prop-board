"""The Hail Mary replayed: how often it wins, misses by one, and Standard against Flex. His thought, Dec 28, 2026. Totals only. python hmflex.py season|month"""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE_+'/check.py').read()
i=SRC.index("  for z in(3,4,5):table('SEASON: HAIL MARY");j=SRC.index("else:\n  import offs")
SRC=SRC[:i]+'''  for z in(3,4,5):
    X=[(k[0],)+grade(L,z)+(math.prod(1/r['dec'] for r in L),math.prod(r['f'] for r in L)) for k,q in D.items() for L in hm(q,z,3)]
    by=collections.defaultdict(list);[by[x[0]].append(x) for x in X]
    m=lambda f:st.mean(st.mean(f(x) for x in v) for v in by.values())
    won=[x for x in X if x[1]==z];R=random.Random(3);T1=[];T2=[];C=[]
    for _ in range(800):
      a=b=c=mx=0
      for d in sorted(by):x=R.choice(by[d]);a+=3*(x[2]-1);b+=3*(x[3]-1);c=0 if x[1]==z else c+1;mx=max(mx,c)
      T1.append(a);T2.append(b);C.append(mx)
    q=lambda t:(sorted(t)[80],st.median(t),sorted(t)[720])
    print(f"PAIR HM {z} legs: days {len(by)} slips {len(X)}, pays {st.mean(x[4] for x in X):.1f}x, all hit {100*m(lambda x:x[1]==z):.1f}%, books said {100*m(lambda x:x[6]):.1f}, missed by one {100*m(lambda x:x[1]==z-1):.1f}%, by two {100*m(lambda x:x[1]==z-2):.1f}% | back Standard {m(lambda x:x[2]):.2f} Flex {m(lambda x:x[3]):.2f} | Flex gave something back {100*m(lambda x:x[3]>0):.0f}% of days, on a one leg miss {st.mean([x[3] for x in X if x[1]==z-1] or [0]):.2f}x, on a win {st.mean([x[3] for x in won] or [0]):.1f}x against {st.mean([x[2] for x in won] or [0]):.1f}x | $3 a day over {len(by)} days: Standard bad, middle, good {[round(v) for v in q(T1)]}, Flex {[round(v) for v in q(T2)]}, usual cold spell {st.median(C):.0f}")
    LB=[r for k,q_ in D.items() for L in hm(q_,z,3) if sum(r['y'] for r in L)==z-1 for r in L if not r['y']];AL=[r for k,q_ in D.items() for L in hm(q_,z,3) for r in L]
    print(f"PAIR HM   the leg that broke it: touchdown {100*st.mean(r['td'] for r in LB):.0f}% of the time, touchdowns are {100*st.mean(r['td'] for r in AL):.0f}% of legs; TD legs hit {100*st.mean(r['y'] for r in AL if r['td']):.0f}, others {100*st.mean(r['y'] for r in AL if not r['td']):.0f}")
'''+SRC[j:]
SRC=SRC.replace("def everything(tag):","import math\ndef everything(tag):\n  if PART!='season':sys.exit()\n  return\ndef everything_old(tag):",1)
exec(compile(SRC,HERE_+'/check.py','exec'))
