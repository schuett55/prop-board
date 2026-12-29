"""Sportsbook alternate numbers in football 2026, saved closing lines only. Totals only."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):exec(open('study.py').read().split('R=[];TD=[]')[0])
"""Would a Hit chance / Payout builder be honest? Replays the sample's search on past nights. Named before looking: 1 are likely picks as likely as said, by band, 2 do the legs the search picks fall short of equal legs it left (selection bias), 3 slips: said against hit, at each target. Saved games only, totals only."""
import math,collections,random,statistics as st
RN=random.Random(8);PAY={3:6.5,4:12,5:20}
def rg(G):
  v=[(sum(x),len(x)) for x in G.values() if x];b=sorted((lambda k:sum(a for a,_ in k)/sum(n for _,n in k))(RN.choices(v,k=len(v))) for _ in range(500));return 100*b[12],100*b[487]
def gap(tag,q,mn=60):
  if len(q)<mn:return print('BT',tag,len(q),'too few')
  G=collections.defaultdict(list);[G[r['d']].append(r['y']-r['f']) for r in q];l,h=rg(G);print(f"BT {tag}: {len(q)}, {len(G)} days, said {100*st.mean(r['f'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f}, off by {100*st.mean(r['y']-r['f'] for r in q):+.1f} [{l:+.1f} {h:+.1f}], back {st.mean(r['y']*r['x'] for r in q)*.5373*1.0/.5373*1.0:.2f}")
def uniq(R):
  o={}
  for r in R:o.setdefault((r['d'],r['g'],r['p'],r['mk'],r['s']),r)
  return list(o.values())
def bands(tag,R):
  U=uniq(R)
  for s,n in(('ou','all'),('o','overs'),('u','unders')):
    for a,b in((.45,.5),(.5,.55),(.55,.6),(.6,.65),(.65,.7),(.7,.75),(.75,.8),(.8,.95),(.65,.95)):gap(f'1 {tag} {n} {100*a:.0f} to {100*b:.0f}%',[r for r in U if r['s'] in s and a<=r['f']<b])
def search(P,z,by,j):  # one pick a game. by h: chance fixed, best payout. by p: payout fixed, best chance
  A=(lambda r:-math.log(r['f'])) if by=='h' else (lambda r:math.log(r['x']/1.87)+2);C=(lambda r:math.log(r['x']/1.87)) if by=='h' else (lambda r:math.log(r['f']));Q=.02;D=[{} for _ in range(z+1)];D[0][0]=(0,0,())
  G=collections.defaultdict(dict)
  for r in P:
    k=round(A(r)/Q);c=C(r)+(RN.random()*.06 if j else 0)
    if k not in G[r['g']] or c>G[r['g']][k][0]:G[r['g']][k]=(c,A(r),r)
  for g in G.values():
    for n in range(z,0,-1):
      for a,c,L in list(D[n-1].values()):
        for cc,aa,r in g.values():
          q=round((a+aa)/Q);w=c+cc
          if q not in D[n] or w>D[n][q][1]:D[n][q]=(a+aa,w,L+(r,))
  return [v[2] for v in D[z].values()]
f_=lambda L:math.prod(r['f'] for r in L);x_=lambda L:math.prod(r['x']/1.87 for r in L)
def replay(tag,R,overs):
  BY=collections.defaultdict(list);[BY[r['d'],r.get('b')].append(r) for r in R if .3<=r['f']<=.95 and (not overs or r['s']=='o')];BY={k:v for k,v in BY.items() if len({r['g'] for r in v})>=3}
  tag+=' overs only' if overs else ' both sides'
  for z in(3,4,5):
    for by,TT in(('h',(.1,.2,.3,.4)),('p',(3,5,7,10,15))):
      S={t:[] for t in TT}
      for (d,b),q in BY.items():
        for j in range(3):
          Z=search(q,z,by,j)
          for t in TT:
            v=min(Z,key=lambda L:abs(math.log((f_(L) if by=='h' else PAY[z]*x_(L))/t)),default=None)
            if v and abs(math.log((f_(v) if by=='h' else PAY[z]*x_(v))/t))<.06:S[t].append((d,v))
      for t,v in S.items():
        if len(v)<30:continue
        win=[all(r['y'] for r in L) for _,L in v];G=collections.defaultdict(list);[G[d].append(w-f_(L)) for (d,L),w in zip(v,win)];l,h=rg(G);LG=[r for _,L in v for r in L];p=[PAY[z]*x_(L) for _,L in v]
        print(f"BT 3 {tag}, {z} legs, {'chance' if by=='h' else 'payout'} {t}: {len(v)} slips {len(G)} days, said {100*st.mean(f_(L) for _,L in v):.1f} hit {100*st.mean(win):.1f} [{l:+.1f} {h:+.1f}], pays {st.mean(p):.2f}x, back said {st.mean(f_(L)*a for (_,L),a in zip(v,p)):.2f} real {st.mean(w*a for w,a in zip(win,p)):.2f} | legs said {100*st.mean(r['f'] for r in LG):.1f} hit {100*st.mean(r['y'] for r in LG):.1f}")
        if z==3:PK[tag]+=[(d,r) for d,L in v for r in L]
