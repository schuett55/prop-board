"""How often can 4 and 5 leg slips win if the app leans to safer legs, and does the smaller payout eat it. Dec 28, 2026. Prints totals only. python winmore.py season|month"""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE_+'/check.py').read();assert SRC.count('def everything(tag):')==1
NEW='''
Q0=list(Q)  # the full season at closing prices, whichever part runs
def uniq(q):  # one entry per bet, averaged over the books that took a turn
  G=collections.defaultdict(list)
  for r in q:G[r['d'],r['g'],r['p'],r['mk']].append(r)
  return [(k[0],k[3],st.mean(r['f'] for r in v),st.mean(r['y'] for r in v)) for k,v in G.items()]
OT_BET=uniq([r for r in Q0 if OV(r)]);OT_BY=collections.defaultdict(list)
for d,m,f,y in OT_BET:OT_BY[d].append((m,f,y))
OT_DAYS=sorted(OT_BY)
def bias(K=200,K0=300,flat=0):  # day -> {market: how far overs run from the books' chance, from earlier days only}
  o={};s=collections.defaultdict(float);n=collections.Counter();S_=N_=0
  for d in OT_DAYS:
    b0=S_/(N_+K0);o[d]=(b0,{} if flat else {m:(s[m]+K*b0)/(n[m]+K) for m in n},N_)
    for m,f,y in OT_BY[d]:s[m]+=y-f;n[m]+=1;S_+=y-f;N_+=1
  o['end']=(S_/(N_+K0),{} if flat else {m:(s[m]+K*S_/(N_+K0))/(n[m]+K) for m in n},N_);return o
def at(o,d,m):
  k=[x for x in OT_DAYS if x<=d];z=o[k[-1]] if k and k[-1]==d else o['end'] if d>OT_DAYS[-1] else o[next((x for x in OT_DAYS if x>=d),'end')];return z[1].get(m.partition('@')[0],z[0]),z[2]
def adj(q,o,c=1):
  R=[]
  for r in q:
    b,n=at(o,r['d'],r['mk']);f=min(.97,max(.03,r['f']+c*(b if OV(r) else -b)));R.append(dict(r,f0=r['f'],f=f,raw=f*r['dec']))
  return R
def usual(r):  # his last 10 before that day
  c=(r['p'],r['mk'],r['d'])
  if c not in OT_UC:
    pl=PLAY.get(('nfl',r['p']),{});V=STAT.get(('nfl',r['mk'],r['p']),{});DS=[z for z in sorted(pl) if z<r['d']][-10:]
    ca=STAT.get(('nfl','player_rush_attempts',r['p']),{});OT_UC[c]=None if len(DS)<4 else (st.mean(V.get(z,0) for z in DS),st.mean(ca.get(z,0) for z in DS[-4:]),st.median(V.get(z,0) for z in DS))
  return OT_UC[c]
OT_UC={}

def everything(tag):
  o=bias()
  few=lambda r:OV(r) and r['mk']=='player_rush_yds' and usual(r) is not None and usual(r)[1]<3
  sml=lambda r:OV(r) and 'yds' in r['mk'] and not r['ea'] and r['l']<20
  for q in D.values():
    for r in q:r['few']=few(r);r['sml']=sml(r);r['tax']=at(o,r['d'],r['mk'])[0]*r['dec'];r['rnd']=random.random()
  def pool_(q,oo,off=(),mode='now'):
    P=[]
    for r in q:
      s=1 if OV(r) else -1
      if mode in('price','random','chance') and (OV(r) or not oo or mode=='price2'):pass
      if mode=='anyprice':ok_=OV(r) or not oo
      elif OV(r):ok_=not('trap' not in off and r['tp']) and not('few' not in off and r['few']) and not(oo and ('run' not in off and r['ru'] or 'cold' not in off and r['cold']))
      else:ok_=not oo and ('run' not in off and r['ru'] or 'cold' not in off and r['cu'])
      if not ok_:continue
      v=r['raw']
      if mode!='anyprice':
        if 'tough' not in off:v+=s*.037*min(0,ez(r))
        v-=.07*s if 'run' not in off and r['ru'] else .07*s if 'cold' not in off and (r['cu'] or r['cold'] and OV(r)) else 0
        if oo and 'tax' not in off:v+=r['tax']
      if mode=='random':v=1+r['rnd']
      if mode=='chance':v=1+r['f']
      if mode=='flip':v=2-v
      P.append(dict(r,v=v))
    P.sort(key=lambda r:-r['v']);A=P
    if mode!='anyprice':
      A=[r for r in P if 'hi' in off or not r['hi']]
    B=[r for r in A if 'sml' in off or mode=='anyprice' or not r['sml']]
    return B,A,P
  def make(q,z,oo,**a):
    B,A,P=pool_(q,oo,**a)
    if oo and z==5:B=A
    for X in(B,A,P):
      L=shuf(X,z)
      if L:return L
    return []
  def build(q,z,oo,w=0,fl=0,un=0,top=2,strict=0):
    P=[dict(r,v=r['v']+w*(r['f']-.5),sc=r['v']) for r in pool_(q,oo)[2]]
    if un and not oo:
      have={(r['p'],r['mk'],r['s']) for r in P};P+=[dict(r,v=r['raw']+w*(r['f']-.5),sc=r['raw']) for r in q if not OV(r) and r['raw']>=un and (r['p'],r['mk'],'u') not in have]
    P=[r for r in P if r['f']>=fl and r['sc']>=strict];P.sort(key=lambda r:-r['v']);A=[r for r in P if not r['hi']];B=[r for r in A if not r['sml']]
    if oo and z==5:B=A
    for X in((B,) if strict or fl else (B,A,P)):
      L=shuf(X,z)
      if L:return L[:top]
    return []
  VER=[('now',{})]+[(f'lean to safer, {w}',dict(w=w)) for w in(.25,.5,.75,1,1.5,2.5)]+[(f'every leg {int(100*a)}%+ chance',dict(fl=a)) for a in(.53,.55,.57)]+[(f'every leg {int(100*a)}%+ and lean .5',dict(fl=a,w=.5)) for a in(.53,.55)]+[('good price unders too, .97+',dict(un=.97)),('unders .97+, lean .5',dict(un=.97,w=.5)),('unders .97+, lean 1',dict(un=.97,w=1)),('every leg scores .93+',dict(strict=.93)),('scores .93+, lean .5',dict(strict=.93,w=.5)),('scores .93+, lean 1',dict(strict=.93,w=1)),('scores .95+, lean .5',dict(strict=.95,w=.5)),('scores .93+, unders .97+, lean 1',dict(strict=.93,w=1,un=.97))]
  for oo in(0,1):
    for z in(3,4,5):
      base={k:build(q,z,oo) for k,q in D.items()}
      for n,a in VER:
        if oo and 'un' in a:continue
        X=[];B0=[];days=set()
        for k,q in D.items():
          Ls=build(q,z,oo,**a);X+=[(k[0],)+grade(L,z)+(st.mean(r['f'] for r in L),) for L in Ls]
          if Ls:B0+=[(k[0],)+grade(L,z) for L in base[k][:len(Ls)]]
          if Ls:days.add(k[0])
        if len(X)<20:print(f"  WIN {'overs' if oo else 'both '} {z} {n:34} too few ({len(X)})");continue
        G=collections.defaultdict(lambda:[0,0]);[(G[a_[0]].__setitem__(0,G[a_[0]][0]+a_[2]),G[a_[0]].__setitem__(1,G[a_[0]][1]+1)) for a_ in X];v=list(G.values());ci=two([(lambda s:sum(p for p,_ in s)/sum(c for _,c in s))(random.choices(v,k=len(v))) for _ in range(300)])
        h=lambda q:f"{100*st.mean(a_[1]==z for a_ in q):.1f}% {st.mean(a_[2] for a_ in q):.2f}" if len(q)>9 else 'few'
        print(f"  WIN {'overs' if oo else 'both '} {z} {n:34} slips {len(X):4} on {len(days):2} days, legs said {100*st.mean(a_[5] for a_ in X):.1f} hit {100*sum(a_[1] for a_ in X)/z/len(X):.1f}, pays {st.mean(a_[4] for a_ in X):4.1f}x, ALL HIT {100*st.mean(a_[1]==z for a_ in X):4.1f}%, back {st.mean(a_[2] for a_ in X):.2f} [{ci[0]:.2f} to {ci[1]:.2f}], Flex {st.mean(a_[3] for a_ in X):.2f} | now, same days {h(B0)} | halves {h([a_ for a_ in X if a_[0]<MID])} / {h([a_ for a_ in X if a_[0]>=MID])}")
  sys.exit()
def everything_old(tag):'''
exec(compile(SRC.replace('def everything(tag):',NEW),'check.py','exec'))
