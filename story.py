"""Whole slips that tell one game's story: one team ahead and running, the other behind and throwing. How often do all the legs hit together, against the books' chances multiplied? Season closing lines. Dec 28, 2026. Prints totals only."""
import os
HERE=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE+'/check.py').read();exec(SRC.split("if PART=='season':")[0]);import itertools
SPR={}
for gid,g in S['g'].items():
  A,H=[TM.get(g[x].split()[-1]) for x in('a','h')];sp=[(abs(ip(o)-.52),pt) for b,mk,p,pt,o,u in g['r'] if mk=='spreads' and pt is not None and o is not None and b!='underdog' and TM.get(p.split()[-1])==H]
  if sp:SPR[gid]={H:min(sp)[1],A:-min(sp)[1]}
B=collections.defaultdict(list)
for r in Q:
  if r['s']=='o' and .38<=r['f']<=.62:B[r['g'],r['p'],r['mk']].append(r)
G=collections.defaultdict(lambda:collections.defaultdict(list))  # game -> (team, kind) -> bets
KIND={'player_pass_attempts':('QB','throws'),'player_pass_completions':('QB','comps'),'player_pass_yds':('QB','passyds'),'player_rush_attempts':('RB','carries'),'player_rush_yds':('RB','rushyds'),'player_receptions':('X','catches'),'player_reception_yds':('X','recyds'),'player_kicking_points':('K','kick'),'player_field_goals_made':('K','fgs')}
for (g,p,mk),v in B.items():
  if mk not in KIND:continue
  po,kd=KIND[mk];pos=v[0]['pos']
  if po=='QB' and pos!='QB' or po=='RB' and pos!='RB':continue
  if po=='X':kd=('rb' if pos=='RB' else 'te' if pos=='TE' else 'wr')+kd
  y=st.mean(r['y'] for r in v)
  G[g][v[0]['t'],kd].append(dict(p=p,f=st.mean(r['f'] for r in v),y=int(y>=.5),d=v[0]['d'],dec=st.mean(r['dec'] for r in v)))
dd=sorted({b['d'] for z in G.values() for v in z.values() for b in v});MID=dd[int(len(dd)*.55)]
PAYS={2:3.5,3:6.5,4:12,5:20}
def tell(n,A,Z,side=lambda k:1):  # A: legs on the team ahead, Z: legs on the team behind. '-' in front of a leg means under
  W=[]
  for g,z in G.items():
    ts=sorted({t for t,_ in z})
    if len(ts)!=2:continue
    for a,b in(ts,ts[::-1]):
      L=[z.get((a,k.lstrip('-')),[]) for k in A]+[z.get((b,k.lstrip('-')),[]) for k in Z];un=[k[0]=='-' for k in A+Z]
      if any(not x for x in L):continue
      c=[q for q in itertools.product(*L) if len({x['p'] for x in q})==len(q)]
      for q in c:
        P=1;y=1
        for x,u in zip(q,un):P*=1-x['f'] if u else x['f'];y*=(1-x['y']) if u else x['y']
        W.append((g,q[0]['d'],P,y,1/len(c),SPR.get(g,{}).get(a)))
  s=lambda q:sum(w[4] for w in q);h=lambda q:sum(w[3]*w[4] for w in q)/s(q);e=lambda q:sum(w[2]*w[4] for w in q)/s(q);k=len(A+Z)
  if len({w[0] for w in W})<40:return print(f'  STORY {n:62} too few ({len({w[0] for w in W})} games)')
  # what all overs in these legs really hit on their own, so a weak bet type is not blamed on the pairing
  D=collections.defaultdict(list);[D[w[0]].append(w) for w in W];K=list(D);bs=[]
  for _ in range(400):
    q=[w for g in random.choices(K,k=len(K)) for w in D[g]];bs.append(h(q))
  bs.sort();pay=PAYS[k]
  a,b=[w for w in W if w[1]<MID],[w for w in W if w[1]>=MID];fv=[w for w in W if w[5] is not None and w[5]<=-3];dg=[w for w in W if w[5] is not None and w[5]>=3];f=lambda q:f"{100*h(q):.1f} of {100*e(q):.1f} ({len({w[0] for w in q})})" if q else '-'
  print(f"  STORY {n:62} games {len(D):3} all hit {100*h(W):4.1f}% [{100*bs[20]:.1f} to {100*bs[-21]:.1f}], said {100*e(W):4.1f}%, lift {100*(h(W)/e(W)-1):+4.0f}% | at full {pay}x back {h(W)*pay:.2f}, breaks even at {1/h(W) if h(W) else 0:.2f}x, a cut of {100*(1-1/(h(W)*pay)) if h(W) else 0:.0f}% | halves {f(a)} / {f(b)} | ahead team favored 3+ {f(fv)}, underdog 3+ {f(dg)}")
