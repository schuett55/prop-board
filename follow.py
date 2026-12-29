"""Follow-up, 12:19 PM: unders, too good to be true, bet types that held in every period. Three questions from the outside review (Dec 29, 2026, 12:09 PM), measures named before looking: 1 what a limit on slips per player costs and saves, 2 are the picks we choose as likely as we say, 3 how fast a pick loses its price. NBA. Saved games, totals only, changes nothing."""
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

LBL=lambda m:m.replace('player_','')
def line(tag,V,k,by=None):  # V: (side,row); one entry per bet
  S_=collections.defaultdict(list);[S_[r['g'],r['p'],r['mk'],s].append(r) for s,r in V]
  if len(S_)<40:print('FOL',tag,len(S_),'too few');return
  G=collections.defaultdict(list);B=collections.defaultdict(list);x=[];y=[];nd=[]
  for (g,p,mk,s),v in S_.items():a,b=st.mean(ch(s,r) for r in v),Y(s,v[0]);G[v[0]['d']].append(b-a);B[v[0]['d']].append(st.mean(b*r[s]*k for r in v));x.append(a);y.append(b);nd.append(st.mean(1/(r[s]*k) for r in v))
  lo,hi=ci(G);l2,h2=ci(B);print(f"FOL {tag}: {len(x)} bets {len(G)} days {len({(k_[0],k_[1]) for k_ in S_})} players a night, said {100*st.mean(x):.1f} hit {100*st.mean(y):.1f} needed {100*st.mean(nd):.1f} gap {100*(st.mean(y)-st.mean(x)):+.1f} [{100*lo:+.1f} {100*hi:+.1f}] back {st.mean(z for v in B.values() for z in v):.2f} [{l2:.2f} {h2:.2f}]")
SRC=(('SEASON',[r for r in E if r['b'] in SMB and r['n']>=3],1),("UNDERDOG",[r for r in X if r['f'] and r['n']>=3],1/BV))
for src_,Q,k in SRC:
  D=collections.defaultdict(list);[D[r['d'],r.get('b','UD')].append(r) for r in Q]
  # 1 unders on their own
  for sd,nm_ in(('u','unders'),('o','overs')):
    for top in(3,10,50):
      a1,a2=[],[]
      for c,v in D.items():
        q=[]
        for r in v:
          o=r['ol'][:]
          if len(o)<6 or not r[sd]:continue
          rnd.shuffle(o);x,y=st.median(o[::2]),st.median(o[1::2]);x,y=(x,y) if sd=='o' else (1-x,1-y);q.append((x*r[sd],x,y))
        q.sort(reverse=True)
        if len(q)>=30:a1+=[z[1] for z in q[:top]];a2+=[z[2] for z in q[:top]]
      if a1:print(f"FOL {src_} {nm_} best {top}, chosen by half the books {100*st.mean(a1):.1f}, other half {100*st.mean(a2):.1f}, rosy by {100*(st.mean(a1)-st.mean(a2)):.1f} ({len(a1)})")
    line(f'{src_} best 10 {nm_} a day',[(sd,r) for v in D.values() for r in sorted((r for r in v if r[sd]),key=lambda r:-v9(r,sd))[:10]],k)
  # 3 what sits behind the picks that look 8%+ better than fair
  T=[(s,r) for r in Q for s in 'ou' if r[s] and v9(r,s)*k>=1.08];C=[(s,r) for r in Q for s in 'ou' if r[s] and .95<=v9(r,s)*k<1.02]
  line(f'{src_} 8%+ all',T,k);line(f'{src_} modest .95 to 1.02',C,k)
  for n,c in(('no or 1-2 books on his number',lambda s,r:r['ex']<3),('3+ books on it',lambda s,r:r['ex']>=3),('books within 6 points',lambda s,r:max(r['ol'])-min(r['ol'])<.06),('books 6 to 12 apart',lambda s,r:.06<=max(r['ol'])-min(r['ol'])<.12),('books 12+ apart',lambda s,r:max(r['ol'])-min(r['ol'])>=.12),('3 to 5 books',lambda s,r:r['n']<=5),('6+ books',lambda s,r:r['n']>=6),('likely, 50%+',lambda s,r:ch(s,r)>=.5),('unlikely, under 45%',lambda s,r:ch(s,r)<.45),('overs',lambda s,r:s=='o'),('unders',lambda s,r:s=='u')):
    line(f'{src_} 8%+, {n}',[a for a in T if c(*a)],k);line(f'{src_} modest, {n}',[a for a in C if c(*a)],k)
  if src_=='UNDERDOG':
    def last(q):return min((z[0] for z in q),default=99)  # hours before the game of the newest change
    for n,c in(('Underdog last changed after the books',lambda s,r:r['bh'] and last(r['seg'])<=min(last(q) for _,q in r['bh'])),('the books changed after Underdog',lambda s,r:r['bh'] and last(r['seg'])>min(last(q) for _,q in r['bh'])),('Underdog unchanged 6+ hours',lambda s,r:last(r['seg'])>=6),('Underdog changed in the last 2 hours',lambda s,r:last(r['seg'])<2),('a regular on his team sat',lambda s,r:r['out']>=1),('nobody out',lambda s,r:r['out']==0)):
      line(f'{src_} 8%+, {n}',[a for a in T if c(*a)],k);line(f'{src_} modest, {n}',[a for a in C if c(*a)],k)
    dd=collections.Counter(r['d'] for _,r in T);print('FOL UNDERDOG 8%+ biggest day',max(dd.values()),'of',len(T))
# 4 bet types, three stretches: first half of the season and second half before Underdog's month at sportsbooks, then Underdog's month
d0=min(r['d'] for r in X);S0=[r for r in SRC[0][1] if r['d']<d0];dy=sorted({r['d'] for r in S0});mid=dy[len(dy)//2]
P3=(('early',[r for r in S0 if r['d']<mid],1),('middle',[r for r in S0 if r['d']>=mid],1),('Underdog month',SRC[1][1],SRC[1][2]));print('FOL stretches',[(n,len({r['d'] for r in q})) for n,q,_ in P3])
for mk in sorted({r['mk'] for r in X}):
  for sd in 'ou':
    for fl in(0,.95):
      o=[];g=[]
      for n,q,k in P3:
        S_=collections.defaultdict(list);[S_[r['g'],r['p']].append(r) for r in q if r['mk']==mk and r[sd] and v9(r,sd)*k>=fl]
        if len(S_)<60:o.append(f'{n} few');g.append(None);continue
        b=st.mean(Y(sd,v[0])*st.mean(r[sd]*k for r in v) for v in S_.values());o.append(f"{n} {b:.2f} ({len(S_)})");g.append(b)
      if any(x is not None for x in g):print(f"FOL4 NBA {LBL(mk)} {'over' if sd=='o' else 'under'} {'any price' if not fl else 'worth .95+'}: "+' | '.join(o)+(' ALL THREE ABOVE 1' if all(x and x>=1 for x in g) else ''))