PK=collections.defaultdict(list)
def bias(R):
  for tag,v in PK.items():
    u=uniq([r for _,r in v]);ks={(r['d'],r['g'],r['p'],r['mk'],r['s']) for r in u};ov='overs only' in tag;o=[r for r in uniq(R) if (r['d'],r['g'],r['p'],r['mk'],r['s']) not in ks and (not ov or r['s']=='o')]
    for a,b in((.4,.5),(.5,.6),(.6,.95)):gap(f'2 {tag}, legs it picked, {100*a:.0f} to {100*b:.0f}%',[r for r in u if a<=r['f']<b]);gap(f'2 {tag}, legs it left, {100*a:.0f} to {100*b:.0f}%',[r for r in o if a<=r['f']<b])
def run(tag,R):
  global PK
  PK=collections.defaultdict(list);bands(tag,R);[replay(tag,R,o) for o in(0,1)];bias(R)
def small(tag,R):  # exact counts, however few
  U=uniq(R)
  for s,n in(('ou','all'),('o','overs'),('u','unders')):
    for a,b in((.6,.65),(.65,.7),(.7,.75),(.75,.8),(.8,.99)):
      q=[r for r in U if r['s'] in s and a<=r['f']<b]
      if not q:print('B4',tag,n,f'{100*a:.0f}-{100*b:.0f}: none');continue
      G=collections.defaultdict(list);[G[r['d']].append(r['y']-r['f']) for r in q];l,h=rg(G) if len(q)>=10 else (0,0);print(f"B4 {tag} {n} {100*a:.0f}-{100*b:.0f}: {sum(r['y'] for r in q)} of {len(q)} ({len({(r['d'],r['p']) for r in q})} players, {len(G)} days), said {100*st.mean(r['f'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f}, range on the miss [{l:+.1f} {h:+.1f}]")
def modes(tag,R):
  for ov in(0,1):
    BY=collections.defaultdict(list);[BY[r['d'],r.get('b')].append(r) for r in R if .3<=r['f']<=.95 and (not ov or r['s']=='o')];BY={k:v for k,v in BY.items() if len({r['g'] for r in v})>=3};T=collections.defaultdict(list)
    for (d,b),q in BY.items():
      for z in(3,4,5):
        for j in(0,1):
          H=search(q,z,'h',j);P=search(q,z,'p',j)
          for t in(.1,.15,.2,.25,.3,.35,.4,.5):
            v=min(H,key=lambda L:abs(math.log(f_(L)/t)),default=None)
            if v and abs(math.log(f_(v)/t))<.06:T['Hit chance',z].append((d,v))
          for t in(2.5,3,4,5,6.5,8,10,12):
            v=min(P,key=lambda L:abs(math.log(PAY[z]*x_(L)/t)),default=None)
            if v and abs(math.log(PAY[z]*x_(v)/t))<.06:T['Payout',z].append((d,v))
          w=sorted((r for r in q),key=lambda r:-r['f']*r['x']);L=[]
          for r in w:
            if len(L)<z and all(r['g']!=x['g'] for x in L):L.append(r)
          if len(L)==z and not j:T['Best price only',z].append((d,tuple(L)))
    nm=tag+(' overs only' if ov else ' both sides')
    for m in('Hit chance','Payout','Best price only'):
      al=[v for z in(3,4,5) for v in T[m,z]]
      if len(al)<40:print('B5',nm,m,'few',len(al));continue
      lg=uniq([r for _,L in al for r in L]);G=collections.defaultdict(list);[G[r['d']].append(r['y']-r['f']) for r in lg];l,h=rg(G);print(f"B5 {nm}, {m}: {len(lg)} different legs, {len(G)} days, said {100*st.mean(r['f'] for r in lg):.1f} hit {100*st.mean(r['y'] for r in lg):.1f}, off by {100*st.mean(r['y']-r['f'] for r in lg):+.1f} [{l:+.1f} {h:+.1f}]")
      for a,b in((.04,.08),(.08,.13),(.13,.18),(.18,.24),(.24,.32),(.32,.45),(.45,.7)):
        q=[(d,L) for z in(3,4,5) for d,L in T[m,z] if a<=f_(L)<b]
        if len({d for d,_ in q})<12:continue
        G=collections.defaultdict(list);[G[d].append(all(r['y'] for r in L)-f_(L)) for d,L in q];l,h=rg(G);w=[all(r['y'] for r in L) for _,L in q];p=[PAY[len(L)]*x_(L) for _,L in q];print(f"B5   {nm}, {m}, slip chance {100*a:.0f}-{100*b:.0f}: {len(q)} slips {len(G)} days, said {100*st.mean(f_(L) for _,L in q):.1f} hit {100*st.mean(w):.1f}, miss [{l:+.1f} {h:+.1f}] | back per $1 said {st.mean(f_(L)*a for (_,L),a in zip(q,p)):.2f} real {st.mean(x*a for x,a in zip(w,p)):.2f}")
    al=uniq([r for v in BY.values() for r in v]);G=collections.defaultdict(list);[G[r['d']].append(r['y']-r['f']) for r in al];l,h=rg(G);print(f"B5 {nm}, every leg it could choose from: {len(al)}, said {100*st.mean(r['f'] for r in al):.1f} hit {100*st.mean(r['y'] for r in al):.1f}, off by {100*st.mean(r['y']-r['f'] for r in al):+.1f} [{l:+.1f} {h:+.1f}]")
