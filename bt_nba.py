"""Three questions from the outside review (Dec 29, 2026, 12:09 PM), measures named before looking: 1 what a limit on slips per player costs and saves, 2 are the picks we choose as likely as we say, 3 how fast a pick loses its price. NBA. Saved games, totals only, changes nothing."""
import io,contextlib,collections,random,math,statistics as st
src=open('nbastudy.py').read();src=src[:src.index("UQ=lambda s,c=lambda r:1:")]
def R_(a,b):
  global src
  assert src.count(a)==1,a;src=src.replace(a,b)
R_("  return (st.median(o),len(o)) if o else (None,0)","  globals()['XO']=list(o);globals()['XE']=sum(l in N for b,N in B.items() if b!=skip)\n  return (st.median(o),len(o)) if o else (None,0)")
R_("E.append(dict(F,","E.append(dict(F,ol=XO,ex=XE,");R_("f,n=chance(P.get((k,mk),{}),l,mk)\n","f,n=chance(P.get((k,mk),{}),l,mk);xo=list(XO) if P.get((k,mk)) else [];xe=XE if P.get((k,mk)) else 0\n");R_("X.append(dict(feats(k,d,mk,l,fv,tot),","X.append(dict(feats(k,d,mk,l,fv,tot),ol=xo,ex=xe,")
with contextlib.redirect_stdout(io.StringIO()):exec(compile(src,'nbastudy','exec'))
rnd=random.Random(11);SMB={'bet99','tonybet','betonlineag','onexbet','stoiximan','superbet_ro'};BP={3:6.5/1.87**3,4:12/1.87**4,5:20/1.87**5};BV=1/.5373/1.87
v9=lambda r,s:(r['f'] if s=='o' else 1-r['f'])*r[s];ch=lambda s,r:r['f'] if s=='o' else 1-r['f'];Y=lambda s,r:r['y'] if s=='o' else 1-r['y']
def sc(s,r):k=1 if s=='o' else -1;return v9(r,s)+.037*k*(0 if not r['rk'] else (31-2*r['rk'])/29)+.04*k*((r['h'] if r['h'] is not None else .5)-.5)
okk=lambda L,r:all(x['p']!=r['p'] and x['g']!=r['g'] for _,x in L) and sum(x['mk']==r['mk'] for _,x in L)<2
def ci(G):
  z=[(sum(v),len(v)) for v in G.values() if v]
  b=sorted((lambda k:sum(a for a,_ in k)/sum(n for _,n in k))(rnd.choices(z,k=len(z))) for _ in range(500));return b[12],b[-13]
ORD=[(z,t) for t in range(3) for z in(3,4,5)]  # the 3, 4 and 5 leg main slips, then two shuffles of each: nine slips a night
def night(q,cap):
  tot=collections.Counter();us=collections.defaultdict(collections.Counter);O=[]
  for z,t in ORD:
    L=[]
    for s,r in sorted(q[:200],key=lambda a:-(sc(*a)-.03*us[z][a[1]['p']])):
      if tot[r['p']]<cap and okk(L,r):L.append((s,r))
      if len(L)==z:break
    if len(L)<z:continue
    for _,x in L:us[z][x['p']]+=1;tot[x['p']]+=1
    O.append((z,t,L))
  return O,tot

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

import json as _j
UM={k:sorted((ip(int(a)),v) for a,v in m.items() if v) for k,m in _j.load(open('udmap.json')).items()}
def sx(o,u,s):
  q=ip(o)/(ip(o)+ip(u));return 1.87 if abs(q-.5)<=.0225 else 1.87*min(UM[s],key=lambda z:abs(z[0]-ip(o if s=='o' else u)))[1]
A=[]
for r in X:
  z=r['seg'][-1];o,u=(z[4] if z[4] is not None else z[2]),(z[5] if z[5] is not None else z[3])
  if not r['f'] or r['n']<3 or o is None or u is None:continue
  for s in 'ou':A.append(dict(d=r['d'],g=r['g'],p=r['p'],mk=r['mk'],s=s,f=ch(s,r),x=sx(o,u,s),y=Y(s,r)))
run("NBA Underdog's month",A)
E_=[dict(d=r['d'],g=r['g'],p=r['p'],mk=r['mk'],s=s,b=r['b'],f=ch(s,r),x=r[s],y=Y(s,r)) for r in E if r['b'] in SMB and r['n']>=3 for s in 'ou' if r[s]]
bands('NBA season',E_)
