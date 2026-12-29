"""Read only audit (his ask, Dec 29, 2026): what moved() and the fixed cuts do to the chance and to worth, against sportsbooks that price both sides on the exact number. Totals only. python priceaudit.py nfl|nba"""
import os,sys,json,re,math,random,collections,statistics as st
SP_=sys.argv[1];HERE=os.path.dirname(os.path.abspath(__file__));W='work_audit';os.makedirs(W+'/cache',exist_ok=True)
sys.argv=['engine.py',W];exec(compile(open(HERE+'/engine.py').read().split('# --- what is needed')[0],'engine.py','exec'));nba_periods=lambda b:None
from common import BOOKS,api,LEFT
OUR=set(BOOKS.split(','))-{'underdog'};rnd=random.Random(3)
if SP_=='nba':TM=load_nba();TM.update({'Clippers':TM.get('Clippers','LAC')});import nbapast;C=nbapast.load('close')
else:TM=load_nfl();import past;C=past.load()['g']
def pidof(p,A,H):
  w=WHO.get(('nba',key(p))) if SP_=='nba' else WHO.get(('nfl',key(p),A)) or WHO.get(('nfl',key(p),H));return w[0] if w and w[2] in(A,H) else None
bb=lambda v:sorted(v)
def boot(X,fn,n=300):  # X: {game:[...]}
  g=list(X.values());b=sorted(fn([x for q in rnd.choices(g,k=len(g)) for x in q]) for _ in range(n));return b[int(.025*n)],b[int(.975*n)]
G=[]
for gid,g in C.items():
  if not g.get('r'):continue
  t0=pd.Timestamp(g['t']);d=t0.tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')]
  two=collections.defaultdict(lambda:collections.defaultdict(dict));one=collections.defaultdict(lambda:collections.defaultdict(dict));td=collections.defaultdict(dict)
  for b,mk,p,pt,o,u in g['r']:
    if b not in OUR:continue
    if mk=='player_anytime_td':
      if o is not None and u is None:td[key(p)][b]=ip(o)
      continue
    if mk in('spreads','totals') or 'td' in mk and 'pass' not in mk or pt is None or not pt%1:continue
    if mk.endswith('+'):
      if o is not None:one[key(p),mk[:-1]][pt][b]=ip(o)
    elif o is not None and u is not None and 1<=ip(o)+ip(u)<1.2:two[key(p),mk][pt][b]=ip(o)/(ip(o)+ip(u))
  G.append((gid,d,A,H,two,one,td))
print('LKN',SP_,'games',len(G))
def result(k,mk,d,A,H):
  i=pidof(k,A,H)
  if not i or d not in PLAY.get((SP_,i),{}):return None
  if mk.partition('@')[0] not in LAB[SP_]:return None
  return STAT.get((SP_,mk,i),{}).get(d,0)
# 1. moved() against books that are on the number
D_=collections.defaultdict(list);BYM=collections.defaultdict(list);OUTS=collections.defaultdict(lambda:collections.defaultdict(list))
for gid,d,A,H,two,one,td in G:
  for (p,mk),N in two.items():
    if '@' in mk:continue
    for pt,v in N.items():
      if len(v)<3:continue
      oth={l:{b:q for b,q in w.items() if b not in v} for l,w in N.items() if l!=pt};M=moved(SP_,mk,pt,oth,set(v))
      if not M:continue
      a=st.median(v.values());m=st.median(M.values());z=st.median([*v.values(),*M.values()]);near=min(abs(l-pt) for l,w in oth.items() if any(b in M for b in w));D_[gid].append((m-a,z-a,near,len(M),mk,a));BYM[mk].append((m-a,z-a))
    # the way the app meets it: a book's own main number, judged by the others
    for b in('fanduel','draftkings','betmgm','betrivers'):
      L=[(abs(v[b]-.5),l) for l,v in N.items() if b in v]
      if not L:continue
      pt=min(L)[1];ex={x:q for x,q in N[pt].items() if x!=b};oth={l:{x:q for x,q in w.items() if x!=b and x not in ex} for l,w in N.items() if l!=pt};M=moved(SP_,mk,pt,oth,set(ex));y=result(p,mk,d,A,H)
      if y is None or y==pt:continue
      if len(ex)>=3 and not M:kd='exact only'
      elif len(ex)>=3:kd='3+ exact, moved books added'
      elif len(ex)+len(M)>=3:kd='only 3+ because of moved books'
      else:continue
      OUTS[kd][gid].append((st.median([*ex.values(),*M.values()]),int(y>pt),(p,mk,pt)))
