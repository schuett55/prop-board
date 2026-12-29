"""Would more sportsbooks make our chances better? For each book we do not use: is it a copy, and is the middle chance closer to what happened with it in. Used by factors.py and factorsnba.py. Prints totals only."""
import math,collections,statistics as st,random
OURS={'pinnacle','fanduel','draftkings','betmgm','betrivers','fanatics','bovada','betonlineag','novig','hardrock','thescorebet'}
CAND=['bet99','elabet','sevenbet','sportzino','fliff','heritage','jazzsports','bet105','kalshi','polymarket_us','polymarket','thrillzz','tonybet','betway','stoiximan','prophetx','dst_propbuilder','betparx','onexbet','superbet_ro','rebet','courtside']
ll=lambda q,y:-math.log(max(.01,min(.99,q if y else 1-q)))
def report(L,tag):  # L: (game, {book: chance of the over}, went over) for one bet at one number
  rnd=random.Random(1);A=[x for x in L if sum(b in OURS for b in x[1])>=3];print(f'LK BOOKS {tag}: numbers with 3+ of ours {len(A)}, all numbers {len(L)}')
  md=lambda v,S:st.median(q for b,q in v.items() if b in S)
  def gain(S,Q):
    G=collections.defaultdict(list)
    for g,v,y in Q:G[g].append(1e4*(ll(md(v,OURS),y)-ll(md(v,OURS|S),y)))
    c=[(sum(z),len(z)) for z in G.values()];m=lambda s:sum(a for a,_ in s)/sum(n for _,n in s);b=sorted(m(rnd.choices(c,k=len(c))) for _ in range(200));return f'{m(c):+.1f} [{b[5]:+.1f} {b[-6]:+.1f}]'
  for c in CAND:
    Q=[x for x in A if c in x[1]]
    if len(Q)<150:
      if any(c in x[1] for x in L):print(f'LK BOOK {tag} {c}: only {len(Q)}')
      continue
    C=[]
    for b in sorted(OURS|set(CAND)-{c}):
      z=[abs(x[1][c]-x[1][b]) for x in L if c in x[1] and b in x[1]]
      if len(z)>=100:C.append((sum(d<.002 for d in z)/len(z),b))
    C.sort(reverse=True);print(f"LK BOOK {tag} {c}: numbers {len(Q)}, copy check {', '.join(f'{b} {100*s:.0f}%' for s,b in C[:3])} | better with it in {gain({c},Q)}")
  for n,S in(('kalshi + polymarket_us',{'kalshi','polymarket_us'}),('bet99 + fliff + heritage',{'bet99','fliff','heritage'}),('those five',{'kalshi','polymarket_us','bet99','fliff','heritage'}),('fliff + heritage + kalshi + polymarket_us',{'kalshi','polymarket_us','fliff','heritage'}),('five + thrillzz + bet105',{'kalshi','polymarket_us','bet99','fliff','heritage','thrillzz','bet105'}),('all but copies',set(CAND)-{'elabet','sevenbet','sportzino','jazzsports','courtside','dst_propbuilder','betparx'})):
    Q=[x for x in A if S&set(x[1])]
    if len(Q)<150:continue
    k=lambda x,T:sum(b in T for b in x[1]);N=[x for x in L if k(x,OURS)<3 and k(x,OURS|S)>=3];print(f"LK SET {tag} {n}: {gain(S,Q)} on {len(Q)} | 3+ books {len(A)} becomes {len(A)+len(N)}, 5+ {sum(k(x,OURS)>=5 for x in L)} becomes {sum(k(x,OURS|S)>=5 for x in L)}"+(f" | the new ones said {100*st.mean(md(x[1],OURS|S) for x in N):.1f} hit {100*st.mean(x[2] for x in N):.1f}" if N else ''))