print('STORY games',len(G),'split at',MID)
C='carries';TH='throws'
print('STORY two legs');
for n,A,Z in(('back carries + other QB throws',[C],[TH]),('back carries + other QB completions',[C],['comps']),('back rush yards + other QB throws',['rushyds'],[TH]),('back rush yards + other QB completions',['rushyds'],['comps']),('back carries + other QB pass yards',[C],['passyds']),('kicker + own back carries',['kick',C],[]),('back carries + other team WR catches',[C],['wrcatches']),('back carries + other team RB catches',[C],['rbcatches']),('back carries + other team TE catches',[C],['tecatches']),('back carries over + other back carries UNDER',[C],['-'+C]),('back carries over + own QB throws UNDER',[C,'-'+TH],[]),('both QBs throws',[TH],[TH]),('both QBs pass yards',['passyds'],['passyds']),('WR yards + other WR yards',['wrrecyds'],['wrrecyds'])):tell(n,A,Z)
print('STORY three legs')
for n,A,Z in(('carries + kicker, other QB throws',[C,'kick'],[TH]),('carries + kicker, other QB completions',[C,'kick'],['comps']),('rush yards + kicker, other QB throws',['rushyds','kick'],[TH]),('rush yards + kicker, other QB completions',['rushyds','kick'],['comps']),('carries, other QB throws + RB catches',[C],[TH,'rbcatches']),('carries, other QB throws + WR catches',[C],[TH,'wrcatches']),('carries, other QB comps + TE catches',[C],['comps','tecatches']),('carries, other RB catches + WR catches',[C],['rbcatches','wrcatches']),('carries, other WR catches + TE catches',[C],['wrcatches','tecatches']),('carries over, own QB throws UNDER, other QB throws over',[C,'-'+TH],[TH]),('carries over, other back carries UNDER, other QB throws over',[C],['-'+C,TH]),('carries over, own QB throws UNDER, other back carries UNDER',[C,'-'+TH],['-'+C]),('carries + kicker, other back carries UNDER',[C,'kick'],['-'+C])):tell(n,A,Z)
print('STORY four legs')
for n,A,Z in(('carries + kicker, other QB throws + RB catches',[C,'kick'],[TH,'rbcatches']),('carries + kicker, other QB throws + WR catches',[C,'kick'],[TH,'wrcatches']),('rush yards + kicker, other QB comps + WR catches',['rushyds','kick'],['comps','wrcatches']),('carries over, own QB throws UNDER, other back UNDER, other QB over',[C,'-'+TH],['-'+C,TH]),('carries, other QB throws + RB catches + WR catches',[C],[TH,'rbcatches','wrcatches'])):tell(n,A,Z)
print('STORY single legs in this group')
for k in sorted({k for z in G.values() for _,k in z}):
  v=[b for z in G.values() for (t,kk),x in z.items() if kk==k for b in x];print(f"  {k:10} said {100*st.mean(b['f'] for b in v):.1f} hit {100*st.mean(b['y'] for b in v):.1f} ({len(v)})")
