"""Pair it all together: every line and prop, each at its best number, learned from earlier days only. His ask, Dec 28, 2026. Moved prices are a guess at the cut seen on his phone. Totals only. python pairing.py season|month"""
# pairing2: stress test of the version that held
import os
S_=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'twoleg.py')).read()
a='''  VER=[('now',{})''';assert S_.count(a)==1
NEW='''  CNT={'player_rush_attempts','player_receptions','player_pass_attempts','player_pass_completions','player_kicking_points','player_field_goals_made'};HARD={'player_kicking_points','player_field_goals_made','player_pass_attempts','player_pass_completions'}
  def step(m):return 1 if m in CNT else 10 if 'pass' in m and 'yds' in m else 5 if 'yds' in m else 2
  real=lambda r:STAT.get(('nfl',r['mk'],r['p']),{}).get(r['d'],0)
  fixed=lambda r:'@' in r['mk'] or 'td' in r['mk'] or 'sacks' in r['mk'] or 'interception' in r['mk'] or 'tackle' in r['mk']
  for r in Q0:
    if 'ea' not in r or 'hi' not in r:prep(r)
    if 'few' not in r:r['few']=few(r);r['sml']=sml(r)
  H0=list(Q0)+([r for r in Q if r['ea']] if Q is not Q0 else [])
  BM=collections.defaultdict(dict)
  for r in Q0:
    if not fixed(r):BM[r['mk']][r['d'],r['p'],r['l']]=(r['l'],real(r))
  BM={m:list(v.values()) for m,v in BM.items()};GP={}
  def gain(m,l,d):
    c=(m,round(l),d)
    if c not in GP:
      B=BM.get(m,[]);q=[x for x in B if .7*l<=x[0]<=1.4*l];q=q if len(q)>=80 else B
      GP[c]=st.mean((v>a-d)-(v>a) for a,v in q) if len(q)>=80 else None
    return GP[c]
  HC=[0]
  def mv(r,n):  # the same pick n steps easier (below 0 harder)
    if not n:return r['f'],r['dec'],r['y']
    if fixed(r) or r['l'] is None:return None
    s=step(r['mk'])*n*(1 if OV(r) else -1);nl=r['l']-s;g=gain(r['mk'],r['l'],s)
    if g is None or nl<=0:return None
    f=r['f']+(g if OV(r) else -g)
    if not .15<f<.9:return None
    return f,((.865 if r['mk'] in HARD else .92)+HC[0])/f,int((real(r)>nl)==OV(r))
  def kind(r):
    if r['ru']:return 'tough run'+r['s']
    if r['cu'] or r['cold']:return 'cold rec'+r['s'] if OV(r) or r['cu'] else 'cold2'+r['s']
    if OV(r):
      if r['tp'] or r['few']:return 'trap'
      if r['mk']=='player_receptions':return 'catches '+('low' if r['l']<=2.5 else 'star' if r['l']>=5.5 else 'mid')+'o'
      if r['sml']:return 'small yards o'
      if r['hi']:return 'long price o'
    return r['mk'].replace('player_','')+' '+r['s']
  MV=(-1,0,1,2)
  one=collections.defaultdict(list)  # one entry per bet: day -> (kind, side, move, chance, hit)
  G_=collections.defaultdict(list)
  for r in H0:G_[r['d'],r['g'],r['p'],r['mk'],r['s']].append(r)
  for k,v in G_.items():
    r=dict(v[len(v)//2]);r['f']=st.median(z['f'] for z in v if z['l']==r['l'])
    for n in MV:
      o=mv(r,n)
      if o:one[r['d']].append((kind(r),r['s'],n,o[0],o[2]))
  LE={};sk=collections.defaultdict(float);nk=collections.Counter();ss=collections.defaultdict(float);ns=collections.Counter();alld=sorted(set(one)|{k[0] for k in D})
  for d in alld:
    LE[d]=(dict(sk),dict(nk),dict(ss),dict(ns))
    for k,s,n,f,y in one.get(d,[]):sk[k,n]+=y-f;nk[k,n]+=1;ss[s,n]+=y-f;ns[s,n]+=1
  def delta(d,k,s,n,K=150):
    a,b,c,e=LE[d];p=c.get((s,n),0)/(e.get((s,n),0)+600);return (a.get((k,n),0)+K*p)/(b.get((k,n),0)+K)
  def best_num(r,moves,w,strictk=0):
    o_=[]
    for n in moves:
      o=mv(r,n)
      if o:
        f=o[0]+delta(r['d'],kind(r),r['s'],n);o_.append((f*o[1]+w*(f-.5),n,o,f))
    if not o_:return None
    v,n,o,f=max(o_,key=lambda z:z[0]);return dict(r,v=v,wo=f*o[1],n_=n,f=o[0],dec=o[1],y=o[2],raw=o[0]*o[1],hi=0,sml=0)
  def learned(q,z,oo,moves=(0,),w=0,floor=0,both=1):
    P=[x for x in (best_num(r,moves,w) for r in q if OV(r) or not oo) if x and x['wo']>=floor and .3<x['f']];P.sort(key=lambda r:-r['v'])
    L=shuf(P,z);return L[:1]
  def same(q,z,oo,moves=(-1,0,1,2),w=0):
    L=build(q,z,oo,top=1);return [[best_num(r,moves,w) for r in l] for l in L]
  KEEP=HARD|{'player_pass_yds'}
  def rule(q,z,oo,n,only=None,w=None):
    L=build(q,z,oo,top=1);o=[]
    for l in L:
      idx=set(range(len(l)))
      if w:idx=set(sorted(idx,key=lambda i:l[i]['f'])[:w])
      m=[]
      for i,r in enumerate(l):
        v=mv(r,n) if i in idx and r['mk'] not in KEEP and (only is None or only(r)) else None;m.append(dict(r,n_=n if v else 0,**(dict(f=v[0],dec=v[1],y=v[2]) if v else {})))
      o.append(m)
    return o
  def hc(x,fn):
    def g(q,z,o):
      HC[0]=x
      try:return fn(q,z,o)
      finally:HC[0]=0
    return g
  nolearn=lambda w:(lambda q,z,o:[[(lambda c:dict(r,n_=c[1],f=c[2][0],dec=c[2][1],y=c[2][2]))(max(((v[0]*v[1]+w*(v[0]-.5),n,v) for n in MV for v in[mv(r,n)] if v),key=lambda t:t[0])) for r in l] for l in build(q,z,o,top=1)])
  VE=[("today's slip",None)]+[(f'lean {w}',(lambda w:lambda q,z,o:same(q,z,o,w=w))(w)) for w in(.25,.5,.75)]+[(f'lean .5, price {x:+}',hc(x,lambda q,z,o:same(q,z,o,w=.5))) for x in(-.03,-.05,.02)]+[('lean .5, nothing learned',nolearn(.5)),
   ('RULE all 1 easier but kicks and passing',lambda q,z,o:rule(q,z,o,1)),('RULE all 2 easier but kicks and passing',lambda q,z,o:rule(q,z,o,2)),('RULE unders 1 easier',lambda q,z,o:rule(q,z,o,1,lambda r:not OV(r))),('RULE unders 2 easier',lambda q,z,o:rule(q,z,o,2,lambda r:not OV(r))),('RULE one shaky leg 1 easier',lambda q,z,o:rule(q,z,o,1,None,1)),
   ('RULE all 1 easier, price -.03',hc(-.03,lambda q,z,o:rule(q,z,o,1))),('RULE unders 1 easier, price -.03',hc(-.03,lambda q,z,o:rule(q,z,o,1,lambda r:not OV(r))))]
  USED=collections.defaultdict(list)
  print('  PAIR',tag,'split',MID)
  for oo in(0,1):
    for z in(2,3,4):
      for n,fn in VE:
        X=[]
        for k,q in D.items():
          L=fn(q,z,oo) if fn else build(q,z,oo,top=1)
          for l in L:
            X.append((k[0],)+grade(l,z))
            if n in('lean 0.5',"today's slip") and fn:
              for r in l:USED[oo,n,kind(r) if 'hh' in r else '?',r['n_']].append((r['d'],r['f'],r['y'],r['dec']))
        by=collections.defaultdict(list);[by[x[0]].append(x) for x in X]
        if len(by)<8:print(f"  PAIR {'overs' if oo else 'both '} {z} {n:40} few days ({len(by)})");continue
        bk=lambda t=None:(lambda v:st.mean(v) if len(v)>2 else 0)([st.mean(x[2] for x in v) for d,v in by.items() if t is None or (d<MID)==t])
        T=[];C=[];rg=random.Random(3)
        for _ in range(800):
          t=0;c_=m=0
          for d in sorted(by):
            y=rg.choice(by[d])[2];t+=5*y-5;c_=0 if y>1 else c_+1;m=max(m,c_)
          T.append(t);C.append(m)
        T.sort();print(f"  PAIR {'overs' if oo else 'both '} {z} {n:40} days {len(by):2} legs {100*sum(x[1] for x in X)/z/len(X):.1f} ALL HIT {100*st.mean(st.mean(x[1]==z for x in v) for v in by.values()):4.1f}% pays {st.mean(x[4] for x in X):4.1f}x back {bk():.2f} halves {bk(True):.2f} {bk(False):.2f} | $5 a day {T[400]:+.0f} bad {T[80]:+.0f} up {100*st.mean(t>0 for t in T):.0f}% cold {st.median(C):.0f}")
  for k,v in sorted(USED.items(),key=lambda x:-len(x[1])):
    if len(v)>=(60 if PART=='season' else 12) and not k[0] :print(f"  LEG {k[2]:28} move {k[3]:+} used {len(v):4} said {100*st.mean(x[1] for x in v):.0f} hit {100*st.mean(x[2] for x in v):.0f} back {st.mean(x[2]*x[3] for x in v):.2f}")
  sys.exit()
'''
exec(compile(S_.replace(a,NEW+a),'twoleg.py','exec'))
