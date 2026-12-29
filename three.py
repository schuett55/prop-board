"""Three questions from the outside review (Dec 29, 2026, 12:09 PM), measures named before looking: 1 what a limit on slips per player costs and saves, 2 are the picks we choose as likely as we say, 3 how fast a pick loses its price. NBA. Saved games, totals only, changes nothing."""
import io,contextlib,collections,random,math,statistics as st
src=open('nbastudy.py').read();src=src[:src.index("UQ=lambda s,c=lambda r:1:")]
def R_(a,b):
  global src
  assert src.count(a)==1,a;src=src.replace(a,b)
R_("  return (st.median(o),len(o)) if o else (None,0)","  globals()['XO']=list(o)\n  return (st.median(o),len(o)) if o else (None,0)")
R_("E.append(dict(F,","E.append(dict(F,ol=XO,");R_("f,n=chance(P.get((k,mk),{}),l,mk)\n","f,n=chance(P.get((k,mk),{}),l,mk);xo=list(XO) if P.get((k,mk)) else []\n");R_("X.append(dict(feats(k,d,mk,l,fv,tot),","X.append(dict(feats(k,d,mk,l,fv,tot),ol=xo,")
with contextlib.redirect_stdout(io.StringIO()):exec(compile(src,'nbastudy','exec'))
rnd=random.Random(11);SMB={'bet99','tonybet','betonlineag','onexbet','stoiximan','superbet_ro'};BP={3:6.5/1.87**3,4:12/1.87**4,5:20/1.87**5};BV=1/.5373/1.87
v9=lambda r,s:(r['f'] if s=='o' else 1-r['f'])*r[s];ch=lambda s,r:r['f'] if s=='o' else 1-r['f'];Y=lambda s,r:r['y'] if s=='o' else 1-r['y']
def sc(s,r):k=1 if s=='o' else -1;return v9(r,s)+.037*k*(0 if not r['rk'] else (31-2*r['rk'])/29)+.04*k*((r['h'] if r['h'] is not None else .5)-.5)
okk=lambda L,r:all(x['p']!=r['p'] and x['g']!=r['g'] for _,x in L) and sum(x['mk']==r['mk'] for _,x in L)<2
def ci(G):
  z=[(sum(v),len(v)) for v in G.values() if v]
  b=sorted((lambda k:sum(a for a,_ in k)/sum(n for _,n in k))(rnd.choices(z,k=len(z))) for _ in range(500));return b[12],b[-13]
ORD=[(z,t) for t in range(3) for z in(3,4,5)]  # the 3, 4 and 5 leg main slips, then two shuffles of each: nine slips a night
def night(q,cap):
  tot=collections.Counter();us=collections.defaultdict(collections.Counter);O=[]
  for z,t in ORD:
    L=[]
    for s,r in sorted(q[:200],key=lambda a:-(sc(*a)-.03*us[z][a[1]['p']])):
      if tot[r['p']]<cap and okk(L,r):L.append((s,r))
      if len(L)==z:break
    if len(L)<z:continue
    for _,x in L:us[z][x['p']]+=1;tot[x['p']]+=1
    O.append((z,t,L))
  return O,tot