X=[x for v in D_.values() for x in v]
if X:
  print(f"LKN 1 moved books next to 3+ exact books: lines {len(X)}, moved chance minus exact: average {100*st.mean(x[0] for x in X):+.2f} points, usual miss {100*st.mean(abs(x[0]) for x in X):.2f}, 9 in 10 within {100*bb([abs(x[0]) for x in X])[int(.9*len(X))]:.1f} | chance the app would show, minus exact only: average {100*st.mean(x[1] for x in X):+.2f}, usual miss {100*st.mean(abs(x[1]) for x in X):.2f}, 9 in 10 within {100*bb([abs(x[1]) for x in X])[int(.9*len(X))]:.1f}, moves worth by {st.mean(abs(x[1])/x[5] for x in X):.3f} usually, by .02+ on {100*st.mean(abs(x[1])/x[5]>=.02 for x in X):.0f}%")
  for n,c in(('one step off (1)',lambda x:x[2]<=1),('2 to 4 off',lambda x:1<x[2]<=4),('5+ off',lambda x:x[2]>4)):
    q=[x for x in X if c(x)]
    if len(q)>=30:print(f"LKN   {n}: {len(q)} lines, moved books miss by {100*st.mean(abs(x[0]) for x in q):.2f}, lean {100*st.mean(x[0] for x in q):+.2f}")
  print('LKN   lean by bet, points (lines):',{m.replace('player_',''):(round(100*st.mean(a for a,_ in v),2),len(v)) for m,v in sorted(BYM.items(),key=lambda z:-len(z[1])) if len(v)>=30})
for kd,V in OUTS.items():
  U={}
  for g,v in V.items():
    for f_,y,k in v:U.setdefault((g,)+k,[]).append((f_,y))
  q=collections.defaultdict(list);[q[k[0]].append((st.mean(a for a,_ in v),v[0][1])) for k,v in U.items()];al=[x for v in q.values() for x in v];lo,hi=boot(q,lambda z:100*st.mean(y-f_ for f_,y in z))
  print(f"LKN   {kd}: lines {len(al)}, over said {100*st.mean(f_ for f_,_ in al):.1f} hit {100*st.mean(y for _,y in al):.1f}, off by [{lo:+.1f} {hi:+.1f}], miss score {st.mean((f_-y)**2 for f_,y in al):.4f}")
# 2. one way "2+" prices
for nm_,early in(('full game',0),('1st quarter and half',1)):
  P=collections.defaultdict(list);Q=[]
  for gid,d,A,H,two,one,td in G:
    for (p,mk),N in one.items():
      if ('@' in mk)!=bool(early):continue
      for pt,v in N.items():
        ex=two.get((p,mk),{}).get(pt,{})
        for b,raw in v.items():
          o_=[q for x,q in ex.items() if x!=b];cut=ONEWAY(b)
          if len(o_)>=(2 if not early else 1):
            f_=st.median(o_);P[b].append((f_/raw,raw*cut-f_,raw));Q.append((f_/raw,raw*cut-f_,raw,b))
  if len(Q)<20:print('LKN 2 one way,',nm_,'too few',len(Q));continue
  print(f"LKN 2 one way prices, {nm_}: pairs {len(Q)}, right cut {st.median(q[0] for q in Q):.3f}, app's number minus exact {100*st.mean(q[1] for q in Q):+.2f} points, usual miss {100*st.mean(abs(q[1]) for q in Q):.2f}");print('LKN   by book, right cut (pairs):',{b:(round(st.median(a for a,_,_ in v),3),len(v)) for b,v in sorted(P.items(),key=lambda z:-len(z[1])) if len(v)>=15})
  for lo,hi in((0,.3),(.3,.45),(.45,.6),(.6,.75),(.75,1)):
    q=[x for x in Q if lo<=x[2]<hi]
    if len(q)>=15:print(f"LKN   raw price {100*lo:.0f} to {100*hi:.0f}%: {len(q)}, right cut {st.median(x[0] for x in q):.3f}, app off by {100*st.mean(x[1] for x in q):+.2f}")
