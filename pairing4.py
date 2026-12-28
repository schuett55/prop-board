"""Pair it all together: every line and prop, each at its best number, learned from earlier days only. His ask, Dec 28, 2026. Moved prices are a guess at the cut seen on his phone. Totals only. python pairing.py season|month"""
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
  def mv(r,n):  # the same pick n steps easier (below 0 harder)
    if not n:return r['f'],r['dec'],r['y']
    if fixed(r) or r['l'] is None:return None
    s=step(r['mk'])*n*(1 if OV(r) else -1);nl=r['l']-s;g=gain(r['mk'],r['l'],s)
    if g is None or nl<=0:return None
    f=r['f']+(g if OV(r) else -g)
    if not .15<f<.9:return None
    return f,(.865 if r['mk'] in HARD else .92)/f,int((real(r)>nl)==OV(r))
  def kind(r):
    if r['ru']:return 'tough run'+r['s']
    if r['cu'] or r['cold']:return 'cold rec'+r['s'] if OV(r) or r['cu'] else 'cold2'+r['s']
    if OV(r):
      if r['tp'] or r['few']:return 'trap'
      if r['mk']=='player_receptions':return 'catches '+('low' if r['l']<=2.5 else 'star' if r['l']>=5.5 else 'mid')+'o'
      if r['sml']:return 'small yards o'
      if r['hi']:return 'long price o'
    return r['mk'].replace('player_','')+' '+r['s']
  if PART=='season':print('  PAIR season part: see month');sys.exit()
  def bets(q):  # one entry per bet, middle price and chance over the books on its usual number
    G=collections.defaultdict(list);o=[]
    for r in q:G[r['d'],r['g'],r['p'],r['mk'],r['s']].append(r)
    for v in G.values():
      r=dict(v[len(v)//2]);z=[x for x in v if x['l']==r['l']];r['f']=st.median(x['f'] for x in z);r['dec']=st.median(x['dec'] for x in z);r['raw']=r['f']*r['dec'];o.append(r)
    return o
  A_=bets(Q0);B_=bets(Q);dd=sorted({(r['d'],r['g']) for r in A_});M0=dd[len(dd)//2][0]
  print('  PAIR bets: season',len(A_),'month',len(B_))
  import itertools,math
  RU_=('player_rush_yds','player_rush_attempts','player_rush_longest')
  def what(r):  # the right kinds and how much better than the books' chance they ran, HALF of it used
    if not OV(r):
      if r['mk'] in RU_ and (r['rk'] or 0)>=29:return 'R4',.065
      if r['ru']:return 'R8',.045
      if r['mk'] in RU_ and r['pos']=='QB':return 'QBr',.04
      if r['cu']:return 'cold',.04
      return None
    if r['ru'] or r['cold'] or r['tp'] or r['few'] or r['sml'] or r['hi']:return None
    if r['mk']=='player_pass_yds':return 'pass',.03
    if r['mk'] in('player_kicking_points','player_field_goals_made'):return 'kick',.025
    if r['mk']=='player_receptions' and r['l']<=2.5:return 'lowc',.025
    return None
  def opts(r,mv_,nob=0):
    w=what(r)
    if not w:return []
    o=[]
    for n in mv_:
      if n and w[0] in('pass','kick'):continue
      z=mv(r,n)
      if z and z[0]>.35:o.append((min(.95,z[0]+(0 if nob else w[1])),z[1],z[2],n,w[0],r['g'],r['p'],r['d']))
    return o
  def pick(q,T,mv_,oo=0,only=None,mx=4,obj='chance',nob=0,cap=16):
    B=[o for o in (opts(r,mv_,nob) for r in q if (OV(r) or not oo) and (only is None or (what(r) or ' ')[0] in only)) if o]
    B.sort(key=lambda o:-max(x[0]*x[1] for x in o));P=[];seen=set()
    for o in B:
      if o[0][6] in seen:continue
      seen.add(o[0][6]);P.append(o)
      if len(P)>=cap:break
    best_=None
    for z in range(2,mx+1):
      for c in itertools.combinations(P,z):
        if len({o[0][5] for o in c})<z:continue
        for L in itertools.product(*c):
          pay=math.prod(x[1] for x in L)
          if pay<T or pay>T*1.6:continue
          p=math.prod(x[0] for x in L);v=p if obj=='chance' else p*pay
          if best_ is None or v>best_[0]:best_=(v,p,pay,int(all(x[2] for x in L)),L)
    return best_
  BD={'season':collections.defaultdict(list),'month':collections.defaultdict(list)}
  for r in A_:BD['season'][r['d']].append(r)
  for r in B_:BD['month'][r['d']].append(r)
  R4_=('R4','R8','QBr','cold')
  VV=[('right ones, any number',dict(mv_=(0,1,2))),('right ones, regular numbers only',dict(mv_=(0,))),('right ones, any number, no boost counted',dict(mv_=(0,1,2),nob=1)),('right ones, best value',dict(mv_=(0,1,2),obj='value')),('rushing and cold unders only',dict(mv_=(0,1,2),only=R4_)),('tough 4 and pass yards only',dict(mv_=(0,1,2),only=('R4','pass'))),('up to 3 legs',dict(mv_=(0,1,2),mx=3)),('OVERS: pass, kick, low catches',dict(mv_=(0,1),oo=1))]
  for T in(2.5,3.5,5,8):
    for n,a in VV:
      for nm in('season','month'):
        O=[(d,)+x[1:] for d,q in sorted(BD[nm].items()) for x in [pick(q,T,**a)] if x]
        if len(O)<6:print(f"  PAIR TARGET {T}x {n:42} {nm:6} few days ({len(O)})");continue
        m_=sorted(x[0] for x in O)[len(O)//2];b=lambda v:st.mean(x[3]*x[2] for x in v) if v else 0;c_=m=0
        for x in O:c_=0 if x[3] else c_+1;m=max(m,c_)
        lg=[y for x in O for y in x[4]];kc=collections.Counter(y[4] for y in lg)
        print(f"  PAIR TARGET {T}x {n:42} {nm:6} days {len(O):2} won {sum(x[3] for x in O):2} ({100*st.mean(x[3] for x in O):.0f}%, expected {100*st.mean(x[1] for x in O):.0f}) pays {st.mean(x[2] for x in O):.1f}x back {b(O):.2f} ({b([x for x in O if x[0]<m_]):.2f} {b([x for x in O if x[0]>=m_]):.2f}) | $5 a day {5*sum(x[3]*x[2]-1 for x in O):+.0f}, longest cold {m} | legs a slip {len(lg)/len(O):.1f}, leg hit {100*st.mean(y[2] for y in lg):.0f} | {dict(kc)}")
  # luck check: any combination of the right ones that reaches the target, not just the top one
  for nm in('season','month'):
    H=collections.defaultdict(lambda:collections.defaultdict(list))
    for d,q in BD[nm].items():
      for r in q:
        for o in opts(r,(0,1,2)):H[o[4],o[3]][d].append((o[0],o[1],o[2]))
    for k,v in sorted(H.items()):
      a=[x for z in v.values() for x in z];print(f"  LEG {nm:6} {k[0]:5} easier {k[1]} | {len(a):4} hit {100*st.mean(x[2] for x in a):.0f} pays {st.mean(x[1] for x in a):.2f} back {st.mean(x[1]*x[2] for x in a):.2f} | a day {len(a)/len(v):.1f} on {len(v)} days")
  sys.exit()
'''
exec(compile(S_.replace(a,NEW+a),'twoleg.py','exec'))
