"""Easier football numbers in 3, 4 and 5 leg slips (his ask, Dec 29, 2026, 8:26 PM). Saved games, no requests, totals only.
WRITTEN BEFORE LOOKING. Legs: easier numbers sportsbooks really posted, chance = middle of 3+ books on that exact number, Underdog's price GUESSED at .93 / chance (.90 as the careful one). One pick a game. No cherry picking: 300 random slips a day from every leg in the band, each day counts once, so this says what the KIND of leg is worth, not what a clever pick could do.
Question 1: do 3 to 5 easy legs hit as often as said? Question 2: do they give back more than the same players' regular numbers? A kind is worth building only if it gives back more than regular in 2025 AND 2026 with the 2026 range of the difference above 0. Oct 4, 2026 is left out, prices saved after kickoff."""
s=open('locksalt.py').read();exec(s[:s.index("print('LA 1 EASIER")])
import numpy as np
RN=np.random.default_rng(4);BASE={3:6.5,4:12,5:20}
def legs(R,side,lo,hi,reg=False):
  z={}
  for r in R:
    if r['s'] not in side or r['d']=='2026-10-04':continue
    if reg:
      if .45<=r['f']<=.55:z.setdefault((r['d'],r['g'],r['p'],r['mk'],r['s']),[]).append((r['f'],r['y'],1.87))
    else:
      for m,f,y in r['A']:
        if lo<=f<hi:z.setdefault((r['d'],r['g'],r['p'],r['mk'],r['s'],m),[]).append((f,y,None))
  D=collections.defaultdict(lambda:collections.defaultdict(list))
  for k,v in z.items():f=st.mean(a for a,_,_ in v);D[k[0]][k[1]].append((f,v[0][1],1.87 if reg else .93/f,k[2]))
  return D
def slips(D,z,cut=1.):
  o={}
  for d,G in D.items():
    K=[g for g in G if G[g]]
    if len(K)<z:continue
    A=[]
    for _ in range(300):
      L=[G[K[i]][RN.integers(len(G[K[i]]))] for i in RN.choice(len(K),z,replace=False)];p=math.prod(l[0] for l in L);y=int(all(l[1] for l in L));x=BASE[z]*math.prod(l[2]*cut/1.87 for l in L);A.append((p,y,x,x*y))
    o[d]=np.mean(A,0)
  return o
def rng(v):
  v=np.array(v);b=v[RN.integers(0,len(v),(3000,len(v)))].mean(1);return np.percentile(b,[2.5,97.5])
for te in(2024,2025,2026,'UD'):
  R=S.get(te) or [];print('ES',te,'rows',len(R),'days',len({r['d'] for r in R}))
  for side,n in(('o','overs'),('u','unders'),('ou','both')):
    G=legs(R,side,0,1,True);RG={z:slips(G,z) for z in(3,4,5)}
    for lo,hi in((.65,.72),(.72,.8),(.8,.9),(.65,.9)):
      D=legs(R,side,lo,hi);q=[l for g in D.values() for v in g.values() for l in v]
      if len(q)<60:print(f'ES {te} {n} {lo}-{hi} few legs ({len(q)})');continue
      print(f'ES {te} {n} {lo}-{hi} LEGS {len(q)} said {100*np.mean([l[0] for l in q]):.1f} hit {100*np.mean([l[1] for l in q]):.1f}')
      for z in(3,4,5):
        a=slips(D,z);k=[d for d in a if d in RG[z]]
        if len(k)<5:print(f'ES   {z} legs: {len(k)} days, too few');continue
        A=np.array([a[d] for d in k]);B=np.array([RG[z][d] for d in k]);l,h=rng(A[:,3]);dl,dh=rng(A[:,3]-B[:,3]);hl,hh=rng(A[:,1])
        print(f'ES   {z} legs: {len(k)} days, said {100*A[:,0].mean():.1f} hit {100*A[:,1].mean():.1f} [{100*hl:.1f} {100*hh:.1f}], pays {A[:,2].mean():.2f}x, back {A[:,3].mean():.2f} [{l:.2f} {h:.2f}], at .90 {A[:,3].mean()*(.9/.93)**z:.2f} | regular hit {100*B[:,1].mean():.1f} back {B[:,3].mean():.2f}, easier minus regular {(A[:,3]-B[:,3]).mean():+.2f} [{dl:+.2f} {dh:+.2f}]')
