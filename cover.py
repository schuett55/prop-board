"""What the saved season holds of Underdog's own closing lines, by month. Prints totals only."""
import collections,past
S=past.load();C=collections.defaultdict(collections.Counter)
for i,g in S['g'].items():
  m=g['t'][:7];C[m]['games']+=1;u=[r for r in g['r'] if r[0]=='underdog'];C[m]['games with Underdog']+=bool(u);C[m]['lines']+=len(u);C[m]['has over price']+=sum(r[4] is not None for r in u);C[m]['has under price']+=sum(r[5] is not None for r in u);C[m]['over not 1x']+=sum(r[4] not in(None,1,1.0) for r in u);C[m]['over 1.12x+ in feed']+=sum((r[4] or 0)>=1.12 for r in u);C[m]['early']+=sum('@' in r[1] for r in u);C[m]['td']+=sum('td' in r[1] for r in u);C[m]['books']=max(C[m]['books'],len({r[0] for r in g['r']}))
for m in sorted(C):print('SEASON',m,dict(C[m]))
