"""Scrub the whole board: every prop, every number higher and lower, touchdowns and early lines too, and build the 3, 4 or 5 leg slip with the best chance that pays about 6.25x (or 8 to 11x). His ask, Dec 28, 2026. Totals only. python scrub.py season|month"""
import os
S_=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'twoleg.py')).read()
a='''  VER=[('now',{})''';assert S_.count(a)==1
NEW='''  import math,textwrap,numpy as np
  TDS=collections.defaultdict(list)
  if PART=='season':
    src=open(HERE_+'/check.py').read();i=src.index("  H_=[];sp_t=");j=src.index("  DH=collections");exec(compile(textwrap.dedent(src[i:j]),'td','exec'),globals())
    for r in H_:
      if r['td']:TDS[r['d'],r['b']].append(dict(r,raw=r['f']*r['dec'],ea=False,tp=0,cold=False))
  real=lambda r:STAT.get(('nfl',r['mk'],r['p']),{}).get(r['d'],0)
  BM=collections.defaultdict(dict)
  for r in Q0:
    if '@' not in r['mk'] and 'td' not in r['mk']:BM[r['mk']][r['d'],r['p'],r['l']]=(r['l'],real(r))
  BM={m:list(v.values()) for m,v in BM.items()};GP={}
  def gain(m,l,d):
    c=(m,l,d)
    if c not in GP:
      B=BM.get(m,[]);q=[x for x in B if .7*l<=x[0]<=1.4*l];q=q if len(q)>=80 else B
      GP[c]=st.mean((v>a-d)-(v>a) for a,v in q) if len(q)>=80 else None
    return GP[c]
  def ladder(r):
    m,l=r['mk'],r['l']
    if m in('player_rush_yds','player_reception_yds'):L=[24.5]+[x+.5 for x in range(29,300,10)]
    elif m=='player_pass_yds':L=[x-.5 for x in range(100,400,25)]
    elif m=='player_receptions':L=[x+.5 for x in range(0,15)]
    elif m=='player_kicking_points':L=[x+.5 for x in range(1,14)]
    elif m=='player_rush_attempts':L=[l+3*k for k in(-2,-1,1,2)]
    elif m=='player_pass_attempts':L=[l+3*k for k in(-2,-1,1,2)]
    else:return []
    L=[x for x in L if x>0 and abs(x-l)>.4];return sorted((x for x in L if x<l),reverse=True)[:2]+sorted(x for x in L if x>l)[:2]
  HARD=('kick','pass_attempts')
  def opts(r,alts):  # (our chance, pays, hit, kind of number)
    e=r['v']/r['dec']-r['f'];o=[(min(.95,max(.02,r['v']/r['dec'])),r['dec'],r['y'],0)]
    if not alts or '@' in r['mk'] or 'td' in r['mk']:return o
    for n in ladder(r):
      g=gain(r['mk'],r['l'],r['l']-n)
      if g is None:continue
      f=r['f']+(g if OV(r) else -g);es=f>r['f']
      if abs(f-r['f'])<.02 or not .2<f<.9 or (alts=='easier' and not es):continue
      o.append((min(.95,max(.02,f+e)),(.865 if any(h in r['mk'] for h in HARD) else .93)/f,int((real(r)>n)==OV(r)),1 if es else -1))
    return o
  W_=.02
  def solve(P,z,lo,hi,alts):  # best chance in the payout band, one leg a game
    by=collections.defaultdict(list);kf=lambda r:r['g']
    if len({kf(r) for r in P})<z:kf=lambda r:(r['g'],r['t'])
    if len({kf(r) for r in P})<z:kf=lambda r:(r['g'],r['p'])
    for r in P:
      for o in opts(r,alts):by[kf(r)].append((o,r))
    if len(by)<z:return None
    nb=int(math.log(hi)/W_)+2;A=np.full((z+1,nb),-1e9);A[0,0]=0;back=[]
    for g,O_ in by.items():
      O_=sorted(O_,key=lambda x:-x[0][0]*x[0][1])[:60];N=A.copy();ch=np.full((z+1,nb),-1)
      for i,(o,r) in enumerate(O_):
        s=int(round(math.log(o[1])/W_))
        if s<=0 or s>=nb:continue
        c=A[:-1,:nb-s]+math.log(o[0]);t=N[1:,s:];m=c>t;t[m]=c[m];ch[1:,s:][m]=i
      back.append((O_,ch,A));A=N
    a_=int(math.ceil(math.log(lo)/W_));row=A[z,a_:]
    if row.max()<-1e8:return None
    k=int(row.argmax())+a_;q=z;L=[]
    for O_,ch,_ in back[::-1]:
      i=ch[q,k]
      if i>=0:
        o,r=O_[i];L.append((o,r));q-=1;k-=int(round(math.log(o[1])/W_))
        if q==0:break
    return L if q==0 else None
  def pool2(k,q,oo,kind):
    P=[dict(r) for r in pool_(q,oo)[0]]  # our rules, short prices and small yards out
    if kind in('all','allprice') and not oo:
      have={(r['p'],r['mk'],r['s']) for r in P};P+=[dict(r,v=r['raw']) for r in q if not OV(r) and (r['p'],r['mk'],'u') not in have]
    if kind!='notd':P+=[dict(r,v=r['raw'],few=0,sml=0,hi=0) for r in TDS.get(k,[])]
    if kind=='good':P=[r for r in P if r['v']>=.95]
    return P
  print('  PAIR',tag,'days',len({k[0] for k in D}),'touchdown lines',sum(len(v) for v in TDS.values()))
  def show(n,rows,tail=''):
    by=collections.defaultdict(list);[by[x[0]].append(x) for x in rows]
    if len(by)<8:return print(f"  PAIR {n:66} few days ({len(by)})")
    mean=lambda f,t=None:st.mean(st.mean(f(x) for x in v) for d,v in by.items() if t is None or (d<MID)==t)
    print(f"  PAIR {n:66} days {len(by):2} won {100*mean(lambda x:x[1]):4.1f}% pays {st.mean(x[2] for x in rows):4.1f}x back {mean(lambda x:x[1]*x[2]):.2f} ({mean(lambda x:x[1]*x[2],True):.2f} {mean(lambda x:x[1]*x[2],False):.2f}) legs hit {100*mean(lambda x:x[3]):.0f}{tail}")
  for oo in(0,1):
    nm='OVERS ONLY  ' if oo else 'OVERS+UNDERS'
    for z in(3,4,5):
      show(f"{nm} {z} legs, the app today",[(k[0],int(all(r['y'] for r in L)),math.prod(r['dec'] for r in L),st.mean(r['y'] for r in L)) for k,q in D.items() for L in build(q,z,oo,top=1)])
      for lo,hi in((5.6,7.2),(8,11)):
        for n,kind,alts in(('FULL SCRUB, every number both ways','rules','both'),('full scrub, easier numbers only','rules','easier'),('full scrub, regular numbers only','rules',None),('full scrub, no touchdowns','notd','both'),('only our best picks (.95+), any number','good','both'))+((('full scrub, any under too','all','both'),) if not oo else ()):
          if kind=='notd' and PART!='season':continue
          rows=[];mix=collections.Counter()
          for k,q in D.items():
            L=solve(pool2(k,q,oo,kind),z,lo,hi,alts)
            if not L:continue
            rows.append((k[0],int(all(o[2] for o,_ in L)),math.prod(o[1] for o,_ in L),st.mean(o[2] for o,_ in L)))
            for o,r in L:mix['TD' if 'td' in r['mk'] else 'early' if '@' in r['mk'] else {0:'regular',1:'easier',-1:'harder'}[o[3]]]+=1
          t=sum(mix.values()) or 1;show(f"{nm} {z} legs {lo} to {hi}x, {n}",rows,' | '+' '.join(f"{a} {100*c/t:.0f}%" for a,c in mix.most_common()))
  # does a harder or easier number ever beat the regular one on the same pick?
  G=collections.defaultdict(list)
  for k,q in D.items():
    for oo in(0,):
      for r in pool_(q,oo)[0]:
        if r['v']<.95:continue
        for o in opts(r,'both'):G['over' if OV(r) else 'under',o[3]].append((o[1],o[2],r['d']))
  for k,v in sorted(G.items()):print(f"  LEG our .95+ {k[0]:5} number {dict([(0,'regular'),(1,'easier'),(-1,'harder')])[k[1]]:8} {len(v):5} hit {100*st.mean(x[1] for x in v):.0f} pays {st.mean(x[0] for x in v):.2f} back {st.mean(x[0]*x[1] for x in v):.2f}")
  sys.exit()
'''
exec(compile(S_.replace(a,NEW+a),'twoleg.py','exec'))
