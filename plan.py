"""His plan (Dec 28, 2026): $3 on two or three different slips a day at about 8 to 10x. How often one hits, cold spells, money, worse prices. The easier number's chance is learned only from the OTHER half of the days. Totals only. python plan.py season|month"""
import os
T=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'scrub.py')).read()
def rep(a,b):
  global T
  assert T.count(a)==1,a;T=T.replace(a,b)
i=T.index("  print('  PAIR',tag");j=T.index("  sys.exit()\n")
T=T[:i]+"@@BODY@@"+T[j:]
rep("=(r['l'],real(r))","=(r['l'],real(r),r['d'])")
rep("def gain(m,l,d):","def gain(m,l,d,h):");rep("c=(m,l,d)","c=(m,l,d,h)")
rep("B=BM.get(m,[]);","B=[x for x in BM.get(m,[]) if (x[2]<MID)!=h];")
rep("for a,v in q) if","for a,v,_ in q) if")
rep("gain(r['mk'],r['l'],r['l']-n)","gain(r['mk'],r['l'],r['l']-n,r['d']<MID)")
rep("(.865 if any(h in r['mk'] for h in HARD) else .93)/f","((.865 if any(h in r['mk'] for h in HARD) else .93)-CUT)/f")
rep("  W_=.02\n","  W_=.02\n  CUT=0\n")
BODY='''  import random as RN_
  def norules(q,oo):
    return [dict(r,v=r['raw'],few=0,sml=0,hi=0) for r in q if OV(r) or not oo]
  def scr(k,q,oo,z,used,cut,raw=0,lo=8,hi=10.5):
    nonlocal CUT
    CUT=cut;P=norules(q,oo) if raw else pool2(k,q,oo,'rules' if oo else 'notd');P=[r for r in P if r['p'] not in used]
    L=solve(P,z,lo,hi,'both')
    return L and (int(all(o[2] for o,_ in L)),math.prod(o[1] for o,_ in L),{r['p'] for _,r in L},sum(o[2] for o,_ in L))
  def app(k,q,oo,z,used):
    X=build([r for r in q if r['p'] not in used],z,oo,top=1)
    if not X:return None
    L=X[0];return (int(all(r['y'] for r in L)),math.prod(r['dec'] for r in L),{r['p'] for r in L},sum(r['y'] for r in L))
  # each plan: list of (who, overs only, legs)
  PL={'app today: 4 overs, 4 both':[('a',1,4),('a',0,4)],
   'app today: 4 overs, 4 both, 3 overs':[('a',1,4),('a',0,4),('a',1,3)],
   'ONE: 4 overs':[('s',1,4)],'ONE: 4 both':[('s',0,4)],
   'TWO: 4 overs, 4 both':[('s',1,4),('s',0,4)],
   'TWO: 4 overs, 4 overs':[('s',1,4),('s',1,4)],
   'TWO: 4 overs, 3 overs of today':[('s',1,4),('a',1,3)],
   'THREE: 4 overs, 4 both, 4 overs':[('s',1,4),('s',0,4),('s',1,4)],
   'THREE: 4 overs, 4 both, 5 overs':[('s',1,4),('s',0,4),('s',1,5)],
   'THREE: 4 overs, 4 both, 3 overs of today':[('s',1,4),('s',0,4),('a',1,3)],
   'TWO, players may repeat':[('s',1,4),('s',0,4),'rep'],
   'TWO, our rules off':[('r',1,4),('r',0,4)],
   'TWO, alt prices 3% worse':[('s',1,4),('s',0,4),.03],
   'TWO, alt prices 6% worse':[('s',1,4),('s',0,4),.06]}
  print('  PAIR',tag,'days',len({k[0] for k in D}))
  rnd=RN_.Random(7)
  gm=collections.defaultdict(set)
  for k,q in D.items():gm[k[0]]|={r['g'] for r in q}
  PL['SIX: overs and both by turns']=[('s',1,4),('s',0,4)]*3
  PL['TWO: both, both']=[('s',0,4)]*2
  for n,pl in PL.items():
    cut=next((x for x in pl if isinstance(x,float)),0);rp='rep' in pl;by=collections.defaultdict(list);nth=collections.defaultdict(lambda:collections.defaultdict(list))
    for k,q in D.items():
      used=set();R=[]
      for m,x in enumerate(y for y in pl if isinstance(y,tuple)):
        w,oo,z=x;s=app(k,q,oo,z,used) if w=='a' else scr(k,q,oo,z,used,cut,w=='r')
        if s:
          R.append((s[0],s[1],s[3]>=z-1 and not s[0]));nth[m][k[0]].append(s[0]*s[1])
          if not rp:used|=s[2]
      if R:by[k[0]].append(R)
    ds=sorted(by)
    if len(ds)<5:print('  PAIR',n,'few');continue
    d1=lambda f,t=None:st.mean(st.mean(f(R) for R in by[d]) for d in ds if t is None or (d<MID)==t)
    def big(f):
      z_=[d for d in ds if f(len(gm[d]))]
      if len(z_)<4:return 'few'
      m_=lambda g:st.mean(st.mean(g(R) for R in by[d]) for d in z_)
      return f"{100*m_(lambda R:any(a for a,_,_ in R)):.0f}% {m_(lambda R:sum(a*b for a,b,_ in R))/m_(len):.2f} ({len(z_)})"
    print(f"  PAIR   {n:42} days with 8+ games {big(lambda x:x>=8)}, 2 to 7 {big(lambda x:2<=x<8)}, 1 game {big(lambda x:x<2)}")
    bk=lambda t=None:d1(lambda R:sum(a*b for a,b,_ in R),t)/d1(lambda R:len(R),t)
    runs=[];cold=[];nw=[]
    for _ in range(3000):
      tot=c=mx=w=0
      for d in ds:
        R=rnd.choice(by[d]);g=sum(a*b for a,b,_ in R);tot+=3*(g-len(R));w+=g>0
        c=0 if g>0 else c+1;mx=max(mx,c)
      runs.append(tot);cold.append(mx);nw.append(w)
    runs.sort();cold.sort()
    print(f"  PAIR {n:42} days {len(ds)} pays {st.mean(b for v in by.values() for R in v for _,b,_ in R):4.1f}x | a win on {100*d1(lambda R:any(a for a,_,_ in R)):4.1f}% of days, 2+ wins {100*d1(lambda R:sum(a for a,_,_ in R)>1):4.1f}%, off by one {100*d1(lambda R:any(c for _,_,c in R) and not any(a for a,_,_ in R)):4.1f}% | back {bk():.2f} ({bk(True):.2f} {bk(False):.2f}) slips "+' '.join(f"{st.mean(st.mean(v) for v in nth[m].values()):.2f}" for m in sorted(nth))+f" | $3 each total {runs[1500]:+.0f} (bad {runs[300]:+.0f} good {runs[2700]:+.0f}, up in {100*sum(x>0 for x in runs)/3000:.0f}%) cold {cold[1500]} to {cold[2700]} days")
'''
T=T.replace("@@BODY@@",BODY)
exec(compile(T,'scrub.py','exec'))
