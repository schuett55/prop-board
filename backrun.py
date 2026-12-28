"""Run it backwards with the alternate numbers sportsbooks really posted before each game, in place of guessed ones. His ask, Dec 28, 2026. Totals only. python backrun.py season|month"""
import os
NEWOPT="""  RAW=(globals().get('G0') or dict(S=S))['S'];ALT=collections.defaultdict(lambda:collections.defaultdict(dict))
  for gid,g in RAW['g'].items():
    if not g.get('r') or 'a' not in g:continue
    A_,H_t=[TM.get(g[x].split()[-1]) for x in('a','h')];one=[]
    for b,mk,p,pt,o,u in g['r']:
      if '@' in mk or 'td' in mk or pt is None or not pt%1 or b=='underdog' or o is None:continue
      w=WHO.get(('nfl',key(p),A_)) or WHO.get(('nfl',key(p),H_t))
      if not w:continue
      c=GR.get(b,b)
      if u is not None and 1<=ip(o)+ip(u)<1.2:ALT[gid,w[0],mk.rstrip('+')][pt].setdefault(c,ip(o)/(ip(o)+ip(u)))
      elif u is None:one.append((w[0],mk.rstrip('+'),pt,c,ip(o)*(.875 if b=='betmgm' else .92)))
    for p_,mk,pt,c,q in one:ALT[gid,p_,mk][pt].setdefault(c,q)
  def rung(m,n,l):  # numbers Underdog is likely to have
    if m in('player_rush_yds','player_reception_yds'):return n==24.5 or n%10==9.5
    if m=='player_pass_yds':return n%25==24.5 or n%10==9.5
    return True
  OC={}
  def opts(r,alts):
    c=(id(r),alts,CUT)
    e=r['v']/r['dec']-r['f'];o=[(min(.95,max(.02,r['v']/r['dec'])),r['dec'],r['y'],0)]
    if not alts or '@' in r['mk'] or 'td' in r['mk']:return o
    X_=[]
    for n,v in ALT.get((r['g'],r['p'],r['mk']),{}).items():
      if abs(n-r['l'])<.4 or not rung(r['mk'],n,r['l']):continue
      h=[q for b,q in v.items() if b!=r['b']]
      if len(h)<NB:continue
      f=st.median(h);f=f if OV(r) else 1-f;es=(n<r['l'])==OV(r)
      if (f>r['f'])!=es or abs(f-r['f'])<.02 or not .2<f<.9:continue
      X_.append((abs(n-r['l']),es,n,f))
    X_.sort()
    for es in(True,False):
      for d_,_,n,f in [x for x in X_ if x[1]==es][:4]:o.append((min(.95,max(.02,f+e)),(.93-CUT)/f,int((real(r)>n)==OV(r)),1 if es else -1))
    return o
"""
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
  # single picks: every real alt number on every line, and on our list
  for nm,pf in(('EVERY LINE',lambda k,q:[dict(r,v=r['raw']) for r in q]),('OUR LIST .95+',lambda k,q:[r for r in pool2(k,q,0,'notd') if r['v']>=.95])):
    Z=collections.defaultdict(dict)
    for k,q in D.items():
      for r in pf(k,q):
        if '@' in r['mk']:continue
        for o in opts(r,'both'):
          t={0:'regular',1:'easier',-1:'harder'}[o[3]];w=(r['g'],r['p'],r['mk'],r['s'],round(o[1],2) if o[3] else 'r')
          for kk in((r['s'],t,'all'),(r['s'],t,r['mk'].replace('player_',''))):Z[kk].setdefault(w,(o[1],o[2],r['f'] if not o[3] else .93/o[1],r['d']))
    for kk,v in sorted(Z.items(),key=lambda a:(a[0][2]!='all',a[0][2],a[0][0],a[0][1])):
      v=list(v.values())
      if len(v)<(150 if nm[0]=='E' else 40):continue
      bk=lambda t:(lambda z:f"{st.mean(x[0]*x[1] for x in z):.2f}" if len(z)>20 else 'few')([x for x in v if (x[3]<MID)==t])
      print(f"  LEG {tag} {nm} {'over ' if kk[0]=='o' else 'under'} {kk[1]:8} {kk[2]:22} {len(v):6} said {100*st.mean(x[2] for x in v):.1f} hit {100*st.mean(x[1] for x in v):.1f} pays {st.mean(x[0] for x in v):.2f} back {st.mean(x[0]*x[1] for x in v):.2f} halves {bk(True)} {bk(False)}")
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
k_=T.index('  W_=.02');T=T[:k_]+NEWOPT+T[k_:];T=T.replace('  CUT=0\n','  CUT=0;NB=3\n');T=T.replace('@@BODY@@',BODY)
exec(compile(T,'scrub.py','exec'))
