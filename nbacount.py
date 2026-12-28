"""Which sportsbooks the saved NBA lines come from. Counts only."""
import collections,nbapast
C=nbapast.load('close');n=collections.Counter();two=collections.Counter();main=collections.Counter();gm=collections.defaultdict(set);mo=collections.Counter()
for i,g in C.items():
  for b,mk,p,pt,o,u in g['r']:
    if mk in('spreads','totals'):continue
    n[b]+=1;t=u is not None and not mk.endswith('+');two[b]+=t
    if t:gm[b].add(i);mo[b,g['t'][:7]]+=1
print('book, lines, two-way, games with two-way, two-way by month')
for b,c in n.most_common(60):print(f"{b:18}{c:8}{two[b]:8}{len(gm[b]):5}  {mo[b,'2026-10']} {mo[b,'2026-11']} {mo[b,'2026-12']}")
M=nbapast.load('moves');k=collections.Counter(b for g in M.values() for _,_,b,_ in g.get('b') or []);print('history',dict(k))
