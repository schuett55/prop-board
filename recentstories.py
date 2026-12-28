import numpy as np,itertools
z=np.load('all.npz');M=z['M'];ses=z['ses'];sp=z['sp'];C=[tuple(c.split('|')) for c in z['cols']];ix={c:i for i,c in enumerate(C)};P=~np.isnan(M);H=M==1;nc=len(C)
def r(i,m):p=np.logical_and.reduce(P[list(i)])&m;n=p.sum();return ((np.logical_and.reduce(H[list(i)])&p).sum()/n if n>=60 else np.nan),n
A=lambda a,b:ix['A',a,b];Z=lambda a,b:ix['Z',a,b]
K={'story: carries + kicker // other QB attempts':[A('RB','car'),A('K','kp'),Z('QB','thr')],'back + his kicker':[A('RB','car'),A('K','kp')],'carries // other QB attempts':[A('RB','car'),Z('QB','thr')],'story + his back catches':[A('RB','car'),A('K','kp'),Z('QB','thr'),Z('RB','cat')],'both QBs pass yards':[A('QB','pyd'),Z('QB','pyd')],'QB pass yards + top WR yards':[A('QB','pyd'),A('WR1','cyd')],'QB yards + WR yards // QB yards':[A('QB','pyd'),A('WR1','cyd'),Z('QB','pyd')],'QB+WR both sides':[A('QB','pyd'),A('WR1','cyd'),Z('QB','pyd'),Z('WR2','cyd')]}
fav=sp>=3
for n,i in K.items():
  y=[r(i,ses==s)[0] for s in range(2016,2027)];w=lambda m:f"{100*r(i,m)[0]:.1f} ({r(i,m)[1]})"
  print(f"{n:46} luck {100*.5**len(i):.1f} | by year 2016..26 "+' '.join(f'{100*v:.0f}' for v in y)+f" | 2016-21 {w(ses<=2021)} 2022-26 {w(ses>=2022)} 2024-26 {w(ses>=2024)} | 2022-26 favored 3+ {w((ses>=2022)&fav)}, 3 to 7 {w((ses>=2022)&(sp>=3)&(sp<=7))}")
cut=lambda s:any(('QB' in [C[i][1] for i in s if C[i][0]==t]) and any(C[i][1] in('WR1','WR2','TE') or C[i][1]=='RB' and C[i][2] in('cat','cyd') for i in s if C[i][0]==t) for t in 'AZ')
e1=(ses>=2022)&(ses<=2024);e2=ses>=2025;NM=lambda s:' + '.join(' '.join(C[i][1:]) for i in s if C[i][0]=='A')+' // '+' + '.join(' '.join(C[i][1:]) for i in s if C[i][0]=='Z')
for k in(2,3,4,5):
  o=[];c0={}
  for s in itertools.combinations(range(nc),k):
    if C[s[0]][0]!='A' or len({C[i][:2] for i in s})<k or k>2 and len({C[i][0] for i in s})<2 or cut(s):continue
    # keep one of each mirror pair
    t=s[:-1]
    if t not in c0:
      if len(c0)>3000:c0.clear()
      c0[t]=(np.logical_and.reduce(H[list(t)])&e1,np.logical_and.reduce(P[list(t)])&e1)
    n=(c0[t][1]&P[s[-1]]).sum()
    if n>=150:o.append(((c0[t][0]&H[s[-1]]).sum()/n,s))
  o.sort(key=lambda x:-x[0]);seen=set();out=[]
  for v,s in o:
    m=frozenset((('Z' if C[i][0]=='A' else 'A'),)+C[i][1:] for i in s)
    if m in seen:continue
    seen.add(frozenset(C[i] for i in s));out.append((v,s))
  a=[r(s,e2)[0] for _,s in out[:25]];print(f"\n{k} legs, {len(out)} tried, luck {100*.5**k:.1f}: best 25 of 2022-24 average {100*np.mean([v for v,_ in out[:25]]):.1f}, same ones 2025-26 {100*np.nanmean(a):.1f}")
  for v,s in out[:8]:print(f"   {100*v:.1f} -> {100*r(s,e2)[0]:.1f} ({r(s,e2)[1]}) | 2022-26 {100*r(s,ses>=2022)[0]:.1f} | {NM(s)}")
  st=[A('RB','car'),A('K','kp'),Z('QB','thr')]
  if k==3:
    q=[frozenset(C[i] for i in s) for _,s in out];me=frozenset(C[i] for i in st);mm=frozenset((('Z' if c[0]=='A' else 'A'),)+c[1:] for c in me);print('   our story ranks',next((i+1 for i,x in enumerate(q) if x in(me,mm)),None),'of',len(q))
for nm,m in(('2022-26',ses>=2022),('2022-26 favored 3+',(ses>=2022)&fav),('2024-26',ses>=2024)):
  a,b=r(K['story: carries + kicker // other QB attempts'],m)[0],r(K['back + his kicker'],m)[0];print(f"{nm}: story {100*a:.1f}% x6.41 {a*6.41:.2f} | two games back+kicker 4 legs {100*b*b:.1f}% x12 {b*b*12:.2f} | 5 legs {100*a*b:.1f}% x20 {a*b*20:.2f} | 6 legs {100*a*a:.1f}% x35 {a*a*35:.2f}")
