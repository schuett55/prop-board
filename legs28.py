"""How many legs? Today's slip rules at 2 to 8 legs, Standard and Flex, with Underdog's payouts. The owner's question, Dec 27, 2026. season: sportsbooks as stand-ins. month: Underdog's own prices. Prints totals only."""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE+'/check.py').read();WHICH=sys.argv[1]
exec(SRC.split("if PART=='season':")[0])
STD={2:3.5,3:6.5,4:12,5:20,6:35,7:65,8:120};FLX={3:(3.25,1.09),4:(6,1.4),5:(10,2.5),6:(25,2.6,.25),7:(40,2.75,.5),8:(80,3,1)}
if WHICH=='month':
  import textwrap;PART='month';b=SRC.split("\nelse:\n")[1].split("  print('CHECK month")[0];exec(textwrap.dedent(b))
else:
  for r in Q:prep(r)
  dd=sorted({(r['d'],r['g']) for r in Q});MID=dd[len(dd)//2][0]
def one(L,z):
  m=[r['dec']/1.87 for r in L];w=sum(r['y'] for r in L);s=STD[z]*math.prod(m) if w==z else 0;fx=0
  if z in FLX:
    k=z-w
    if k<len(FLX[z]):fx=FLX[z][k]*(math.prod(m) if not k else math.prod(min(1,r['dec']/1.87) for r in L if r['y']))
  return w,s,fx
print(f'LEGS {WHICH}: same picks, every size. "even" pays each leg as a plain 1.87x pick, so only the hit rate and the size matter')
for z in range(2,9):
  R_=[]
  for (d,b),q in D.items():
    if len({r['g'] for r in q})<min(z,2):continue
    for L in shuffled([r for r in q if not r['ea']],z,5):
      w,s,fx=one(L,z);E_=[dict(r,dec=1.87) for r in L];_,s2,f2=one(E_,z);R_.append((d,w,s,fx,s2,f2))
  if len(R_)<20:print(f'  {z} legs too few ({len(R_)})');continue
  G=collections.defaultdict(list);[G[x[0]].append(x) for x in R_];ds=list(G)
  def bt(i):
    B=[]
    for _ in range(400):
      s=[x[i] for d in random.choices(ds,k=len(ds)) for x in G[d]];B.append(sum(s)/len(s))
    return two(B)
  a,c=[x for x in R_ if x[0]<MID],[x for x in R_ if x[0]>=MID];m=lambda q,i:st.mean(x[i] for x in q)
  print(f"  {z} legs slips {len(R_):4} legs hit {100*m(R_,1)/z:4.1f} all hit {100*st.mean(x[1]==z for x in R_):4.1f} | even Std {m(R_,4):.2f} [{bt(4)[0]:.2f} to {bt(4)[1]:.2f}] Flex {m(R_,5):.2f} [{bt(5)[0]:.2f} to {bt(5)[1]:.2f}] | real prices Std {m(R_,2):.2f} Flex {m(R_,3):.2f} | halves Std {m(a,4):.2f}/{m(c,4):.2f} Flex {m(a,5):.2f}/{m(c,5):.2f} | gets something back on Flex {100*st.mean(x[5]>=1 for x in R_):.0f}%")