# 3. touchdowns
if SP_=='nfl':
  T=collections.defaultdict(list)
  for gid,d,A,H,two,one,td in G:
    for p,v in td.items():
      if len(v)<3:continue
      y=result(p,'player_anytime_td',d,A,H)
      if y is not None:T[gid].append((st.median(v.values()),int(y>0)))
  al=[x for v in T.values() for x in v]
  for lo,hi in((0,1),(.1,.25),(.25,.4),(.4,.55),(.55,.8)):
    q={g:[x for x in v if lo<=x[0]<hi] for g,v in T.items()};z=[x for v in q.values() for x in v]
    if len(z)>=60:a,b=boot({g:v for g,v in q.items() if v},lambda s:sum(y for _,y in s)/sum(r for r,_ in s));print(f"LKN 3 touchdown yes price {100*lo:.0f} to {100*hi:.0f}%: {len(z)}, raw {100*st.mean(r for r,_ in z):.1f}, app says {95*st.mean(r for r,_ in z):.1f}, scored {100*st.mean(y for _,y in z):.1f}, right cut {sum(y for _,y in z)/sum(r for r,_ in z):.3f} [{a:.3f} {b:.3f}]")
# 4. team bets and tonight's board, one request each
sport={'nba':'basketball_nba','nfl':'football_nfl'}[SP_];now=pd.Timestamp.now(tz='UTC');R=[]
for g in api(f'/sports/{sport}/odds',ok404=True,markets='h2h,spreads,totals',bookmakers=BOOKS+',underdog_predict') or []:
  if pd.Timestamp(g['commence_time'])<now:continue
  B=collections.defaultdict(dict);U={}
  for b in g['bookmakers']:
    for m in b['markets']:
      if m.get('period') or m.get('suspended_at') or len(m['outcomes'])!=2 or m.get('team'):continue
      a,z=m['outcomes'];ua,uz=ip(a['price']),ip(z['price'])
      for o,q,w in((a,ua,uz),(z,uz,ua)):
        k=(m['key'],o['name'],o.get('point'))
        if b['key']=='underdog_predict':U[k]=1/q
        elif b['key']!='underdog' and 1<=q+w<1.2:B[k][b['key']]=q/(q+w)
  R+=[(k[0],st.median(B[k].values()),x) for k,x in U.items() if len(B[k])>=3]
print('LKN 4 team bets: the app scores every one of them the same,',round(GPAY/BE*GCUT,3),'whatever the chance is')
for m in('h2h','spreads','totals'):
  q=[(f_,x) for k,f_,x in R if k==m]
  if q:w=[f_*x/(BE*1.861) for f_,x in q];print(f"LKN   {m} at Underdog's real single price now: {len(q)}, back per $1 {st.mean(f_*x for f_,x in q):.3f}, app's guess .957, from {min(f_*x for f_,x in q):.2f} to {max(f_*x for f_,x in q):.2f}")
MKS=','.join(m for m in LAB[SP_] if '@' not in m and m not in TEAM and 'td' not in m);Z=[]
for g in api(f'/sports/{sport}/odds',ok404=True,markets=MKS,bookmakers=BOOKS) or []:
  if pd.Timestamp(g['commence_time'])<now:continue
  B=collections.defaultdict(lambda:collections.defaultdict(dict));U={}
  for b in g['bookmakers']:
    for m in b['markets']:
      if m.get('period') or m.get('suspended_at'):continue
      x=collections.defaultdict(dict)
      for o in m['outcomes']:
        if o['name'] in('Over','Under') and o.get('point') is not None:x[key(o['description']),o['point']][o['name']]=o
      for (p,pt),v in x.items():
        if b['key']=='underdog':U[p,m['key'],pt]=v
        elif len(v)==2 and 1<=ip(v['Over']['price'])+ip(v['Under']['price'])<1.2:B[p,m['key']][pt][b['key']]=ip(v['Over']['price'])/(ip(v['Over']['price'])+ip(v['Under']['price']))
  for (p,mk,pt),v in U.items():
    ex=dict(B[p,mk].get(pt,{}));M=moved(SP_,mk,pt,B[p,mk],ex)
    if len(ex)+len(M)<3:continue
    f_=st.median([*ex.values(),*M.values()]);um=(v.get('Under') or {}).get('payout_multiplier');e=st.median(ex.values()) if ex else None
    Z.append((len(ex),len(M),(1-f_)*um/BE if um else None,(1-e)*um/BE if um and e is not None else None))
if Z:
  print(f"LKN 5 board now: usable lines {len(Z)}, 3+ on the exact number {sum(z[0]>=3 for z in Z)}, only usable because of moved books {sum(z[0]<3 for z in Z)} (none on the number {sum(z[0]==0 for z in Z)}), with any moved book {sum(z[1]>0 for z in Z)}");u=[z for z in Z if z[2] and z[2]>=.97];print(f"LKN   unders worth .97+ {len(u)}: 3+ exact {sum(z[0]>=3 for z in u)}, need moved books {sum(z[0]<3 for z in u)}, would still be .97+ on exact books alone {sum(bool(z[3]) and z[3]>=.97 for z in u)}")
print('LKN requests left',LEFT[0])
