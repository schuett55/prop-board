"""What the scrub likes to pick on busy and slow days, and must-have mixes. How often one hits, cold spells, money, worse prices. The easier number's chance is learned only from the OTHER half of the days. Totals only. python kinds.py season|month"""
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
  gm=collections.defaultdict(set)
  for k,q in D.items():gm[k[0]]|={r['g'] for r in q}
  bz=lambda d:'busy 8+' if len(gm[d])>=8 else 'mid 2-7' if len(gm[d])>1 else 'one game'
  kd=lambda o,r:'TD' if 'td' in r['mk'] else 'early' if '@' in r['mk'] else {0:'regular',1:'easier',-1:'harder'}[o[3]]
  print('  PAIR',tag,'days',collections.Counter(bz(d) for d in gm))
  # what it picks, six different slips a day, by size of the day
  T_=collections.defaultdict(list);W=collections.Counter(k[0] for k in D)
  for k,q in D.items():
    used=set()
    for m in range(6):
      oo=(m+1)%2;P=[r for r in pool2(k,q,oo,'rules') if r['p'] not in used];L=solve(P,4,8,10.5,'both')
      if not L:continue
      used|={r['p'] for _,r in L}
      for o,r in L:
        x=(1/W[k[0]],o[0],o[1],o[2]);T_[bz(k[0]),kd(o,r)].append(x);T_[bz(k[0]),'~'+r['mk'].replace('player_','').split('@')[0]+(' o' if OV(r) else ' u')].append(x)
  for b in('busy 8+','mid 2-7','one game'):
    t=sum(x[0] for (bb,kk),v in T_.items() if bb==b and kk[0]!='~' for x in v) or 1
    for (bb,kk),v in sorted(T_.items(),key=lambda a:-sum(x[0] for x in a[1])):
      w=sum(x[0] for x in v)
      if bb==b and (kk[0]!='~' or w>=8):print(f"  LEG {tag} {b:9} {kk:28} {100*w/t:4.1f}% of legs, legs {w:5.0f}, said {100*sum(x[0]*x[1] for x in v)/w:.0f} hit {100*sum(x[0]*x[3] for x in v)/w:.0f} pays {sum(x[0]*x[2] for x in v)/w:.2f} back {sum(x[0]*x[2]*x[3] for x in v)/w:.2f}")
  # how good are ALL candidates of each kind on our list, not only the ones chosen
  T_=collections.defaultdict(list)
  for k,q in D.items():
    for r in pool2(k,q,0,'rules'):
      for o in opts(r,'both'):T_[bz(k[0]),kd(o,r),'worth .95+' if o[0]*o[1]>=.95*1.87*.5373 else 'under'].append((1/W[k[0]],o[1],o[2]))
  for (b,kk,g),v in sorted(T_.items()):
    w=sum(x[0] for x in v)
    if w>=15:print(f"  LEG {tag} ALL {b:9} {kk:8} {g:10} {w:5.0f} hit {100*sum(x[0]*x[2] for x in v)/w:.0f} back {sum(x[0]*x[1]*x[2] for x in v)/w:.2f}")
  def force(P,z,kind,lo=8,hi=10.5):
    C=sorted(((o,r) for r in P for o in opts(r,'both') if kd(o,r)==kind),key=lambda a:-a[0][0]*a[0][1])[:6];best=None;ng=len({r['g'] for r in P})>=z
    for o,r in C:
      L=solve([s for s in P if (s['g']!=r['g'] if ng else s['p']!=r['p'])],z-1,lo/o[1],hi/o[1],'both')
      if L:
        c=o[0]*math.prod(a[0] for a,_ in L)
        if best is None or c>best[0]:best=(c,L+[(o,r)])
    return best and best[1]
  for n in('its own pick','must have TD','must have early','must have harder','must have easier','regular only','no TD, no early'):
    by=collections.defaultdict(list)
    for k,q in D.items():
      used=set();R=[]
      for oo in(1,0):
        P=[r for r in pool2(k,q,oo,'rules') if r['p'] not in used]
        if n[:2]=='no':P=[r for r in P if 'td' not in r['mk'] and '@' not in r['mk']]
        L=force(P,4,n.split()[-1]) if n[:4]=='must' else solve([r for r in P if 'td' not in r['mk'] and '@' not in r['mk']],4,8,14,None) if n=='regular only' else solve(P,4,8,10.5,'both')
        if L:R.append((int(all(o[2] for o,_ in L)),math.prod(o[1] for o,_ in L)));used|={r['p'] for _,r in L}
      if R:by[k[0]].append(R)
    def row(b):
      z_=[d for d in by if b is None or bz(d)==b]
      if len(z_)<4:return 'few'
      m_=lambda g:st.mean(st.mean(g(R) for R in by[d]) for d in z_)
      return f"win day {100*m_(lambda R:any(a for a,_ in R)):.0f}% back {m_(lambda R:sum(a*b for a,b in R))/m_(len):.2f} ({len(z_)})"
    print(f"  PAIR {tag} two 4s, {n:18} all {row(None)} | busy {row('busy 8+')} | mid {row('mid 2-7')} | one game {row('one game')}")
'''
T=T.replace("@@BODY@@",BODY)
exec(compile(T,'scrub.py','exec'))
