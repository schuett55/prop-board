"""2 leg slips up close: by stretch of the season, dollars, cold spells, games the rules were not built on. Dec 28, 2026. Prints totals only. python twodeep.py season|month"""
import os
S_=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'twoleg.py')).read()
a='''  VER=[('now',{})''';assert S_.count(a)==1
NEW='''  PART_='season' if tag.lower().startswith('season') else 'month'
  for oo in(0,1):
    for z in(2,3,4,5):
      for top in((1,2) if z==2 else (1,)):
        X=[(k[0],)+grade(L,z) for k,q in D.items() for L in build(q,z,oo,top=top)]
        if len(X)<12:print('  too few',oo,z,len(X));continue
        by=collections.defaultdict(list)
        for x in X:by[x[0]].append(x[2])
        days=sorted(by);n=f"{'overs' if oo else 'both '} {z} legs, first {top}"
        cut=lambda v:f"{len(v)} days, back {st.mean(st.mean(by[d]) for d in v):.2f}"
        k4=[days[i*len(days)//4:(i+1)*len(days)//4] for i in range(4)]
        # one real run through the season: pick one sportsbook's turn per day, 2000 times
        E_=[];C_=[];W_=[]
        for _ in range(2000):
          t=0;c=m=0;w=0
          for d in days:
            r=random.choice(by[d]);t+=5*(r-1);w+=r>1;c=0 if r>1 else c+1;m=max(m,c)
          E_.append(t);C_.append(m);W_.append(w)
        E_.sort();C_.sort()
        print(f"  UP CLOSE {n}: hit {100*st.mean(x[1]==z for x in X):.1f}% ({len(X)}), said {100*st.mean(x[5] for x in X) if len(X[0])>5 else 0:.1f}, back {st.mean(x[2] for x in X):.2f} | quarters "+' / '.join(cut(v) for v in k4)+f" | $5 a day over {len(days)} days: middle {E_[1000]:+.0f}, bad run {E_[200]:+.0f}, good run {E_[1800]:+.0f}, ended up {100*st.mean(e>0 for e in E_):.0f}% of runs, winning days {st.mean(W_):.0f}, longest cold spell middle {C_[1000]}, bad {C_[1800]}")
        nw=[x for x in X if x[0]>='2026-12-26'];print(f"     Dec 26 on: {len(nw)} slips"+(f", legs {100*sum(x[1] for x in nw)/z/len(nw):.0f}%, all hit {100*st.mean(x[1]==z for x in nw):.0f}%, back {st.mean(x[2] for x in nw):.2f}" if nw else ''))
        su=[x for x in X if __import__('datetime').date.fromisoformat(x[0][:10]).weekday()==6];ot=[x for x in X if x not in su]
        for nm_,q in(('Sundays',su),('other days',ot)):
          if len(q)>9:print(f"     {nm_}: {len(q)} slips, hit {100*st.mean(x[1]==z for x in q):.1f}%, back {st.mean(x[2] for x in q):.2f}")
  # what kind of pairs hit
  for oo in(0,1):
    P2=[(k[0],L,grade(L,2)) for k,q in D.items() for L in build(q,2,oo,top=2)]
    kinds=collections.defaultdict(list)
    for d,L,g_ in P2:
      kinds['both legs score .95+' if min(r['v'] for r in L)>=.95 else 'a leg under .95'].append(g_)
      kinds[f"unders {sum(not OV(r) for r in L)}"].append(g_)
      kinds['same game' if len({r['g'] for r in L})==1 else 'two games'].append(g_)
      for r in L:kinds['has '+r['mk']+(' o' if OV(r) else ' u')].append(g_)
    for n,v in sorted(kinds.items(),key=lambda x:-len(x[1])):
      if len(v)>=25:print(f"  PAIR {'overs' if oo else 'both '} {n:42} {len(v):4} slips, hit {100*st.mean(g_[0]==2 for g_ in v):.1f}%, back {st.mean(g_[1] for g_ in v):.2f}")
  sys.exit()
'''
exec(compile(S_.replace(a,NEW+a),'twoleg.py','exec'))
