"""Three questions from the outside review (Dec 29, 2026, 12:09 PM), measures named before looking: 1 what a limit on slips per player costs and saves, 2 are the picks we choose as likely as we say, 3 how fast a pick loses its price. NBA. Saved games, totals only, changes nothing."""
import io,contextlib,collections,random,math,statistics as st
src=open('nbastudy.py').read();src=src[:src.index("UQ=lambda s,c=lambda r:1:")]
def R_(a,b):
  global src
  assert src.count(a)==1,a;src=src.replace(a,b)
R_("  return (st.median(o),len(o)) if o else (None,0)","  globals()['XO']=list(o);globals()['XE']=sum(l in N for b,N in B.items() if b!=skip)\n  return (st.median(o),len(o)) if o else (None,0)")
R_("E.append(dict(F,","E.append(dict(F,ol=XO,ex=XE,");R_("f,n=chance(P.get((k,mk),{}),l,mk)\n","f,n=chance(P.get((k,mk),{}),l,mk);xo=list(XO) if P.get((k,mk)) else [];xe=XE if P.get((k,mk)) else 0\n");R_("X.append(dict(feats(k,d,mk,l,fv,tot),","X.append(dict(feats(k,d,mk,l,fv,tot),ol=xo,ex=xe,")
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
  for sd,kind in(('o','overs'),('u','unders'),('ou','both')):
    for a,b in((.88,.92),(.92,.95),(.95,.98),(.98,1.01),(1.01,1.04),(1.04,1.08),(1.08,1.15),(1.15,9)):
      for en,ec in(('all',lambda r:1),('3+ books on his number',lambda r:r['ex']>=3)):
        S_=collections.defaultdict(list);[S_[r['g'],r['p'],r['mk'],s].append(r) for r in Q for s in sd if r[s] and a<=v9(r,s)*k<b and ec(r)]
        if len(S_)<60:continue
        G=collections.defaultdict(list);x=[];y=[];nd=[];bk=[]
        for (g,p,mk,s),v in S_.items():p_,q_=st.mean(ch(s,r) for r in v),Y(s,v[0]);G[v[0]['d']].append(q_-p_);x.append(p_);y.append(q_);nd.append(st.mean(1/(r[s]*k) for r in v));bk.append(st.mean(q_*r[s]*k for r in v))
        lo,hi=ci(G);print(f"THR2b {src_} {kind} worth {a} to {b}, {en}: {len(x)} picks {len(G)} days said {100*st.mean(x):.1f} hit {100*st.mean(y):.1f} needed {100*st.mean(nd):.1f} gap {100*(st.mean(y)-st.mean(x)):+.1f} [{100*lo:+.1f} {100*hi:+.1f}] back {st.mean(bk):.2f}")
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
      same=low=gone=keep=0;dv=[];g0=lost=0;need_=1/1.0047*1.0
      for s,r in P:
        c=look(r,h-wait/60);gd=v9(r,s)/BV>=1;g0+=gd
        if gd:lost+=not c or not c[s] or c['l']!=r['l'] and not (c['l']<r['l'])==(s=='o') or c['l']==r['l'] and (c['f'] if s=='o' else 1-c['f'])*c[s]/BV<1
        if not c or not c[s]:gone+=1;continue
        if c['l']!=r['l']:
          better=(c['l']<r['l'])==(s=='o')
          low+=not better;keep+=better;continue
        w=(c['f'] if s=='o' else 1-c['f'])*c[s];dv.append(w-v9(r,s));same+=abs(c[s]-r[s])<.005;keep+=w>=v9(r,s)-.02
      n=len(P);out.append(f"{wait} min: same number and price {100*same/n:.0f}%, still as good {100*keep/n:.0f}%, number moved against us {100*low/n:.1f}%, gone {100*gone/n:.1f}%, value change {100*st.mean(dv):+.2f}, of {g0} above break-even {100*lost/max(1,g0):.0f}% fell under")
    G=collections.defaultdict(list);H=[]
    for s,r in P:
      if r['a']==r['l']:continue
      y=int((r['a']>r['l'])==(s=='o'));G[r['d']].append(y*r[s]);H.append((y,ch(s,r)))
    lo,hi=ci(G);print(f"THR3 {kind}, 12 best {h} hours before: {len(P)} picks {len(G)} days, worth {100*st.mean(v9(r,s) for s,r in P):.1f}, said {100*st.mean(b for _,b in H):.1f} hit {100*st.mean(a for a,_ in H):.1f}, back {st.mean(x for v in G.values() for x in v):.2f} [{lo:.2f} {hi:.2f}] || "+' | '.join(out))
