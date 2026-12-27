"""Is a 5 leg slip better as a 4 without its weakest leg? Rebuilds today's slips on past games (check.py's rules) and drops one leg. Prints totals only.
python betteras.py season|month"""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__))
SRC=open(HERE_+'/check.py').read();assert SRC.count('def everything(tag):')==1
NEW='''
PAYS={2:3.5,3:6.5,4:12,5:20}
def std(L):
  m=1
  for r in L:m*=r['dec']/1.87 if ADJ else 1
  return PAYS[len(L)]*m
ADJ=1
won=lambda L:all(r['y'] for r in L)
def everything(tag):
  for box,oo in(('both',0),('overs only',1)):
    for z in(5,4,3):
      SL=[(d,L) for (d,b),q in D.items() for L in shuffled(q,z,5,oo=oo) if len(L)==z];n=len(SL)
      if n<30:print(f'BETTER {tag} {box} {z} legs: too few ({n})');continue
      worst=lambda L:min(L,key=lambda r:r['f']*r['dec']);low=lambda L:min(L,key=lambda r:r['f']);top=lambda L:max(L,key=lambda r:r['f']*r['dec']);drop=lambda L,x:[r for r in L if r is not x]
      V={'as built':[(d,L) for d,L in SL],'without the worst value leg':[(d,drop(L,worst(L))) for d,L in SL],'without the lowest chance leg':[(d,drop(L,low(L))) for d,L in SL],'without the best leg (to compare)':[(d,drop(L,top(L))) for d,L in SL]}
      print(f'BETTER {tag} {box}, slips of {z}: {n}')
      for k,X in V.items():
        G=collections.defaultdict(list);[G[d].append(won(L)*std(L)) for d,L in X];v=[(sum(a),len(a)) for a in G.values()];b=two([(lambda s:sum(a for a,_ in s)/sum(c for _,c in s))(random.choices(v,k=len(v))) for _ in range(500)])
        h=lambda q:f"{100*st.mean(won(L) for d,L in q):.1f}% back {st.mean(won(L)*std(L) for d,L in q):.2f}" if q else 'none'
        print(f"  {k:34} all hit {h(X)} [{b[0]:.2f} to {b[1]:.2f}] || first half {h([x for x in X if x[0]<MID])} || second half {h([x for x in X if x[0]>=MID])}")
      for k,f in(('worst value leg',worst),('lowest chance leg',low),('best leg',top)):
        q=[f(L) for d,L in SL];print(f"  the {k}: said {100*st.mean(r['f'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f}, needed to help {100*st.mean(PAYS[z-1]/PAYS[z]/(r['dec']/1.87) for r in q):.1f}")
  sys.exit()
def everything_old(tag):'''
exec(compile(SRC.replace('def everything(tag):',NEW),'check.py','exec'))
