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
  tc={}
  for m in {r['mk'] for r in A_}:
    v=sorted(r['l'] for r in A_ if r['mk']==m and r['l'] is not None)
    if v:tc[m]=(v[len(v)//3],v[2*len(v)//3])
  hh=lambda r:r['hh'];CO=[('any',lambda r:1),('vs top 4 D',lambda r:(r['rk'] or 0)>=29),('vs top 8 D',lambda r:(r['rk'] or 0)>=25),('vs bottom 8 D',lambda r:0<(r['rk'] or 0)<=8),('over in 3 or less of 10',lambda r:hh(r) is not None and hh(r)<=.3),('5 or less',lambda r:hh(r) is not None and hh(r)<=.5),('6 or more',lambda r:hh(r) is not None and hh(r)>=.6),('low line',lambda r:r['mk'] in tc and r['l']<=tc[r['mk']][0]),('high line',lambda r:r['mk'] in tc and r['l']>=tc[r['mk']][1]),('books like it (.97+)',lambda r:r['raw']>=.97),('6+ books',lambda r:r['n']>=6),('RB',lambda r:r['pos']=='RB'),('WR',lambda r:r['pos']=='WR'),('TE',lambda r:r['pos']=='TE'),('QB',lambda r:r['pos']=='QB')]
  CB=[(a,) for a in CO]+[(a,b) for i,a in enumerate(CO[1:]) for b in CO[i+2:]]
  def rows(q,sim=None):
    o=collections.defaultdict(list)
    for r in q:
      u=None if sim is None else sim.random();ok=[c for c in CB if all(f(r) for _,f in c)]
      if r['mk'] in('player_rush_yds','player_rush_attempts','player_rush_longest'):mk=[r['mk'][7:],'any rushing']
      elif r['mk'] in('player_receptions','player_reception_yds','player_reception_longest'):mk=[r['mk'][7:],'any catching']
      else:mk=[r['mk'][7:]]
      for n in(0,1,2):
        z=mv(r,n)
        if not z:continue
        y=z[2] if u is None else int(u<z[0] if r['s']=='o' else u>1-z[0])
        for c in ok:
          for m in mk:o[m,r['s'],' + '.join(x for x,_ in c),n].append((r['d'],z[0],z[1],y))
    return o
  bk=lambda v:sum(x[2]*x[3] for x in v)/len(v)
  def passes(a,b):
    o=[]
    for k,v in a.items():
      w=b.get(k,[])
      if len(v)<80 or len(w)<30:continue
      h1=[x for x in v if x[0]<M0];h2=[x for x in v if x[0]>=M0]
      if len(h1)<25 or len(h2)<25:continue
      if bk(v)>=1.04 and min(bk(h1),bk(h2),bk(w))>=1.0:o.append(k)
    return o
  a,b=rows(A_),rows(B_);P=passes(a,b);tot=sum(len(v)>=80 and len(b.get(k,[]))>=30 for k,v in a.items())
  lk=[]
  for i in range(12):
    g=random.Random(i);lk.append(len(passes(rows(A_,g),rows(B_,g))))
  print('  PAIR looks',tot,'passed',len(P),'| by luck',sorted(lk))
  for k in sorted(P,key=lambda k:-(sum(x[3]-x[1] for x in a[k])/len(a[k])**.5))[:70]:
    v,w=a[k],b[k];f=lambda v:f"{len(v)} said {100*st.mean(x[1] for x in v):.0f} hit {100*st.mean(x[3] for x in v):.0f} pays {st.mean(x[2] for x in v):.2f} back {bk(v):.2f}"
    print(f"  LEG {k[0]:20} {'over ' if k[1]=='o' else 'under'} {k[2]:42} easier {k[3]} | season {f(v)} ({bk([x for x in v if x[0]<M0]):.2f} {bk([x for x in v if x[0]>=M0]):.2f}) | month {f(w)}")
  # templates: kinds paired from different games, every combination that day
  isU=lambda r:not OV(r) and (r['ru'] or r['cu']);gd=lambda r:OV(r) and not r['ru'] and not r['cold'] and not r['tp'] and not r['few'] and not r['sml'] and not r['hi'] and r['raw']>=.95
  KI={'U2':(isU,2),'R2':(lambda r:not OV(r) and r['ru'],2),'R4':(lambda r:not OV(r) and r['ru'] and r['rk']>=29,2),'C2':(lambda r:not OV(r) and r['cu'],2),'P':(lambda r:r['mk']=='player_pass_yds' and OV(r),0),'K':(lambda r:r['mk'] in('player_kicking_points','player_field_goals_made') and OV(r),0),'L1':(lambda r:r['mk']=='player_receptions' and OV(r) and r['l']<=2.5,1),'O':(gd,0),'S':(lambda r:r['mk']=='player_receptions' and not OV(r) and r['l']>=5.5,1)}
  import itertools
  for nm,q in(('season',A_),('month',B_)):
    D2={k:collections.defaultdict(list) for k in KI}
    for r in q:
      for k,(c,n) in KI.items():
        if c(r):
          z=mv(r,n)
          if z:D2[k][r['d']].append((r['g'],z[1],z[2]))
    for T_ in('U2 U2','U2 P','U2 K','U2 O','U2 L1','U2 S','P K','P P','K K','R4 R4','U2 U2 U2','U2 U2 P','U2 U2 K','U2 U2 O','U2 P K','U2 P O','U2 K O','U2 O O','P K O','O O O','U2 U2 P K','U2 U2 U2 P','U2 U2 K O','U2 U2 P O','U2 U2 O O','U2 P K O'):
      ks=T_.split();o=[]
      for d in sorted(set().union(*[set(D2[k]) for k in ks])):
        L_=[D2[k].get(d,[]) for k in ks]
        if not all(L_):continue
        rg=random.Random(1);c=[]
        for _ in range(3000):
          s=[rg.choice(x) for x in L_]
          if len({x[0] for x in s})==len(s):
            p=h=1
            for x in s:p*=x[1];h*=x[2]
            c.append((h,p))
          if len(c)>=600:break
        if len(c)>20:o.append((d,st.mean(x[0] for x in c),st.mean(x[1] for x in c),st.mean(x[0]*x[1] for x in c)))
      if len(o)<5:continue
      m_=sorted(x[0] for x in o)[len(o)//2];hv=[st.mean(x[3] for x in o if (x[0]<m_)==t) for t in(True,False)]
      print(f"  PAIR MIX {nm:6} {T_:12} days {len(o):2} all hit {100*st.mean(x[1] for x in o):.0f}% pays {st.mean(x[2] for x in o):.1f}x back {st.mean(x[3] for x in o):.2f} ({hv[0]:.2f} {hv[1]:.2f})")
  sys.exit()
'''
exec(compile(S_.replace(a,NEW+a),'twoleg.py','exec'))
