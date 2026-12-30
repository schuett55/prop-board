"""See CURVES.md for the rules, written before the run. Totals only."""
import os,sys,subprocess,pickle,collections,math,random,statistics as st
import numpy as np
HOOK='''
import pickle,collections,os
RAW=(globals().get('G0') or dict(S=S))['S'];OUT=[]
for gid,g in RAW['g'].items():
  if not g.get('r') or 'a' not in g:continue
  A_,H_t=TM.get(g['a'].split()[-1]),TM.get(g['h'].split()[-1]);d=pd.Timestamp(g['t']).tz_convert('America/New_York').strftime('%Y-%m-%d');two=collections.defaultdict(lambda:collections.defaultdict(dict));one=collections.defaultdict(lambda:collections.defaultdict(dict))
  for b,mk,p,pt,o,u in g['r']:
    if '@' in mk or 'td' in mk or not mk.startswith('player_') or pt is None or not pt%1 or b in('underdog','kalshi','polymarket','polymarket_us','prizepicks') or o is None:continue
    w=WHO.get(('nfl',key(p),A_)) or WHO.get(('nfl',key(p),H_t))
    if not w or d not in PLAY.get(('nfl',w[0]),{}):continue
    c=GR.get(b,b);k=(w[0],mk.rstrip('+'))
    if u is not None:
      if 1<=ip(o)+ip(u)<1.2:two[k][pt].setdefault(c,ip(o)/(ip(o)+ip(u)))
    else:one[k][pt].setdefault(c,(ip(o),b=='betmgm'))
  for k in set(two)|set(one):OUT.append(dict(d=d,g=gid,p=k[0],mk=k[1],v=STAT.get(('nfl',k[1],k[0]),{}).get(d,0),two={n:dict(x) for n,x in two[k].items()},one={n:dict(x) for n,x in one[k].items()}))
pickle.dump(OUT,open(os.environ['EXP'],'wb'));sys.exit()
'''
def nfl(y):
  open('/tmp/exphook.py','w').write(HOOK);f=f'/tmp/cv{y}.pkl';r=subprocess.run([sys.executable,'rulecheck.py',str(y)],env=dict(os.environ,EXP=f),capture_output=True,text=True)
  if not os.path.exists(f):print('CV FAILED nfl',y,r.stderr[-900:]);return []
  return [x for x in pickle.load(open(f,'rb')) if x['d']!='2026-10-04']
NB='''
s=open('nbastudy.py').read();exec(compile(s[:s.index("lt=lambda x:math.log(x+.5);dec=")],'nbastudy.py','exec'))
import pickle
OUT=[]
for gid,g in C.items():
  if not g.get('r') or not g.get('t'):continue
  d=pd.Timestamp(g['t']).tz_convert('America/New_York').strftime('%Y-%m-%d');two=collections.defaultdict(lambda:collections.defaultdict(dict));one=collections.defaultdict(lambda:collections.defaultdict(dict))
  for b,mk,p,pt,o,u in g['r']:
    if b in('underdog','kalshi','polymarket','polymarket_us','prizepicks') or '@' in mk or not mk.startswith('player_') or pt is None or not pt%1 or o is None:continue
    q=key(p)
    if d not in PLAY.get(('nba',q),{}):continue
    c=GR.get(b,b);k=(q,mk.rstrip('+'))
    if u is not None:
      if 1<=ip(o)+ip(u)<1.2:two[k][pt].setdefault(c,ip(o)/(ip(o)+ip(u)))
    else:one[k][pt].setdefault(c,(ip(o),b=='betmgm'))
  for k in set(two)|set(one):
    V=STAT.get(('nba',k[1],k[0]),{})
    if V:OUT.append(dict(d=d,g=gid,p=k[0],mk=k[1],v=V.get(d,0),two={n:dict(x) for n,x in two[k].items()},one={n:dict(x) for n,x in one[k].items()}))
pickle.dump(OUT,open('/tmp/cvnba.pkl','wb'))
'''
def nba():
  open('cvnba_.py','w').write(NB);r=subprocess.run([sys.executable,'cvnba_.py'],capture_output=True,text=True)
  if not os.path.exists('/tmp/cvnba.pkl'):print('CV FAILED nba',r.stderr[-900:]);return []
  return pickle.load(open('/tmp/cvnba.pkl','rb'))
