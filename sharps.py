"""Do the sharp books know more than all the books together? Dec 28, 2026. Prints totals only. python sharps.py season|month"""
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
  # the sharp books' own chance against all the books together
  SHARP=(('ProphetX',('prophetx',)),('Novig',('novig',)),('Pinnacle',('pinnacle',)),('ProphetX + Novig',('prophetx','novig')),('ProphetX, Novig, Pinnacle, Prop Builder',('prophetx','novig','pinnacle','dst_propbuilder')))
  FB=collections.defaultdict(dict)
  for gid,g in S['g'].items():
    for b,mk,p,pt,ov,un in g['r']:
      if mk.endswith('+') or '@' in mk or ov is None or un is None or pt is None or not 1<=ip(ov)+ip(un)<1.2:continue
      FB[gid,key(p),mk,pt].setdefault(GR.get(b,b),ip(ov)/(ip(ov)+ip(un)))
  NM=collections.defaultdict(set)
  for (sp_,k_,t_),w in ((k,w) for k,w in WHO.items() if len(k)==3):
    if sp_=='nfl':NM[w[0]].add(k_)
  A=[]
  for q in D.values():
    for r in q:
      B=next((FB[c] for k_ in NM[r['p']] for c in [(r['g'],k_,r['mk'],r['l'])] if c in FB),None)
      if B:A.append((r,{b:(v if OV(r) else 1-v) for b,v in B.items() if b!=GR.get(r['b'],r['b'])}))
  print('SHARPS legs matched',len(A));ll=lambda f,y:-(math.log(max(.01,f)) if y else math.log(max(.01,1-f)))
  for n,bs in SHARP:
    X=[(r,st.mean(B[b] for b in bs if b in B)) for r,B in A if any(b in B for b in bs)]
    if len(X)<200:print('  SHARPS',n,'few',len(X));continue
    Y=[(r,f) for r,f in X if OV(r)];gd=collections.defaultdict(float)
    for r,f in Y:gd[r['g']]+=ll(f,r['y'])-ll(r['f'],r['y'])
    v=list(gd.values());ci=two([sum(random.choices(v,k=len(v)))/len(Y)*1e5 for _ in range(300)]);print(f"  SHARPS {n}: {len(Y)} overs, miss against ours {sum(v)/len(Y)*1e5:+.0f} [{ci[0]:+.0f} to {ci[1]:+.0f}], minus is better")
    for a in(.02,.03,.05):
      legs(f'SHARPS {n} likes it {int(100*a)}+ points more than we do',[r for r,f in X if f-r['f']>=a]);legs(f'SHARPS {n} likes it {int(100*a)}+ points less',[r for r,f in X if r['f']-f>=a])
    for lo in(.95,1):
      legs(f'SHARPS {n} says worth {lo}+',[r for r,f in X if f*r['dec']>=lo]);legs(f'SHARPS we say worth {lo}+, same legs priced by {n}',[r for r,f in X if r['raw']>=lo]);legs(f'SHARPS both {n} and we say {lo}+',[r for r,f in X if r['raw']>=lo and f*r['dec']>=lo]);legs(f'SHARPS we say {lo}+ and {n} does not',[r for r,f in X if r['raw']>=lo and f*r['dec']<lo])
  sys.exit()
def everything_old(tag):'''
exec(compile(SRC.replace('def everything(tag):',NEW),'check.py','exec'))