for src_,Q,k in(('SEASON',[r for r in E if r['b'] in SMB and r['n']>=3],1),("UNDERDOG'S MONTH",[r for r in X if r['f'] and r['n']>=3],1/BV)):
  D=collections.defaultdict(list);[D[r['d'],r.get('b','UD')].append(r) for r in Q]
  for kind,sd in(('Overs only','o'),('Overs + unders','ou')):
    BD={c:sorted([(s,r) for r in v for s in sd if r[s]],key=lambda a:-sc(*a)) for c,v in D.items()};BD={c:q for c,q in BD.items() if len({r['g'] for _,r in q})>=5};pay=lambda L,z:math.prod(x[s] for s,x in L)*BP[z]*k**z
    for cap in(99,4,3,2,1):
      N=[];W=[];LG=collections.defaultdict(list);w_=[];P_=[];mx=[];sims=[];zero=[];ns=[];one=[];evs=[]
      for c,q in BD.items():
        O,tot=night(q,cap)
        if len(O)<9:continue
        mx.append(max(tot.values()));ret=[all(Y(*a) for a in L)*pay(L,z) for z,t,L in O];N.append((c[0],st.mean(ret)));W+=[x>0 for x in ret];zero.append(not any(ret))
        for z,t,L in O:
          p=math.prod(ch(*a) for a in L);P_.append(p);evs.append(p*pay(L,z));w_+=[v9(r,s) for s,r in L]
          for a in L:LG[c[0]].append(Y(*a)-ch(*a))
        U={(r['p'],r['mk'],s):ch(s,r) for _,_,L in O for s,r in L};IX=[[(r['p'],r['mk'],s) for s,r in L] for _,_,L in O];PY=[pay(L,z) for z,_,L in O]
        for _ in range(60):
          h={u:rnd.random()<p for u,p in U.items()};x=[all(h[i] for i in I)*y for I,y in zip(IX,PY)];sims.append(st.mean(x));ns.append(not any(x))
        lose=collections.Counter(r['p'] for _,_,L in O for s,r in L if not Y(s,r));one.append(max(lose.values(),default=0))
      if len(N)<8:print('THR1',src_,kind,'cap',cap,'too few nights',len(N));continue
      G=collections.defaultdict(list);[G[d].append(v) for d,v in N];lo,hi=ci(G)
      print(f"THR1 {src_} {kind} cap {cap if cap<99 else 'none'}: nights {len(N)} on {len(G)} days | leg value {100*st.mean(w_):.2f} | slip chance {100*st.mean(P_):.2f}% | paper return a $1 {st.mean(evs):.3f} | busiest player on {st.mean(mx):.1f} of 9, most {max(mx)} | if chances are right: swing of a night {st.pstdev(sims):.2f}, nights with no winner {100*st.mean(ns):.1f}% | what happened: slips won {100*st.mean(W):.1f}%, back {st.mean(v for _,v in N):.2f} [{lo:.2f} {hi:.2f}], no winner {100*st.mean(zero):.0f}%, slips one missed player sank {st.mean(one):.1f}")
    # 2: the legs of the main slips and the top of the list
    for nm_,f_ in(('main slip legs, 3 to 5',lambda q:[a for z,t,L in night(q,99)[0] if t==0 for a in L]),('best 3 by our score',lambda q:q[:3]),('best 10',lambda q:q[:10]),('11 to 50',lambda q:q[10:50]),('51 to 200',lambda q:q[50:200])):
      S_={}
      for c,q in BD.items():
        for s,r in f_(q):S_.setdefault((r['g'],r['p'],r['mk'],s),[]).append(r)
      if len(S_)<40:continue
      G=collections.defaultdict(list);sd_=[];hh=[];nd=[]
      for (g,p,mk,s),v in S_.items():a,b=st.mean(ch(s,r) for r in v),st.mean(Y(s,r) for r in v);G[v[0]['d']].append(b-a);sd_.append(a);hh.append(b);nd.append(st.mean(1/(r[s]*k) for r in v))
      lo,hi=ci(G);print(f"THR2 {src_} {kind}, {nm_}: {len(S_)} picks {len(G)} days, said {100*st.mean(sd_):.1f} hit {100*st.mean(hh):.1f} needed {100*st.mean(nd):.1f} gap {100*st.mean(x for v in G.values() for x in v):+.1f} [{100*lo:+.1f} {100*hi:+.1f}]")
    # picked with half the books, checked with the other half
    for top in(3,10,50):
      a1,a2,al=[],[],[]
      for c,v in D.items():
        q=[]
        for r in v:
          o=r['ol'][:]
          if len(o)<6:continue
          rnd.shuffle(o);x,y=st.median(o[::2]),st.median(o[1::2])
          for s in sd:
            if r[s]:q.append(((x if s=='o' else 1-x)*r[s],x if s=='o' else 1-x,y if s=='o' else 1-y))
        q.sort(reverse=True)
        if len(q)<60:continue
        for _,x,y in q[:top]:a1.append(x);a2.append(y)
      if a1:print(f"THR2 {src_} {kind}, best {top} chosen with half the books: those books say {100*st.mean(a1):.1f}, the other half says {100*st.mean(a2):.1f}, drop {100*(st.mean(a1)-st.mean(a2)):.1f} points ({len(a1)})")
# 3: the clock, Underdog's month
at=lambda q,h:next((z for z in reversed(q) if z[0]>=h),None)
MD=lambda a:dec(a)*BEV if a is not None else None
def look(x,h):  # Underdog's number, both payouts and the books' chance, h hours before
  z=at(x['seg'],h)
  if not z:return None
  B={}
  for b,q in x['bh']:
    y=at(q,h)
    if y and b not in SKIPB and y[2] is not None:B[b]={y[1]:(y[2],0,0)}
  f,n=chance(B,z[1],x['mk'])
  return None if n<3 else dict(l=z[1],o=MD(z[4] if len(z)>4 and z[4] is not None else z[2]),u=MD(z[5] if len(z)>5 and z[5] is not None else z[3]),f=f,n=n)
BYD=collections.defaultdict(list);[BYD[x['d']].append(x) for x in X]
for kind,sd in(('Overs only','o'),('Overs + unders','ou')):
  for h in(10,8,6,4,3,2,1,.5):
    P=[]
    for d,q in BYD.items():
      v=[]
      for x in q:
        c=look(x,h)
        if not c:continue
        r=dict(x,**c)
        for s in sd:
          if r[s]:v.append((sc(s,r),s,r))
      v.sort(key=lambda a:-a[0]);sn=set();k_=0
      for _,s,r in v:
        if r['p'] in sn:continue
        sn.add(r['p']);P.append((s,r));k_+=1
        if k_==12:break
    if len(P)<60:print('THR3',kind,h,'too few',len(P));continue
    out=[]
    for wait in(5,15,30,60,120):
      if wait/60>=h:continue
      same=low=gone=keep=0;dv=[]
      for s,r in P:
        c=look(r,h-wait/60)
        if not c or not c[s]:gone+=1;continue
        if c['l']!=r['l']:
          better=(c['l']<r['l'])==(s=='o')
          low+=not better;keep+=better;continue
        w=(c['f'] if s=='o' else 1-c['f'])*c[s];dv.append(w-v9(r,s));same+=abs(c[s]-r[s])<.005;keep+=w>=v9(r,s)-.02
      n=len(P);out.append(f"{wait} min: same number and price {100*same/n:.0f}%, still as good {100*keep/n:.0f}%, number moved against us {100*low/n:.1f}%, gone {100*gone/n:.1f}%, value change {100*st.mean(dv):+.2f}")
    G=collections.defaultdict(list);H=[]
    for s,r in P:
      if r['a']==r['l']:continue
      y=int((r['a']>r['l'])==(s=='o'));G[r['d']].append(y*r[s]);H.append((y,ch(s,r)))
    lo,hi=ci(G);print(f"THR3 {kind}, 12 best {h} hours before: {len(P)} picks {len(G)} days, worth {100*st.mean(v9(r,s) for s,r in P):.1f}, said {100*st.mean(b for _,b in H):.1f} hit {100*st.mean(a for a,_ in H):.1f}, back {st.mean(x for v in G.values() for x in v):.2f} [{lo:.2f} {hi:.2f}] || "+' | '.join(out))
