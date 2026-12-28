import numpy as np
z=np.load('all2.npz',allow_pickle=True);M=z['M'];ses=z['ses'];sp=z['sp'];gid=z['gid'];C=[tuple(c.split('|')) for c in z['cols']];ix={c:i for i,c in enumerate(C)}
c=(('A','RB','car'),1);k=(('A','K','kp'),1);t=(('Z','QB','thr'),1);u=(('Z','RB','car'),0);r=(('Z','RB','cat'),1);y=(('A','RB','ryd'),1)
def vec(s):
  a=np.array([M[ix[c_]] if o else 1-M[ix[c_]] for c_,o in s]);return np.where(np.isnan(a.sum(0)),np.nan,(a.sum(0)==len(s))*1.)
wk=np.array(['_'.join(g.split('_')[:2]) for g in gid])
P={'back+kicker+other QB':vec([c,k,t]),'back+other QB':vec([c,t]),'back+kicker':vec([c,k]),'4 with other back UNDER':vec([c,k,t,u]),'4 with his back catches':vec([c,k,t,r]),'kicker+other QB':vec([k,t])}
FULL=[('4 legs: back+other QB, two games',['back+other QB']*2,12),('4 legs: back+kicker, two games',['back+kicker']*2,12),('5 legs: 3 leg story + back+other QB',['back+kicker+other QB','back+other QB'],20),('5 legs: 3 leg story + back+kicker',['back+kicker+other QB','back+kicker'],20),('6 legs: two 3 leg stories',['back+kicker+other QB']*2,35),('6 legs: back+other QB, three games',['back+other QB']*3,35),('7 legs: 4 leg (other back UNDER) + 3 leg story',['4 with other back UNDER','back+kicker+other QB'],65)]
import itertools
for lab,b in (('favored 3 to 7',(sp>=3)&(sp<=7)),('favored 3+',sp>=3),('any favorite',sp>0)):
  print(lab)
  for n,ps,pay in FULL:
    o=[]
    for a,e in((2022,2024),(2025,2026),(2022,2026),(2016,2021)):
      # real weeks: every pair of different games in the same week, each week counts once per game available
      hit=[];w=[]
      for x in np.unique(wk[(ses>=a)&(ses<=e)]):
        i=np.where((wk==x)&b)[0];v=[P[q][i] for q in ps]
        L=[j for j in range(len(i)) if not any(np.isnan(q[j]) for q in v)]
        if len(L)<len(ps):continue
        cb=list(itertools.permutations(L,len(ps)))[:600];h=np.mean([np.prod([v[d][j] for d,j in enumerate(q)]) for q in cb]);hit.append(h);w.append(len(L))
      o.append((np.average(hit,weights=w),len(hit)))
    print(f"  {n:46} luck {100*.5**{12:4,20:5,35:6,65:7}[pay]:.1f} | 22-24 {100*o[0][0]:.1f} | 25-26 {100*o[1][0]:.1f} | 22-26 {100*o[2][0]:.1f} ({o[2][1]} weeks) | 16-21 {100*o[3][0]:.1f} | x{pay} back {o[2][0]*pay:.2f}, 2016-26 {np.mean([o[2][0],o[3][0]])*pay:.2f}")
