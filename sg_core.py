"""Same-game chances against what happened, on real closing lines (his ask, Dec 29, 2026). Named before looking: 1 the pairs the app already adjusts, 2 the same-game pairs it only multiplies, 3 one-game slips shaped like the app's, multiplied against adjusted against real, next to slips from different games. Totals only, saved games only, changes nothing.
link = how much two picks move together, the same number engine.py uses (0 = unrelated). U = one row per player and bet: d g t p mk pos l f y (f and y for the OVER)."""
import collections,random,math,statistics as st,itertools
RN=random.Random(29)
def cig(v,fn,n=600):  # by game
  K=list(v);b=sorted(fn([v[k] for k in RN.choices(K,k=len(K))]) for _ in range(n));return b[int(.025*n)],b[int(.975*n)-1]
def lk(G):
  a=sum(x[0] for g in G for x in g);b=sum(x[1] for g in G for x in g);return a/b if b else 0
def pairline(n,Q,k0=None,least=60):  # Q: (first, second, 1 if same way or -1)
  if len(Q)<least:return print('SG',n,'| pairs',len(Q),'too few')
  G=collections.defaultdict(list);oo=[0]*4;uu=[0]*4;S=collections.defaultdict(lambda:collections.defaultdict(list))
  for x,y in Q:
    q=(x['f']*(1-x['f'])*y['f']*(1-y['f']))**.5;v=((x['y']-x['f']-x['m'])*(y['y']-y['f']-y['m']),q);G[x['g']].append(v);S[x['yr']][x['g']].append(v)
    p=x['f']*y['f'];oo[0]+=p;oo[1]+=x['y'] and y['y'];oo[2]+=p+(k0 or 0)*q;p=(1-x['f'])*(1-y['f']);uu[0]+=p;uu[1]+=(not x['y']) and (not y['y']);uu[2]+=p+(k0 or 0)*q
  N=len(Q);l,h=cig(G,lk);A=f', adjusted {100*oo[2]/N:.1f}' if k0 else '';B=f', adjusted {100*uu[2]/N:.1f}' if k0 else ''
  print(f"SG {n} | pairs {N} games {len(G)} | link {lk(G.values()):+.3f} [{l:+.3f} {h:+.3f}]{f' app uses {k0:+.3f}' if k0 else ''} | both over: multiplied {100*oo[0]/N:.1f}{A}, hit {100*oo[1]/N:.1f} | both under: multiplied {100*uu[0]/N:.1f}{B}, hit {100*uu[1]/N:.1f} | by season {' '.join(f'{k} {lk(v.values()):+.3f}' for k,v in sorted(S.items()))}")
def center(U):  # each bet's usual lean is taken out of the link, so overs running under the books do not look like a link
  M=collections.defaultdict(list);[M[r['yr'],r['mk']].append(r['y']-r['f']) for r in U]
  for r in U:r['m']=st.mean(M[r['yr'],r['mk']])
def fam(U,FAM,tag):
  G=collections.defaultdict(list);[G[r['g']].append(r) for r in U];C=collections.defaultdict(list)
  for q in G.values():
    for a,b in itertools.combinations(q,2):
      if a['p']==b['p'] or not FAM.get(a['mk']) or not FAM.get(b['mk']):continue
      k=tuple(sorted((FAM[a['mk']],FAM[b['mk']])));C['same team' if a['t']==b['t'] else 'other team',k].append((a,b));C['same team' if a['t']==b['t'] else 'other team',('all','')].append((a,b))
  for (w,k),v in sorted(C.items(),key=lambda z:(z[0][0],-len(z[1]))):pairline(f"2 {tag} {w}: {' + '.join(x for x in k if x)}",v,least=150)
def slips(U,tag,tied,adj,overs):
  """one game slips by the app's shape: one a player, two teams, no tied pair, two of a bet type at most, best price first is not known here so the legs are drawn at random; 60 a game and size"""
  G=collections.defaultdict(list);[G[r['g']].append(r) for r in U if .35<=r['f']<=.7]
  def draw(pool,z,cross):
    for _ in range(40):
      L=[];q=pool[:] if len(pool)<400 else RN.sample(pool,400);RN.shuffle(q)
      for r in q:
        s='o' if overs else RN.choice('ou')
        if any(x['p']==r['p'] or (cross and x['g']==r['g']) or tied(x,r) for x,_ in L) or sum(x['mk']==r['mk'] for x,_ in L)>1:continue
        L.append((r,s))
        if len(L)==z:break
      if len(L)==z and len({x['t'] for x,_ in L})>1:return L
  D=collections.defaultdict(list);[D[r['yr']].append(r) for r in U if .35<=r['f']<=.7]
  F=lambda x,s:x['f'] if s=='o' else 1-x['f'];Y=lambda x,s:x['y'] if s=='o' else 1-x['y'];Fm=lambda x,s:min(.99,max(.01,F(x,s)+(x['m'] if s=='o' else -x['m'])))
  for z in(2,3,4,5):
    for cross in(0,1):
      V=collections.defaultdict(list)
      for g,q in G.items():
        for _ in range(60):
          L=draw(D[q[0]['yr']] if cross else q,z,cross)
          if not L:continue
          p=math.prod(F(x,s) for x,s in L);u=set();a=p
          for (i,(x,s)),(j,(y,t)) in itertools.combinations(enumerate(L),2):
            k=adj(x,y)
            if k and s==t and i not in u and j not in u:e,f=F(x,s),F(y,t);a*=(e*f+k*(e*(1-e)*f*(1-f))**.5)/(e*f);u|={i,j}
          V[g].append((p,a,all(Y(x,s) for x,s in L),math.prod(Fm(x,s) for x,s in L)))
      n=sum(map(len,V.values()))
      if n<500:continue
      T=lambda i:sum(v[i] for q in V.values() for v in q)/n;R=lambda S:(lambda w,e:w/e if e else 0)(sum(v[2] for q in S for v in q),sum(v[3] for q in S for v in q));l,h=cig(V,R)
      print(f"SG 3 {tag}, {'overs only' if overs else 'overs and unders'}, {z} legs, {'DIFFERENT games' if cross else 'ONE game'}: {n} drawn, {len(V)} games | multiplied {100*T(0):.2f} app {100*T(1):.2f} hit {100*T(2):.2f} | hit against multiplying honest leg chances {R(V.values()):.2f} [{l:.2f} {h:.2f}]")
