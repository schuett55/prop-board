"""Does a 60% hit 60%? And are lines priced only by books on another number bad? Named before looking, Dec 29, 2026 (from the outside review he sent). Saved NBA games, totals only, changes nothing."""
import io,contextlib,collections,random,statistics as st
src=open('nbastudy.py').read();src=src[:src.index("UQ=lambda s,c=lambda r:1:")]
def R_(a,b,n):
  global src
  assert src.count(a)==n,(a,src.count(a));src=src.replace(a,b)
R_("  return (st.median(o),len(o)) if o else (None,0)","  globals()['XX']=dict(ex=sum(l in N for b,N in B.items() if b!=skip),dis=max(o)-min(o) if o else 0)\n  return (st.median(o),len(o)) if o else (None,0)",1)
R_("E.append(dict(F,","E.append(dict(F,**XX,",1);R_("f,n=chance(P.get((k,mk),{}),l,mk)\n","f,n=chance(P.get((k,mk),{}),l,mk);xx=dict(XX) if P.get((k,mk)) else dict(ex=0,dis=0)\n",1);R_("X.append(dict(feats(k,d,mk,l,fv,tot),","X.append(dict(feats(k,d,mk,l,fv,tot),**xx,",1)
with contextlib.redirect_stdout(io.StringIO()):exec(compile(src,'nbastudy','exec'))
rnd=random.Random(5)
def ci(Q,v):
  G=collections.defaultdict(list);[G[r['d']].append(v(r)) for r in Q];z=[(sum(x),len(x)) for x in G.values()];b=sorted((lambda s:sum(x for x,_ in s)/sum(n for _,n in s))(rnd.choices(z,k=len(z))) for _ in range(400));return b[10],b[-11]
def show(n,Q):
  if len(Q)<60:print('CAL',n,len(Q),'too few');return
  lo,hi=ci(Q,lambda r:r['y']-r['f']);print(f"CAL {n}: {len(Q)} lines, {len({r['d'] for r in Q})} days, said {100*st.mean(r['f'] for r in Q):.1f} hit {100*st.mean(r['y'] for r in Q):.1f} gap {100*st.mean(r['y']-r['f'] for r in Q):+.1f} [{100*lo:+.1f} {100*hi:+.1f}]")
UD=[r for r in X if r['f'] and r['n']>=3]
for nm_,Q in(('BOOKS each line once',R),("UNDERDOG'S LINES 30 days, 3+ books",UD)):
  for a,b in((0,.3),(.3,.4),(.4,.45),(.45,.5),(.5,.55),(.55,.6),(.6,.65),(.65,.7),(.7,1)):show(f'{nm_} over {int(100*a)}-{int(100*b)}%',[r for r in Q if a<=r['f']<b])
  B=lambda g:st.mean((r['y']-g(r))**2 for r in Q);print(f"CAL {nm_} Brier books {B(lambda r:r['f']):.4f} | everything 50% {B(lambda r:.5):.4f} | overs down 1 point {B(lambda r:r['f']-.01):.4f} | down 2 {B(lambda r:r['f']-.02):.4f}")
for nm_,Q in(('SEASON stand-in lines',[r for r in E if r['n']>=3]),("UNDERDOG'S LINES",UD)):
  for t,c in(('no book on his number, all moved',lambda r:r['ex']==0),('1 or 2 on it',lambda r:1<=r['ex']<=2),('3+ on it',lambda r:r['ex']>=3),('books within 3 points',lambda r:r['dis']<.03),('books 3 to 6 apart',lambda r:.03<=r['dis']<.06),('books 6 to 10 apart',lambda r:.06<=r['dis']<.1),('books 10+ apart',lambda r:r['dis']>=.1),('exactly 3 books',lambda r:r['n']==3),('6+ books',lambda r:r['n']>=6)):
    q=[r for r in Q if c(r)];show(f'{nm_}, {t}',q)
    if len(q)>=60:print(f"CAL   Brier {st.mean((r['y']-r['f'])**2 for r in q):.4f} against 50% {st.mean((r['y']-.5)**2 for r in q):.4f}")