def alts(tag,ROW):  # any number 3+ (or 2) sportsbooks priced both ways, one number a prop a band, nearest its middle
  for mn,lab in((3,'3+ books'),(2,'2 books')):
    for a,b in((.6,.65),(.65,.7),(.7,.75),(.75,.8),(.8,.97)):
      o={}
      for d,p,mk,s,f,n,y in ROW:
        if a<=f<b and (n>=3 if mn==3 else n==2):
          k=(d,p,mk,s)
          if k not in o or abs(f-(a+b)/2)<abs(o[k]['f']-(a+b)/2):o[k]=dict(d=d,f=f,y=y,s=s,p=p)
      for s,nm in(('ou','all'),('o','overs'),('u','unders')):
        q=[r for r in o.values() if r['s'] in s]
        if len(q)<10:print('B6',tag,lab,nm,f'{100*a:.0f}-{100*b:.0f}: {len(q)}');continue
        G=collections.defaultdict(list);[G[r['d']].append(r['y']-r['f']) for r in q];l,h=rg(G);print(f"B6 {tag}, {lab}, {nm} {100*a:.0f}-{100*b:.0f}: {len(q)}, {len({(r['d'],r['p']) for r in q})} players, {len(G)} days, said {100*st.mean(r['f'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f}, off by {100*st.mean(r['y']-r['f'] for r in q):+.1f} [{l:+.1f} {h:+.1f}]")
def rows_of(P,d,look):
  o=[]
  for (k,mk),B_ in P.items():
    a=look(k,mk,d)
    if a is None:continue
    N=collections.defaultdict(list)
    for b,v in B_.items():
      for pt,z in v.items():N[pt].append(z if isinstance(z,float) else z[0])
    for pt,v in N.items():
      if a==pt or len(v)<2:continue
      f=st.median(v);o+=[(d,k,mk,'o',f,len(v),int(a>pt)),(d,k,mk,'u',1-f,len(v),int(a<pt))]
  return o

W_=[];SK={'underdog','kalshi','polymarket','polymarket_us','rebet','sportzino','fliff','thrillzz','onyx','prophetx','prizepicks','sleeper','dabble'}
for gid,g in S['g'].items():
  if not g['r']:continue
  d=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')];P=collections.defaultdict(lambda:collections.defaultdict(dict))
  for b,mk,p,pt,o,u in g['r']:
    if b in SK or mk.endswith('+') or '@' in mk or 'td' in mk or mk in('spreads','totals') or o is None or u is None or pt is None or not pt%1:continue
    a,z=ip(o),ip(u)
    if 1<=a+z<1.2:P[key(p),mk][GR.get(b,b)].setdefault(pt,a/(a+z))
  def look(k,mk,d):
    w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
    return None if not w or d not in PLAY.get(('nfl',w[0]),{}) else STAT.get(('nfl',mk,w[0]),{}).get(d,0)
  W_+=rows_of(P,d,look)
alts('NFL 2026 any number',W_)
