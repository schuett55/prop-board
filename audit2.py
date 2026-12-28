"""Near misses, which leg breaks a slip, the same picks played other ways, and a floor on our own score. Dec 28, 2026. Prints totals only. python audit2.py season|month"""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE_+'/check.py').read();assert SRC.count('def everything(tag):')==1
NEW='''
Q0=list(Q)  # the full season at closing prices, whichever part runs
def uniq(q):  # one entry per bet, averaged over the books that took a turn
  G=collections.defaultdict(list)
  for r in q:G[r['d'],r['g'],r['p'],r['mk']].append(r)
  return [(k[0],k[3],st.mean(r['f'] for r in v),st.mean(r['y'] for r in v)) for k,v in G.items()]
OT_BET=uniq([r for r in Q0 if OV(r)]);OT_BY=collections.defaultdict(list)
for d,m,f,y in OT_BET:OT_BY[d].append((m,f,y))
OT_DAYS=sorted(OT_BY)
def bias(K=200,K0=300,flat=0):  # day -> {market: how far overs run from the books' chance, from earlier days only}
  o={};s=collections.defaultdict(float);n=collections.Counter();S_=N_=0
  for d in OT_DAYS:
    b0=S_/(N_+K0);o[d]=(b0,{} if flat else {m:(s[m]+K*b0)/(n[m]+K) for m in n},N_)
    for m,f,y in OT_BY[d]:s[m]+=y-f;n[m]+=1;S_+=y-f;N_+=1
  o['end']=(S_/(N_+K0),{} if flat else {m:(s[m]+K*S_/(N_+K0))/(n[m]+K) for m in n},N_);return o
def at(o,d,m):
  k=[x for x in OT_DAYS if x<=d];z=o[k[-1]] if k and k[-1]==d else o['end'] if d>OT_DAYS[-1] else o[next((x for x in OT_DAYS if x>=d),'end')];return z[1].get(m.partition('@')[0],z[0]),z[2]
def adj(q,o,c=1):
  R=[]
  for r in q:
    b,n=at(o,r['d'],r['mk']);f=min(.97,max(.03,r['f']+c*(b if OV(r) else -b)));R.append(dict(r,f0=r['f'],f=f,raw=f*r['dec']))
  return R
def usual(r):  # his last 10 before that day
  c=(r['p'],r['mk'],r['d'])
  if c not in OT_UC:
    pl=PLAY.get(('nfl',r['p']),{});V=STAT.get(('nfl',r['mk'],r['p']),{});DS=[z for z in sorted(pl) if z<r['d']][-10:]
    ca=STAT.get(('nfl','player_rush_attempts',r['p']),{});OT_UC[c]=None if len(DS)<4 else (st.mean(V.get(z,0) for z in DS),st.mean(ca.get(z,0) for z in DS[-4:]),st.median(V.get(z,0) for z in DS))
  return OT_UC[c]
OT_UC={}

def everything(tag):
  o=bias()
  few=lambda r:OV(r) and r['mk']=='player_rush_yds' and usual(r) is not None and usual(r)[1]<3
  sml=lambda r:OV(r) and 'yds' in r['mk'] and not r['ea'] and r['l']<20
  for q in D.values():
    for r in q:r['few']=few(r);r['sml']=sml(r);r['tax']=at(o,r['d'],r['mk'])[0]*r['dec'];r['rnd']=random.random()
  def pool_(q,oo,off=(),mode='now'):
    P=[]
    for r in q:
      s=1 if OV(r) else -1
      if mode in('price','random','chance') and (OV(r) or not oo or mode=='price2'):pass
      if mode=='anyprice':ok_=OV(r) or not oo
      elif OV(r):ok_=not('trap' not in off and r['tp']) and not('few' not in off and r['few']) and not(oo and ('run' not in off and r['ru'] or 'cold' not in off and r['cold']))
      else:ok_=not oo and ('run' not in off and r['ru'] or 'cold' not in off and r['cu'])
      if not ok_:continue
      v=r['raw']
      if mode!='anyprice':
        if 'tough' not in off:v+=s*.037*min(0,ez(r))
        v-=.07*s if 'run' not in off and r['ru'] else .07*s if 'cold' not in off and (r['cu'] or r['cold'] and OV(r)) else 0
        if oo and 'tax' not in off:v+=r['tax']
      if mode=='random':v=1+r['rnd']
      if mode=='chance':v=1+r['f']
      if mode=='flip':v=2-v
      P.append(dict(r,v=v))
    P.sort(key=lambda r:-r['v']);A=P
    if mode!='anyprice':
      A=[r for r in P if 'hi' in off or not r['hi']]
    B=[r for r in A if 'sml' in off or mode=='anyprice' or not r['sml']]
    return B,A,P
  def make(q,z,oo,**a):
    B,A,P=pool_(q,oo,**a)
    if oo and z==5:B=A
    for X in(B,A,P):
      L=shuf(X,z)
      if L:return L
    return []
  import itertools
  X_=lambda r:r['dec']/1.87
  def fee(L):z=len(L);return PAY[z][0]*math.prod(X_(r) for r in L)*all(r['y'] for r in L)
  def flex(L):return grade(L,len(L))[3]
  def rr(L,k):return st.mean(fee(list(c)) for c in itertools.combinations(L,k) if len({r['t'] for r in c})>1) if any(len({r['t'] for r in c})>1 for c in itertools.combinations(L,k)) else 0
  def boot(rows):  # rows (day, back) -> range over whole days
    G=collections.defaultdict(lambda:[0,0]);[(G[d].__setitem__(0,G[d][0]+v),G[d].__setitem__(1,G[d][1]+1)) for d,v in rows];v=list(G.values());return two([(lambda s:sum(a for a,_ in s)/sum(b for _,b in s))(random.choices(v,k=len(v))) for _ in range(300)])
  SL_={(oo,z):{k:make(q,z,oo) for k,q in D.items()} for oo in(0,1) for z in(3,4,5)}
  for oo in(0,1):
    box='overs only' if oo else 'both'
    for z in(3,4,5):
      A=[(k,i,L) for k,Ls in SL_[oo,z].items() for i,L in enumerate(Ls)];p=sum(r['y'] for *_,L in A for r in L)/z/len(A);h=collections.Counter(z-sum(r['y'] for r in L) for *_,L in A);n=len(A)
      print(f"  NEAR {box:10} {z}: legs {100*p:.1f}; all hit {100*h[0]/n:.1f} (luck {100*p**z:.1f}), missed by one {100*h[1]/n:.1f} (luck {100*z*p**(z-1)*(1-p):.1f}), by two {100*h[2]/n:.1f} (luck {100*z*(z-1)/2*p**(z-2)*(1-p)**2:.1f})")
      # which leg breaks it
      M1=[L for *_,L in A if z-sum(r['y'] for r in L)==1]
      if len(M1)>=30:
        lo=st.mean(min(L,key=lambda r:r['v'])['y']==0 for L in M1);lf=st.mean(min(L,key=lambda r:r['f'])['y']==0 for L in M1);hd=st.mean(max(L,key=lambda r:r['dec'])['y']==0 for L in M1)
        print(f"  BREAKS {box:10} {z}: {len(M1)} missed by one; the broken leg was our lowest score {100*lo:.0f}%, lowest chance {100*lf:.0f}%, highest payout {100*hd:.0f}% (luck {100/z:.0f}%)")
        c=collections.Counter(r['mk']+' '+r['s'] for L in M1 for r in L if not r['y']);t=collections.Counter(r['mk']+' '+r['s'] for *_,L in A for r in L)
        if z==5 and not oo:print('   types',[(m[7:],t[m],f"{100*st.mean(r['y'] for *_,L in A for r in L if r['mk']+' '+r['s']==m):.0f}%") for m,_ in t.most_common(14)])
        mar=lambda r:abs(STAT.get(('nfl',r['mk'],r['p']),{}).get(r['d'],0)-r['l'])/max(r['l'],1)
        a=[mar(r) for L in M1 for r in L if not r['y']];b=[mar(r) for *_,L in A for r in L if not r['y']];w=[mar(r) for *_,L in A for r in L if r['y']]
        print(f"   how close: breaking leg missed by 10% or less {100*st.mean(x<=.1 for x in a):.0f}%, all losing legs {100*st.mean(x<=.1 for x in b):.0f}%, WINNING legs that won by 10% or less {100*st.mean(x<=.1 for x in w):.0f}%")
  # same picks, played other ways
  for oo in(0,1):
    box='overs only' if oo else 'both'
    for z in(4,5):
      for nm,top in(('best slip',1),('best and 2nd',2),('all 7',7)):
        A=[(k[0],L) for k,Ls in SL_[oo,z].items() for L in Ls[:top]]
        if len(A)<15:continue
        W=[('one slip, Standard',fee),('one slip, Flex',flex)]+([('four 3 leg slips',lambda L:rr(L,3))] if z==4 else [('five 4 leg slips',lambda L:rr(L,4)),('ten 3 leg slips',lambda L:rr(L,3))])
        for wn,fn in W:
          v=[(d,fn(L)) for d,L in A];lo,hi=boot(v);mi=[x for d,x in v if d<MID];mj=[x for d,x in v if d>=MID]
          print(f"  PLAY {box:10} {z} players, {nm:12} {wn:20} times {len(v):4} back {st.mean(x for _,x in v):.2f} [{lo:.2f} to {hi:.2f}], made money {100*st.mean(x>1 for _,x in v):.1f}%, got something {100*st.mean(x>0 for _,x in v):.1f}% | halves {st.mean(mi):.2f} / {st.mean(mj):.2f}")
  # a floor on our own score: every leg has to clear it, or there is no slip
  for oo in(0,1):
    box='overs only' if oo else 'both'
    for z in(3,4,5):
      for fl in(0,.91,.93,.95,.97,1):
        for cap in(1,2,7):
          A=[]
          for k,q in D.items():
            B,A_,P=pool_(q,oo);B=A_ if oo and z==5 else B;B=[r for r in B if r['v']>=fl]
            A+=[(k[0],L) for L in(shuf(B,z) or [])[:cap]]
          if len(A)<20 or len({d for d,_ in A})<5:
            print(f"  FLOOR {box:10} {z} score {fl}+, first {cap}: too few ({len(A)})");continue
          g=[(d,)+grade(L,z) for d,L in A];lo,hi=boot([(a[0],a[2]) for a in g]);H=lambda q:f"{100*st.mean(a[1]==z for a in q):.1f}% {st.mean(a[2] for a in q):.2f} ({len(q)})" if len(q)>9 else 'few'
          print(f"  FLOOR {box:10} {z} score {fl}+, first {cap}: slips {len(g):4} on {len({a[0] for a in g})} days, legs {100*sum(a[1] for a in g)/z/len(g):.1f} all hit {100*st.mean(a[1]==z for a in g):.1f} back {st.mean(a[2] for a in g):.2f} [{lo:.2f} to {hi:.2f}] | {H([a for a in g if a[0]<MID])} | {H([a for a in g if a[0]>=MID])}")
  sys.exit()
def everything_old(tag):'''
exec(compile(SRC.replace('def everything(tag):',NEW),'check.py','exec'))
