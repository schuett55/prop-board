"""Do safer, lower paying picks do better, and 5-leg slips built from them? The owner's question, Dec 26, 2026. Underdog's own last number and price before each game, plus the sportsbooks' closing chance over the season. Slips are drawn at random from games on the same day, one pick per player and per game. Prints totals only."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'moves.py')).read().split("print('Games',len(U)")[0])
Z=[]
for x in X:
  for s in 'ou':
    r=fin(x,s)
    if not r:continue
    L=x['L'];r['s']=s;r['hh']=None if len(L)<5 else sum((z>r['l'])==(s=='o') for z in L)/len(L);b=[q for pt,q in x['bk'] if pt==r['l']];r['bf']=None if len(b)<2 else (lambda q:q if s=='o' else 1-q)(st.median(b));Z.append(r)
early=lambda r:'@' in r['mk'];TDS=lambda r:'td' in r['mk'] and 'pass' not in r['mk'];o=lambda r:r['s']=='o'
print('Games',len({r['g'] for r in Z}),'sides',len(Z),collections.Counter(r['mk'] for r in Z if TDS(r)))
BA=((1,1.35),(1.35,1.5),(1.5,1.65),(1.65,1.8),(1.8,1.95),(1.95,2.3),(2.3,3),(3,5),(5,99))
for n,c in(('EVERYTHING',lambda r:1),('OVERS',o),('UNDERS',lambda r:not o(r)),('FULL GAME OVERS',lambda r:o(r) and not early(r)),('EARLY OVERS',lambda r:o(r) and early(r)),('TOUCHDOWNS, yes',lambda r:TDS(r) and o(r))):
  print('\n'+n+' by what Underdog pays')
  for a,b in BA:sv(f'  pays {a} to {b}x',[r for r in Z if c(r) and a<=r['dec']<b],25)
print('\nSAFE (pays under 1.65x) by bet type')
for m in sorted({r['mk'] for r in Z}):
  for s in 'ou':sv(f"  {LB(m)} {'over' if s=='o' else 'under'}",[r for r in Z if r['mk']==m and r['s']==s and r['dec']<1.65],40)
print('\nSAFE and it makes sense')
S1=[r for r in Z if r['dec']<1.65]
for n,c in(('did it in 7+ of last 10',lambda r:r['hh'] is not None and r['hh']>=.7),('did it in 8+ of last 10',lambda r:r['hh'] is not None and r['hh']>=.8),('did it in 9+ of last 10',lambda r:r['hh'] is not None and r['hh']>=.9),('6 or fewer of last 10',lambda r:r['hh'] is not None and r['hh']<=.6),('books agree it is worth the price',lambda r:r['bf'] and r['bf']*r['dec']*BEV>=.97),('books agree and 7+ of last 10',lambda r:r['bf'] and r['bf']*r['dec']*BEV>=.97 and r['hh'] is not None and r['hh']>=.7)):
  sv('  '+n,[r for r in S1 if c(r)],25);sv('    overs',[r for r in S1 if c(r) and o(r)],25);sv('    unders',[r for r in S1 if c(r) and not o(r)],25)
print("\nSEASON, sportsbooks' closing chance against what happened")
SR=full if 'full' in globals() else R
for n,c in(('all but TDs and early',lambda r:'@' not in r['mk'] and 'td' not in r['mk']),('anytime TD',lambda r:'anytime' in r['mk']),('early',lambda r:'@' in r['mk'])):
  for a,b in((.2,.3),(.3,.4),(.4,.45),(.45,.55),(.55,.6),(.6,.7),(.7,.8),(.8,.95)):
    q=[r for r in SR if c(r) and a<=r['f']<b]
    if len(q)>=30:print(f"  {n:24} {a:.2f} to {b:.2f}  n {len(q):5} said {100*st.mean(r['f'] for r in q):4.1f} hit {100*st.mean(r['y'] for r in q):4.1f}")
print('\nFIVE LEG SLIPS, random draws, Standard 20x and Flex 10x or 2.5x times the picks')
BYD=collections.defaultdict(list);[BYD[r['d']].append(r) for r in Z]
def slips(n,c,k=5,N=30000):
  P={d:v for d,v in((d,[r for r in q if c(r)]) for d,q in BYD.items()) if len({r['g'] for r in v})>=k}
  if not P:print(f'  {n:44} not enough');return
  D=list(P);W=[len(P[d]) for d in D];sz={3:(6.5,3.25,1.09),4:(12,6,1.4),5:(20,10,2.5)}[k];h=m=bs=bf=win=pay=0;t=0
  for d in random.choices(D,W,k=N):
    q=[];g=set()
    for r in random.sample(P[d],len(P[d])) if len(P[d])<60 else random.choices(P[d],k=60):
      if r['g'] not in g:q.append(r);g.add(r['g'])
      if len(q)==k:break
    if len(q)<k:continue
    t+=1;w=sum(r['y'] for r in q);f=math.prod(r['dec']/1.87 for r in q);h+=w==k;m+=w==k-1;pay+=sz[0]*f;bs+=sz[0]*f*(w==k);v=sz[1]*f if w==k else sz[2]*math.prod(min(1,r['dec']/1.87) for r in q if r['y']) if w==k-1 else 0;bf+=v;win+=v>1
  print(f'  {n:44} {k} legs, days {len(D)}, all hit {100*h/t:4.1f}%, one miss {100*m/t:4.1f}%, pays about {pay/t:5.1f}x | back per $1: Standard {bs/t:.2f}, Flex {bf/t:.2f}, Flex profits {100*win/t:.0f}%')
import math
hot=lambda r:r['hh'] is not None and r['hh']>=.7
for k in(3,5):
  for n,c in(('any normal pick 1.8 to 1.95x',lambda r:1.8<=r['dec']<1.95),('safe, under 1.65x',lambda r:r['dec']<1.65),('very safe, under 1.5x',lambda r:r['dec']<1.5),('safe and 7+ of last 10',lambda r:r['dec']<1.65 and hot(r)),('safe overs, 7+ of last 10',lambda r:r['dec']<1.65 and hot(r) and o(r)),('safe unders, 7+ of last 10',lambda r:r['dec']<1.65 and hot(r) and not o(r)),('safe and books agree',lambda r:r['dec']<1.65 and r['bf'] and r['bf']*r['dec']*BEV>=.97),('long, 2.3x and up',lambda r:r['dec']>=2.3)):slips(n,c,k)