RN=np.random.default_rng(11);cut=lambda x:x[0]*(.875 if x[1] else .92);lo=lambda p:math.log(p/(1-p));ex=lambda z:1/(1+math.exp(-z));cl=lambda p:min(.985,max(.015,p))
def rng(rows):  # rows (day, value): redraw whole days
  G=collections.defaultdict(lambda:[0,0])
  for d,v in rows:G[d][0]+=v;G[d][1]+=1
  a=np.array(list(G.values()),float);i=RN.integers(0,len(a),(2000,len(a)));s=a[i].sum(1);return np.percentile(s[:,0]/s[:,1],[2.5,97.5]),len(a)
def ones(D,k=None):
  o=[]
  for r in D:
    for n,h in r['one'].items():
      if len(h)>=3:q=st.median(x[0]**k if k else cut(x) for x in h.values());o.append((r['d'],q,int(r['v']>n),r['mk']))
  return o
def test1(T,H):
  P=[]
  for h,D in H:
    O=ones(D);print(f'CV1 {T} {h}: bets {len(D)}, one sided numbers at 3+ books {len(O)}, days {len({x[0] for x in O})}')
    for a,b in((.05,.1),(.1,.2),(.2,.3),(.3,.5),(.5,.7),(.7,.8),(.8,.9),(.9,.99)):
      q=[x for x in O if a<=x[1]<b]
      if len(q)<60:print(f'CV1   {a}-{b}: {len(q)} too few');P+=['few'] if a in(.7,.8) else [];continue
      m=st.mean(x[2]-x[1] for x in q);(l,u),n=rng([(x[0],x[2]-x[1]) for x in q]);t=collections.Counter(x[3][7:] for x in q).most_common(3)
      print(f'CV1   {a}-{b}: {len(q)}, {n} days, said {100*st.mean(x[1] for x in q):.1f} hit {100*st.mean(x[2] for x in q):.1f}, miss {100*m:+.1f} [{100*l:+.1f} {100*u:+.1f}]',t)
      if a in(.7,.8):P.append('few' if len(q)<300 or n<15 else 'ok' if abs(m)<=.02 and l<=0<=u else 'NO')
  print(f'CV1 {T} VERDICT',P,'PASS' if P and all(x=='ok' for x in P) else 'TOO FEW' if 'NO' not in P else 'FAIL')
  A=[(h[0]**k,y) for k in[1] for r in H[0][1] for n,z in r['one'].items() if len(z)>=3 for h in[(st.median(x[0] for x in z.values()),)] for y in[int(r['v']>n)]]
  if len(A)>300:
    p=np.array([a for a,_ in A]);y=np.array([b for _,b in A]);K=np.arange(1,1.4,.005);k=float(K[np.argmin([((p**q-y)**2).mean() for q in K])]);a,b=ones(H[1][1]),ones(H[1][1],k);d=[(x[0],(z[1]-z[2])**2-(x[1]-x[2])**2) for x,z in zip(a,b)]
    if d:(l,u),_=rng(d);print(f'CV1 {T} power cut k {k:.3f} from the first half, on the second: squared error change {1e4*st.mean(v for _,v in d):+.2f} [{1e4*l:+.2f} {1e4*u:+.2f}] e-4',{f'{s}-{e}':f'{100*st.mean(z[1] for z in q):.1f} said {100*st.mean(z[2] for z in q):.1f} hit ({len(q)})' for s,e in((.7,.8),(.8,.9)) for q in[[z for z in b if s<=z[1]<e]] if len(q)>59})
def pava(v,w):  # chances that must not rise
  B=[]
  for x,k in zip(v,w):
    B.append([x,k,1])
    while len(B)>1 and B[-2][0]<B[-1][0]:b=B.pop();a=B.pop();B.append([(a[0]*a[1]+b[0]*b[1])/(a[1]+b[1]),a[1]+b[1],a[2]+b[2]])
  return [x for x,_,n in B for _ in range(n)]
