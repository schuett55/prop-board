"""Every Picks box, as it is now and with alt numbers aimed at a payout band. Real ladders (yards end in 9.5, catches by one), price .93 / fair (checked on his phone, Dec 28, 2026), .865 on kicks. Totals only. python pairing5.py season|month"""
import os
S_=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'twoleg.py')).read()
a='''  VER=[('now',{})''';assert S_.count(a)==1
NEW='''  import itertools,math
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
  def ladder(r):  # the easier numbers the app offers, closest first
    m,l=r['mk'],r['l'];up=not OV(r)
    if m in('player_rush_yds','player_reception_yds'):L=[24.5]+[x+.5 for x in range(29,300,10)]
    elif m=='player_pass_yds':L=[x-.5 for x in range(100,400,25)]
    elif m=='player_receptions':L=[x+.5 for x in range(0,15)]
    elif m=='player_kicking_points':L=[x+.5 for x in range(1,14)]
    else:return []
    return sorted((x for x in L if (x>l if up else x<l)),key=lambda x:abs(x-l))[:3]
  def opts(r):
    o=[(r['f'],r['dec'],r['y'],0)]
    if r['mk']=='player_pass_yds' or '@' in r['mk']:pass
    for i,n in enumerate(ladder(r)):
      g=gain(r['mk'],r['l'],r['l']-n)
      if g is None:continue
      f=r['f']+(g if OV(r) else -g)
      if f<=r['f']+.02 or f>.9:continue
      o.append((f,(.865 if 'kick' in r['mk'] else .93)/f,int((real(r)>n)==OV(r)),i+1))
    return o
  def aim(L,lo,hi,who=None):
    b=None
    for c in itertools.product(*[opts(r) if who is None or who(r) else [(r['f'],r['dec'],r['y'],0)] for r in L]):
      pay=math.prod(x[1] for x in c)
      if not lo<=pay<=hi:continue
      p=math.prod(x[0] for x in c)
      if b is None or p>b[0]:b=(p,pay,int(all(x[2] for x in c)),sum(x[3]>0 for x in c))
    return b
  mod=lambda r:not OV(r)
  print('  PAIR',tag,'days',len({k[0] for k in D}))
  def show(n,rows):  # rows: (day, won, pays, legs moved)
    by=collections.defaultdict(list);[by[x[0]].append(x) for x in rows]
    if len(by)<8:return print(f"  PAIR {n:58} few days ({len(by)})")
    mean=lambda f,t=None:st.mean(st.mean(f(x) for x in v) for d,v in by.items() if t is None or (d<MID)==t)
    R=random.Random(2);cold=[];mo=[]
    for _ in range(500):
      c=m=0;t=0
      for d in sorted(by):x=R.choice(by[d]);c=0 if x[1] else c+1;m=max(m,c);t+=5*(x[1]*x[2]-1)
      cold.append(m);mo.append(t)
    print(f"  PAIR {n:58} days {len(by):2} won {100*mean(lambda x:x[1]):4.1f}% pays {st.mean(x[2] for x in rows):4.1f}x back {mean(lambda x:x[1]*x[2]):.2f} ({mean(lambda x:x[1]*x[2],True):.2f} {mean(lambda x:x[1]*x[2],False):.2f}) | $5 a day {st.median(mo):+.0f} cold {st.median(cold):.0f} moved {st.mean(x[3] for x in rows):.1f}")
  reg=lambda L:(int(all(r['y'] for r in L)),math.prod(r['dec'] for r in L),0)
  for oo in(0,1):
    nm='OVERS ONLY' if oo else 'OVERS+UNDERS'
    B={z:[(k[0],L) for k,q in D.items() for L in build(q,z,oo,top=1)] for z in(2,3,4,5)}
    for z in(2,3,4,5):
      show(f"{nm} {z} legs, now",[(d,)+reg(L) for d,L in B[z]])
      for lo,hi in((3,5),(5,8),(7,11)):
        if z==2 and lo>3 or z==5 and lo<5:continue
        for w,fn in((None,'any leg'),(mod,'unders only')) if not oo else ((None,'any leg'),):
          o=[]
          for d,L in B[z]:
            x=aim(L,lo,hi,w)
            if x:o.append((d,x[2],x[1],x[3]))
          show(f"{nm} {z} legs, aim {lo} to {hi}x, {fn}",o)
  for z in(3,4,5):
    H=[(k[0],L) for k,q in D.items() for L in hot(q,z,5)];show(f"PRICE + HOT {z} legs, now",[(d,)+reg(L) for d,L in H]);show(f"PRICE + HOT {z} legs, aim 5 to 8x",[(d,x[2],x[1],x[3]) for d,L in H for x in[aim(L,5,8)] if x])
  # which single picks are worth moving, on the real ladder
  seen={};K=collections.defaultdict(list)
  for r in Q:seen.setdefault((r['d'],r['g'],r['p'],r['mk'],r['s']),r)
  for r in seen.values():
    kd=('under, '+('tough run' if r['ru'] else 'cold receiving') if not OV(r) and (r['ru'] or r['cu']) else 'other under' if not OV(r) else 'flagged over' if r['ru'] or r['cold'] or r['tp'] or r['few'] or r['sml'] or r['hi'] else 'over, good price' if r['raw']>=.95 else 'over, other')
    for f,dc,y,i in opts(r):K[r['mk'][7:],kd,i].append((f,dc,y))
  for k,v in sorted(K.items()):
    if len(v)>=60 and k[0] in('rush_yds','reception_yds','receptions','pass_yds','kicking_points'):print(f"  LEG {k[0]:15} {k[1]:24} step {k[2]} | {len(v):4} said {100*st.mean(x[0] for x in v):.0f} hit {100*st.mean(x[2] for x in v):.0f} pays {st.mean(x[1] for x in v):.2f} back {st.mean(x[1]*x[2] for x in v):.2f}")
  sys.exit()
'''
exec(compile(S_.replace(a,NEW+a),'twoleg.py','exec'))
