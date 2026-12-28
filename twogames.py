import numpy as np,itertools
z=np.load('all.npz');M=z['M'];ses=z['ses'];sp=z['sp'];C=[c.split('|') for c in z['cols']];ix={tuple(c):i for i,c in enumerate(C)};P=~np.isnan(M);H=M==1
def r(s,m):
  i=[ix[x] for x in s];p=np.logical_and.reduce(P[i])&m;return (np.logical_and.reduce(H[i])&p).sum()/p.sum(),p.sum()
A=lambda a,b:('A',a,b);Z=lambda a,b:('Z',a,b);e1=ses<=2020;e2=(ses>2020)&(ses<2026);old=ses<2026;fav=sp>=3
o=[]
for i,j in itertools.combinations(range(len(C)),2):
  if C[i][0]!='A' or C[i][:2]==C[j][:2]:continue
  s=[tuple(C[i]),tuple(C[j])];qb=C[i][0]==C[j][0] and 'QB' in(C[i][1],C[j][1]) and (C[i][1] in('WR1','WR2','TE') or C[j][1] in('WR1','WR2','TE') or C[i][2] in('cat','cyd') or C[j][2] in('cat','cyd'))
  o.append((r(s,e1)[0],r(s,e2)[0],r(s,old)[0],r(s,old&fav)[0],qb,s))
o.sort(key=lambda x:-x[0]);print('two legs, picked on 2016-20')
for x in [x for x in o if not x[4]][:10]:print([round(100*v,1) for v in x[:4]],x[5])
S3=[A('RB','car'),A('K','kp'),Z('QB','thr')];S2=[A('RB','car'),A('K','kp')];S2b=[A('RB','car'),Z('QB','thr')];S2c=[A('RB','ryd'),A('K','kp')]
for n,m in(('all',old),('first team favored 3+',old&fav),('2016-20',e1),('2021-25',e2)):
  a,b,c,d=[r(s,m)[0] for s in(S3,S2,S2b,S2c)]
  print(f"{n}: story {100*a:.1f} back+kicker {100*b:.1f} | 4 legs, back+kicker in two games {100*b*b:.1f}% x12 {b*b*12:.2f} | 5 legs, story + back+kicker {100*a*b:.1f}% x20 {a*b*20:.2f} | 6 legs, two stories {100*a*a:.1f}% x35 {a*a*35:.2f} | 4 legs, story + one good leg at 54% {100*a*.54:.1f}% {a*.54*12:.2f} | 5, story + two at 54 {a*.54**2*20:.2f}")
rng=np.random.default_rng(1)
for n,p,w in(('3 story',.17,19.2),('4 two games',.093,35.4),('5 two games',.052,59),('5 regular',.03125*1.1,60)):
  s=rng.binomial(100,p,200000)*w;print(n,'100 slips $3: average back',round(s.mean()),'ahead',round(100*(s>300).mean()),'% of the time; no hit in 20 slips',round(100*(1-p)**20),'%')
