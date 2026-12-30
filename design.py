"""Which entries tell the frozen formulas apart best. Made-up entries at the prices his pages showed (standard 1.74 to 1.80 for a 1x line). No real checkout used."""
import entry,random,itertools,collections
rnd=random.Random(3);F=entry.F
def make(n,al,std,alt):
  L=[]
  for j in range(n):
    sx=round(rnd.uniform(*std),2)
    if j<al:L.append(dict(kind='alternate',page_x=round(rnd.uniform(*alt),2),std_page_x=sx,std_mult=1,feed_mult=''))
    else:L.append(dict(kind='standard',page_x=sx,feed_mult=1,std_page_x='',std_mult=''))
  return L
def alone(n,al,std,alt,N=300):
  hit=collections.Counter();mis=collections.Counter()
  for _ in range(N):
    L=make(n,al,std,alt);S={h:entry.span(L,h) for h in F}
    for t in F:
      v,lo,hi=S[t];a=round(rnd.uniform(lo,hi),2);R=[h for h in F if S[h][1]*.997-.005<=a<=S[h][2]*1.003+.005];hit[t]+=R==[t]
      for h in R:
        if h!=t:mis[tuple(sorted((t,h)))]+=1
  return {t:100*hit[t]/N for t in F},mis
for nm,std in(('standard page 1.74',(1.735,1.745)),('standard page 1.80',(1.795,1.805)),('mixed 1.74 to 1.80',(1.74,1.80))):
  print('\n',nm);O=[]
  for n in(3,4,5):
    for al in range(1,n+1):
      h,m=alone(n,al,std,(1.2,1.6));O.append((min(h.values()),n,al,h,m))
  for w,n,al,h,m in sorted(O,key=lambda o:-o[0]):print(f'  {n} picks, {al} alternates: one shot settles it, worst case {w:.0f}% ',{k:round(v) for k,v in h.items()},'mixes up',[a for a,_ in m.most_common(2)])
print('\nharder numbers in place of easier ones, 5 picks, 3 alternates, 1.74:',alone(5,3,(1.735,1.745),(2.0,2.6))[0])
# fewest entries: every pair
print('\nTWO SHOTS');P=[(n,al) for n in(3,4,5) for al in range(1,n+1)];T=[]
for a,b in itertools.combinations_with_replacement(P,2):
  w=collections.Counter()
  for _ in range(150):
    E=[make(*x,(1.74,1.80),(1.2,1.6)) for x in(a,b)];S=[{h:entry.span(L,h) for h in F} for L in E]
    for t in F:
      k=set(F)
      for s in S:
        x=round(rnd.uniform(s[t][1],s[t][2]),2);k&={h for h in F if s[h][1]*.997-.005<=x<=s[h][2]*1.003+.005}
      w[t]+=k=={t}
  T.append((min(w[t] for t in F)/1.5,a,b))
for x in sorted(T,reverse=True)[:8]:print('  ',round(x[0]),'%',x[1:])
