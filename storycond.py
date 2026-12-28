import numpy as np,itertools
z=np.load('all2.npz');M=z['M'];ses=z['ses'];sp=z['sp'];J=z['J'];C=[tuple(c.split('|')) for c in z['cols']];ix={c:i for i,c in enumerate(C)};P=~np.isnan(M);H=M==1
I=[ix['A','RB','car'],ix['A','K','kp'],ix['Z','QB','thr']];I4=I+[ix['Z','RB','cat']];new=ses>=2022;a_=(ses>=2022)&(ses<=2024);b_=ses>=2025;old=ses<2022
def r(i,m):p=np.logical_and.reduce(P[i])&m;n=p.sum();return f"{100*(np.logical_and.reduce(H[i])&p).sum()/n:4.1f} ({n})" if n>=40 else 'few'
zz=lambda v:np.where(J>=0,v[np.where(J>=0,J,0)],np.nan)
tot=z['x_tot'];hm=z['x_home'];car=z['x_RBa_car'];thr=zz(z['x_QBa_thr']);own=z['x_QBa_thr'];rbc=zz(z['x_RBa_cat']);kp=z['x_Ka_kp']
print('STORY 3 legs (luck 12.5) and 4 legs (6.2): 2022-24 | 2025-26 | 2016-21');row=lambda n,m:print(f"  {n:38} 3: {r(I,m&a_)} | {r(I,m&b_)} | {r(I,m&old)}    4: {r(I4,m&a_)} | {r(I4,m&b_)} | {r(I4,m&old)}")
row('all',np.ones(len(ses),bool))
for a,b in((-20,-7.5),(-7.5,-3),(-2.9,-.1),(0,2.9),(3,3),(3.5,6.5),(3,7),(7,9.5),(10,25)):row(f'ahead team by {a} to {b}',(sp>=a)&(sp<=b))
F=(sp>=3)&(sp<=7);print('with a 3 to 7 point favorite')
for n,m in(('total under 42',tot<42),('total 42 to 47',(tot>=42)&(tot<=47)),('total over 47',tot>47),('favorite at home',hm==1),('favorite on the road',hm==0),('back 7 to 13 carries lately',car<13),('back 13 to 17',(car>=13)&(car<17)),('back 17+',car>=17),('other QB under 30 throws lately',thr<30),('other QB 30 to 34',(thr>=30)&(thr<34)),('other QB 34+',thr>=34),('own QB under 31 throws',own<31),('own QB 31+',own>=31),('other back 1.5+ catches',rbc>=1.5),('other back 3+ catches',rbc>=3)):row(n,F&m)
# overs and unders both, recent seasons
nc=len(C);O2=[(c,1) for c in range(nc)]+[(c,0) for c in range(nc)];HH=np.array([M[c]==s for c,s in O2]);PP=np.array([P[c] for c,_ in O2]);DE=lambda i:(C[O2[i][0]],O2[i][1]);G=(sp>=3)&(sp<=7)
nm=lambda s:' / '.join(f"{'fav' if C[O2[i][0]][0]=='A' else 'dog'} {C[O2[i][0]][1]} {C[O2[i][0]][2]} {'over' if O2[i][1] else 'UNDER'}" for i in s)
def cut(s):
  for i,j in itertools.combinations(s,2):
    a,b=C[O2[i][0]],C[O2[j][0]]
    if a[0]==b[0] and 'QB' in(a[1],b[1]):
      o=b if a[1]=='QB' else a
      if o[1] in('WR1','WR2','TE') or o[2] in('cat','cyd'):return True
  return False
for lab,base in(('ANY GAME, the first team is just one of the two',np.ones(len(ses),bool)),('FIRST TEAM FAVORED 3 TO 7',G),('FIRST TEAM FAVORED 3+',sp>=3)):
  e1=base&a_;e2=base&b_;eo=base&old;least=250 if base.all() else 90
  beam=[(i,) for i in range(len(O2))]
  for k in(2,3,4,5):
    o=[]
    for t in beam:
      h=np.logical_and.reduce(HH[list(t)])&e1;p=np.logical_and.reduce(PP[list(t)])&e1
      for j in range(t[-1]+1 if k<=3 else 0,len(O2)):
        if any(C[O2[i][0]][:2]==C[O2[j][0]][:2] for i in t):continue
        s=tuple(sorted(t+(j,)))
        n=(p&PP[j]).sum()
        if n<least:continue
        o.append(((h&HH[j]).sum()/n,s))
    o=sorted(set(o),key=lambda x:-x[0]);o=[x for x in o if not cut(x[1])]
    if k==2:beam=[s for _,s in o]
    elif k==3:beam=[s for _,s in o[:1500]]
    else:beam=[s for _,s in o[:1500]]
    if k<3:continue
    q=[x for x in o if len({C[O2[i][0]][0] for i in x[1]})==2]
    def rr(s,m):p=np.logical_and.reduce(PP[list(s)])&m;n=p.sum();return (np.logical_and.reduce(HH[list(s)])&p).sum()/n if n>=50 else np.nan,n
    print(f"\\n{lab}, {k} legs, luck {100*.5**k:.1f}: best 30 of 2022-24 {100*np.mean([v for v,_ in q[:30]]):.1f}, then 2025-26 {100*np.nanmean([rr(s,e2)[0] for _,s in q[:30]]):.1f}, and 2016-21 {100*np.nanmean([rr(s,eo)[0] for _,s in q[:30]]):.1f}")
    for v,s in q[:9]:x,n=rr(s,e2);print(f"   {100*v:.1f} -> {100*x:.1f} ({n}), 2016-21 {100*rr(s,eo)[0]:.1f} | {nm(s)}")