def curve(r):
  T=r['two']
  if not T:return None
  c=max(T,key=lambda n:(len(T[n]),-abs(st.median(T[n].values())-.5)));
  if len(T[c])<3:return None
  base=lo(cl(st.median(T[c].values())));BK=collections.defaultdict(dict)
  for n,h in r['one'].items():
    for b,x in h.items():BK[b][n]=cl(cut(x))
  for n,h in T.items():
    for b,x in h.items():BK[b][n]=cl(x)
  mv=collections.defaultdict(list)
  for b,L in BK.items():
    if c in L:z=lo(L[c])
    else:
      a=[n for n in L if n<c];e=[n for n in L if n>c]
      if not a or not e:continue
      a,e=max(a),min(e);z=lo(L[a])+(lo(L[e])-lo(L[a]))*(c-a)/(e-a)
    for n,p in L.items():
      if n!=c:mv[n].append(lo(p)-z)
  N=sorted([n for n in mv if len(mv[n])>=3]+[c]);v=[ex(base+(st.median(mv[n]) if n!=c else 0)) for n in N];v=pava(v,[1 if n!=c else 5 for n in N]);return c,dict(zip(N,v))
def mix(r):  # the way it is now: two sided at 3+ books, else cut one sided at 3+
  o={n:st.median(h.values()) for n,h in r['two'].items() if len(h)>=3}
  for n,h in r['one'].items():
    if n not in o and len(h)>=3:o[n]=st.median(cut(x) for x in h.values())
  return o
back=lambda q:sum(b>a+1e-9 for (_,a),(_,b) in zip(sorted(q.items()),sorted(q.items())[1:]))
def test2(T,H):
  P=[]
  for h,D in H:
    rows=[];bw=[0,0,0];step=0;ad=[0,0]
    for r in D:
      z=curve(r);m=mix(r)
      if not z:continue
      c,C=z;N=sorted(set(m)&set(C));ad[0]+=len(set(C)-set(m));ad[1]+=len(set(m)-set(C))
      if len(N)<2:continue
      o=dict(zip(N,pava([m[n] for n in N],[1]*len(N))));bw[0]+=back({n:m[n] for n in N});bw[1]+=back({n:C[n] for n in N});step+=len(N)-1
      for n in N:
        if n!=c:y=int(r['v']>n);rows.append((r['d'],y,cl(m[n]),cl(C[n]),cl(o[n])))
    if len(rows)<300:print(f'CV2 {T} {h}: {len(rows)} too few');P.append('few');continue
    ll=lambda y,p:-math.log(p if y else 1-p);d=[(x[0],ll(x[1],x[3])-ll(x[1],x[2])) for x in rows];(l,u),n=rng(d);e=[(x[0],ll(x[1],x[3])-ll(x[1],x[4])) for x in rows];(l2,u2),_=rng(e)
    print(f"CV2 {T} {h}: {len(rows)} numbers, {n} days, backwards steps now {bw[0]} of {step}, matched {bw[1]}; log loss now {st.mean(ll(x[1],x[2]) for x in rows):.4f}, matched minus now {1e3*st.mean(v for _,v in d):+.2f} [{1e3*l:+.2f} {1e3*u:+.2f}] e-3, matched minus now put in order {1e3*st.mean(v for _,v in e):+.2f} [{1e3*l2:+.2f} {1e3*u2:+.2f}] e-3; numbers only matched can price {ad[0]}, only now {ad[1]}")
    for a,b in((.1,.3),(.3,.5),(.5,.7),(.7,.8),(.8,.9)):
      q=[x for x in rows if a<=x[3]<b];w=[x for x in rows if a<=x[2]<b]
      if len(q)>59 and len(w)>59:print(f'CV2   {a}-{b}: matched {len(q)} said {100*st.mean(x[3] for x in q):.1f} hit {100*st.mean(x[1] for x in q):.1f} | now {len(w)} said {100*st.mean(x[2] for x in w):.1f} hit {100*st.mean(x[1] for x in w):.1f}')
    P.append('ok' if bw[1]==0 and u<0 else 'NO')
  print(f'CV2 {T} VERDICT',P,'PASS' if P and all(x=='ok' for x in P) else 'TOO FEW' if 'NO' not in P else 'FAIL')
if __name__=='__main__':
  F={y:nfl(y) for y in(2024,2025,2026)};B=nba();print('CV loaded',{y:len(v) for y,v in F.items()},'nba',len(B));ones24=ones(F[2024]);print('CV1 nfl 2024 one sided numbers',len(ones24))
  if F[2025] and F[2026]:H=[('2025',F[2025]),('2026',F[2026])];test1('NFL',H);test2('NFL',H)
  if B:
    d=sorted({r['d'] for r in B});m=d[len(d)//2];H=[('first half',[r for r in B if r['d']<m]),('second half',[r for r in B if r['d']>=m])];test1('NBA',H);test2('NBA',H)
