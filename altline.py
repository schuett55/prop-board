"""Easier numbers for less money, on all our slips: every leg, or just the shakiest, moved one down (or two). His idea, Dec 28, 2026. Real lines and results; the easier number's price is guessed from how often that bet type lands in the gap, at the same cut as the regular number, then at the cut seen on his phone. Prints totals only. python altline.py season|month"""
import os
S_=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'twoleg.py')).read()
a='''  VER=[('now',{})''';assert S_.count(a)==1
NEW='''  CNT={'player_rush_attempts','player_receptions','player_pass_attempts','player_pass_completions','player_kicking_points','player_field_goals_made'}
  def step(r):
    m=r['mk'].partition('@')[0]
    if m in CNT:return 1
    return 10 if 'pass' in m and 'yds' in m else 5 if 'yds' in m else 2
  real=lambda r:STAT.get(('nfl',r['mk'],r['p']),{}).get(r['d'],0)
  U={}
  for r in Q0:U[r['d'],r['g'],r['p'],r['mk'],r['l']]=(r['mk'],r['l'],real(r))
  BM=collections.defaultdict(list);[BM[m].append((l,v)) for m,l,v in U.values()];GAP={}
  def gap(r,n):  # chance his number lands between the line and n steps easier
    c=(r['mk'].partition('@')[0],round(r['l']),n,OV(r))
    if c not in GAP:
      B=BM.get(c[0],[]);d=step(r)*n;q=[x for x in B if .7*r['l']<=x[0]<=1.4*r['l']];q=q if len(q)>=80 else B
      GAP[c]=st.mean((l-d<v<=l) if OV(r) else (l<v<l+d) for l,v in q) if len(q)>=80 else None
    return GAP[c]
  HARD={'player_kicking_points','player_field_goals_made','player_pass_attempts','player_pass_completions'}  # real easier prices off his phone, Dec 28, 2026: about 6% worse on kicks and throws, fair on carries, catches and yards
  def ease_(r,n,c=0):
    if '@' in r['mk'] or not n:return r
    g=gap(r,n)
    if g is None:return r
    d=step(r)*n;v=real(r);f=min(.97,r['f']+g);return dict(r,f=f,dec=max(1.02,r['dec']*r['f']/f*(1-(c if c!='real' else .06 if r['mk'].partition('@')[0] in HARD else .005))),y=int(v>r['l']-d if OV(r) else v<r['l']+d),near=1)
  PART_='season' if tag.lower().startswith('season') else 'month'
  print('  ONE LESS by bet type, overs, each bet once')
  OB=collections.defaultdict(dict)
  for r in Q:
    if OV(r) and '@' not in r['mk']:OB[r['mk']].setdefault((r['d'],r['p'],r['l']),r)
  for m,q in sorted(OB.items(),key=lambda x:-len(x[1])):
    q=list(q.values())
    if len(q)<100:continue
    p0=st.mean(r['y'] for r in q);p1=st.mean(real(r)>r['l']-step(r) for r in q);p2=st.mean(real(r)>r['l']-2*step(r) for r in q);print(f"    {m:28} {len(q):5} step {step(q[0]):2} hit {100*p0:.1f} -> {100*p1:.1f} -> {100*p2:.1f} | fair payout for one step {100*p0/p1:.0f}% of the regular one, two steps {100*p0/p2:.0f}%")
  def pick(L,how):
    if how=='all':return set(range(len(L)))
    if how=='counts':return {i for i,r in enumerate(L) if r['mk'] in CNT}
    i=sorted(range(len(L)),key=lambda i:L[i]['f']);return set(i[:1]) if how=='low1' else set(i[:2])
  VA=[('regular',None,0),('shakiest leg 1 less','low1',1),('shakiest leg 2 less','low1',2),('two shakiest 1 less','low2',1),('carries, catches, throws 1 less','counts',1),('every leg 1 less','all',1),('every leg 2 less','all',2)]
  for oo in(0,1):
    for z in(2,3,4,5):
      base=[(k[0],k[1],L) for k,q in D.items() for L in build(q,z,oo,top=1)]
      if len(base)<12 or z==5 and PART_=='month':print('  too few',oo,z);continue
      off=st.mean(sum(r['y'] for r in L)==z-1 and any(not r['y'] and ease_(r,1)['y'] for r in L) for _,_,L in base);print(f"  {'overs' if oo else 'both '} {z} legs, {len(base)} slips, lost by one leg that was inside one step: {100*off:.1f}%")
      h0=None
      for n,how,k_ in VA:
        o=[]
        for c in(0,'real'):
          X=[]
          for d,b,L in base:
            w=pick(L,how) if how else set();M=[ease_(r,k_,c) if i in w else r for i,r in enumerate(L)];X.append((d,)+grade(M,z))
          o.append(X)
        X,Y=o;h=st.mean(x[1]==z for x in X);bk=st.mean(x[2] for x in X);h0=h0 or h
        ex=[]
        for V in(X,Y):
          by=collections.defaultdict(list);[by[x[0]].append(x[2]) for x in V];days=sorted(by);E_=[];C_=[]
          rnd=random.Random(5)
          for _ in range(1000):
            t=0;c_=m=0
            for d in days:
              r_=rnd.choice(by[d]);t+=5*(r_-1);c_=0 if r_>1 else c_+1;m=max(m,c_)
            E_.append(t);C_.append(m)
          E_.sort();C_.sort();ex.append((E_[500],E_[100],C_[500],100*st.mean(e>0 for e in E_)))
        hv=lambda V,t:st.mean(x[2] for x in V if (x[0]<MID)==t) if sum((x[0]<MID)==t for x in V)>5 else 0
        print(f"    {n:32} all hit {100*h:.1f}%, pays {st.mean(x[4] for x in X):.1f}x, back {bk:.2f} (real price {st.mean(x[2] for x in Y):.2f}), halves {hv(X,True):.2f} {hv(X,False):.2f} | ok if it still pays {100*h0/h if h else 0:.0f}% of the regular slip | $5 a day, {len(days)} days: {ex[0][0]:+.0f}, bad run {ex[0][1]:+.0f}, up in {ex[0][3]:.0f}%, cold spell {ex[0][2]}; real price {ex[1][0]:+.0f}, up in {ex[1][3]:.0f}%")
  sys.exit()
'''
exec(compile(S_.replace(a,NEW+a),'twoleg.py','exec'))
