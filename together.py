"""Which picks in one game win together, on real closing lines of 2024, 2025 and 2026 (his ask, Dec 28, 2026). Picked on two seasons, graded on the third. Back per $1 is before any same game cut. Totals only. python together.py"""
import os,sys,subprocess,pickle,collections,math,random,statistics as st
HOOK='''
import pickle
KE=('g','b','p','mk','s','l','f','dec','y','raw','ru','cu','cold','hh','rk','pos','t','n','few','sml','hi','tp','ea','d')
RW=[];SL={};PV={}
for k_,q_ in D.items():
  for r in pool_(q_,0)[2]:PV[r['d'],r['b'],r['g'],r['p'],r['mk'],r['s']]=r['v']
  for r in q_:RW.append({k:r.get(k) for k in KE})
  for oo_ in(0,1):
    for z_ in(2,3,4,5):
      L_=(build(q_,z_,oo_,top=1) or [None])[0]
      if L_:SL[k_,z_,oo_]=[(r['y'],r['dec']) for r in L_]
for r in RW:r['pv']=PV.get((r['d'],r['b'],r['g'],r['p'],r['mk'],r['s']))
pickle.dump((RW,SL),open(os.environ['EXP'],'wb'));print('  RC exported',len(RW));sys.exit()
'''
open('/tmp/exphook.py','w').write(HOOK)
for y in(2024,2025,2026):
  r=subprocess.run([sys.executable,'rulecheck.py',str(y)],env=dict(os.environ,EXP=f'/tmp/q{y}.pkl'),capture_output=True,text=True);print('RB',y,'ok' if os.path.exists(f'/tmp/q{y}.pkl') else 'FAILED '+r.stderr[-600:])
T=open('twoleg.py').read();a="""  VER=[('now',{})""";open('/tmp/month_.py','w').write("import sys,os\n"+T.replace(a,"  import os\n"+'\n'.join('  '+l if l else l for l in HOOK.split('\n'))+"\n"+a))
import shutil;shutil.copy('/tmp/month_.py','month_.py')
r=subprocess.run([sys.executable,'month_.py','month'],env=dict(os.environ,EXP='/tmp/qm.pkl'),capture_output=True,text=True);print('RB month','ok' if os.path.exists('/tmp/qm.pkl') else 'FAILED '+r.stderr[-900:])
import numpy as np,pandas as pd,lastyear as LY
G=LY.games();GI={}
for g in G.itertuples():
  if g.spread_line==g.spread_line:GI[g.gameday,g.home_team]=(g.spread_line,g.total_line);GI[g.gameday,g.away_team]=(-g.spread_line,g.total_line)
lg=lambda p:math.log(p/(1-p));sg=lambda x:1/(1+np.exp(-np.clip(x,-30,30)))
MKS=['player_pass_yds','player_pass_attempts','player_pass_completions','player_pass_tds','player_pass_interceptions','player_longest_completion','player_rush_yds','player_rush_attempts','player_rush_longest','player_reception_yds','player_receptions','player_reception_longest','player_rush_reception_yds']
grp=lambda m:'pass' if 'pass' in m or 'completion' in m else 'rush' if m.startswith('player_rush_') and 'reception' not in m else 'rec'
def load(f):
  R,SL=pickle.load(open(f,'rb'));B=collections.defaultdict(dict)
  for r in R:
    if not r['ea'] and r['mk'] in MKS:B[r['d'],r['b'],r['g'],r['p'],r['mk']][r['s']]=r
  P=[]
  for k,v in B.items():
    if 'o' not in v:continue
    o,u=v['o'],v.get('u');q=(1/o['dec'])/(1/o['dec']+1/u['dec']) if u else None;P.append((k,o,u,q))
  return P,SL
def feats(o,q,full):
  m=o['mk'];g=grp(m);x=[1.0*(m==k) for k in MKS]
  if not full:return x
  s_,t_=GI.get((o['d'],o['t']),(0,45));ez=0 if not o['rk'] else (33-2*o['rk'])/31;hh=0 if o['hh'] is None else o['hh']-.5;ll=math.log(o['l']+1);cz={'pass':4.5,'rush':3.2,'rec':3.2}[g]
  x+=[1.0*bool(o['ru']),1.0*bool(o['cold']),1.0*bool(o['cold'] and not o['cu']),1.0*bool(o['few']),1.0*(m=='player_receptions' and o['l']>=5.5),1.0*bool(o['sml']),1.0*bool(o['tp']),hh,lg(min(.9,max(.1,o['f'])))]
  for h in('pass','rush','rec'):
    on=1.0*(g==h);x+=[on*ez,on*s_/7,on*(t_-45)/5,on*(ll-cz),on*hh]
  x+=[1.0*(o['pos']=='QB' and g=='rush'),1.0*(o['pos']=='TE'),1.0*(o['pos']=='RB' and g=='rec'),0 if q is None else max(-.6,min(.6,lg(q)-lg(min(.97,max(.03,o['f'])))))]
  return x
def fit(D,full,lam):
  W=collections.Counter((k[0],k[2],k[3],k[4]) for k,*_ in D);X=np.array([feats(o,q,full) for k,o,u,q in D]);y=np.array([o['y'] for k,o,u,q in D],float);off=np.array([lg(min(.97,max(.03,o['f']))) for k,o,u,q in D]);w=np.array([1/W[k[0],k[2],k[3],k[4]] for k,*_ in D]);b=np.zeros(X.shape[1])
  for _ in range(12):
    p=sg(off+X@b);H=(X*(w*p*(1-p))[:,None]).T@X+lam*np.eye(len(b));b+=np.linalg.solve(H,X.T@(w*(y-p))-lam*b)
  return b
def pred(D,b,full):return sg(np.array([lg(min(.97,max(.03,o['f']))) for k,o,u,q in D])+np.array([feats(o,q,full) for k,o,u,q in D])@b)
def ll(D,p):
  W=collections.Counter((k[0],k[2],k[3],k[4]) for k,*_ in D);n=d=0
  for (k,o,u,q),x in zip(D,p):w=1/W[k[0],k[2],k[3],k[4]];n-=w*math.log(x if o['y'] else 1-x);d+=w
  return n/d

import itertools
SH={'player_pass_yds':'pass yards','player_pass_attempts':'throws','player_pass_completions':'completions','player_rush_yds':'rush yards','player_rush_attempts':'carries','player_rush_longest':'longest rush','player_reception_yds':'rec yards','player_receptions':'catches','player_reception_longest':'longest catch'}
USE={'QB':['player_pass_yds','player_pass_attempts','player_pass_completions','player_rush_yds'],'RB1':['player_rush_yds','player_rush_attempts','player_rush_longest','player_receptions','player_reception_yds'],'RB2':['player_rush_yds','player_rush_attempts'],'W1':['player_receptions','player_reception_yds','player_reception_longest'],'W2':['player_receptions','player_reception_yds','player_reception_longest'],'W3':['player_receptions','player_reception_yds']}
LEG=[(a,r,m,s) for a in 'AZ' for r in USE for m in USE[r] for s in 'ou'];IX={l:i for i,l in enumerate(LEG)};N=len(LEG)
Y=[];F=[];D=[];SE=[];SP=[];TT=[]
for te in(2024,2025,2026):
  R,_=load(f'/tmp/q{te}.pkl');B=collections.defaultdict(list)
  for k,o,u,q in R:
    if o['l']%1:B[k[0],k[2],k[3],k[4]].append((o,u))
  GM=collections.defaultdict(lambda:collections.defaultdict(dict));PO={}
  for (d,g,p,m),v in B.items():
    v.sort(key=lambda x:x[0]['l']);o,u=v[len(v)//2];GM[d,g][o['t'],p][m]=(o,u);PO[d,g,p]=o['pos']
  ng=0
  for (d,g),P in GM.items():
    T={t for t,_ in P};S_={t:GI.get((d,t)) for t in T}
    if len(T)!=2 or any(v is None for v in S_.values()):continue
    A=max(T,key=lambda t:S_[t][0])
    if S_[A][0]<=0:continue
    y=np.full(N,np.nan);f=np.full(N,np.nan);dd=np.full(N,np.nan);ng+=1
    for t in T:
      side='A' if t==A else 'Z';me=[(p,M) for (tt,p),M in P.items() if tt==t];ps=lambda p:PO[d,g,p]
      L=lambda M,m:M[m][0]['l'] if m in M else -1
      Q=sorted([x for x in me if ps(x[0])=='QB' and ('player_pass_yds' in x[1] or 'player_pass_attempts' in x[1])],key=lambda x:-L(x[1],'player_pass_yds'))[:1]
      RB=sorted([x for x in me if ps(x[0]) in('RB','FB','HB') and ('player_rush_attempts' in x[1] or 'player_rush_yds' in x[1])],key=lambda x:(-L(x[1],'player_rush_yds'),-L(x[1],'player_rush_attempts')))[:2]
      W=sorted([x for x in me if ps(x[0]) in('WR','TE') and 'player_reception_yds' in x[1]],key=lambda x:-L(x[1],'player_reception_yds'))[:3]
      for r,(p,M) in [('QB',x) for x in Q]+[(f'RB{i+1}',x) for i,x in enumerate(RB)]+[(f'W{i+1}',x) for i,x in enumerate(W)]:
        for m in USE[r]:
          if m in M:
            o,u=M[m];i=IX[side,r,m,'o'];y[i],f[i],dd[i]=o['y'],o['f'],o['dec']
            if u:j=IX[side,r,m,'u'];y[j],f[j],dd[j]=u['y'],u['f'],u['dec']
    Y.append(y);F.append(f);D.append(dd);SE.append(te);SP.append(S_[A][0]);TT.append(S_[A][1])
  print('RB games',te,ng)
Y,F,D,SE,SP,TT=map(np.array,(Y,F,D,SE,SP,TT));print('RB legs filled',round(100*np.mean(~np.isnan(Y))),'%')
own=lambda a,b:a[0]==b[0] and a[1]==b[1]
psc={'player_pass_yds','player_pass_attempts','player_pass_completions'};cat={'player_receptions','player_reception_yds','player_reception_longest'}
tie=lambda a,b:a[0]==b[0] and (a[2] in psc and b[2] in cat or b[2] in psc and a[2] in cat)
nm=lambda C:' + '.join(f"{'fav' if a=='A' else 'dog'} {r} {SH[m]} {'over' if s=='o' else 'UNDER'}" for a,r,m,s in(LEG[i] for i in C))
V=~np.isnan(Y);Y0=np.where(V,Y,0);F0=np.where(V,F,0);D0=np.where(V,D,0);W0=Y0*D0
def stats(C,mask):  # n, hit, luck by the books, back, pays
  v=V[:,C].all(1)&mask;n=v.sum()
  if n<1:return 0,0,0,0,0
  y=Y[v][:,C].prod(1);d=D[v][:,C].prod(1)*PF.get(len(C),1);return n,y.mean(),F[v][:,C].prod(1).mean(),(y*d).mean(),d.mean()
PF={2:1.0,3:.994,4:.981}
ALLW={'all games':np.ones(len(SE),bool),'favorite of 3 to 7':(SP>=3)&(SP<=7),'favorite of 3+':SP>=3}
OK2=np.array([[not own(LEG[i],LEG[j]) for j in range(N)] for i in range(N)]);TIE=np.array([[tie(LEG[i],LEG[j]) for j in range(N)] for i in range(N)])
def gridk(mask,k):
  """back and n for every pair or triple"""
  w=W0[mask];v=V[mask].astype(float)
  if k==2:return [(np.array([[i,j] for i in range(N) for j in range(i+1,N) if OK2[i,j]]),)+tuple(x for x in(w.T@w,v.T@v))]
def pairs(mask):
  w=W0[mask];v=V[mask]*1.;h=Y0[mask];f=F0[mask];n=v.T@v;return n,(w.T@w)/np.maximum(n,1),(h.T@h)/np.maximum(n,1),(f.T@f)/np.maximum(n,1)
for lab,gm in ALLW.items():
  print(f'RB == PAIRS, {lab}, {gm.sum()} games');ST={t:pairs(gm&(SE==t)) for t in(2024,2025,2026)};A=pairs(gm);I=[(i,j) for i in range(N) for j in range(i+1,N) if OK2[i,j] and all(ST[t][0][i,j]>=(25 if lab=='all games' else 12) for t in ST)]
  print('  RB pair kinds',len(I),'average back',round(np.mean([A[1][q] for q in I]),3))
  for tn,sel in(('no passer with own catcher',lambda q:not TIE[q]),('passer with own catcher',lambda q:TIE[q])):
    J=[q for q in I if sel(q)]
    for te in ST:
      tr=pairs(gm&(SE!=te));top=sorted(J,key=lambda q:-tr[1][q])[:30];print(f"  RB {tn}: best 30 of {len(J)} picked without {te}: back {np.mean([tr[1][q] for q in top]):.2f}, then on {te} {np.mean([ST[te][1][q] for q in top]):.2f}, hit {100*np.mean([ST[te][2][q] for q in top]):.1f} luck {100*np.mean([ST[te][3][q] for q in top]):.1f}")
    lift=lambda q:min(ST[t][2][q]/ST[t][3][q] for t in ST)
    for q in sorted(J,key=lambda q:-min(ST[t][1][q] for t in ST))[:22]:
      print(f"  RB PAIR {nm(q):78} n {A[0][q]:.0f} hit {100*A[2][q]:.1f} luck {100*A[3][q]:.1f} back {A[1][q]:.2f} | {' '.join(f'{ST[t][1][q]:.2f}' for t in ST)}")
def triples(mask,mn):
  w=W0[mask];v=V[mask]*1.;out={}
  for i in range(N):
    n=(v*v[:,[i]]).T@v;b=(w*w[:,[i]]).T@w
    out[i]=(n,b*PF[3]/np.maximum(n,1))
  return out
for lab in('all games','favorite of 3 to 7'):
  gm=ALLW[lab];mn=25 if lab=='all games' else 12;ST={t:triples(gm&(SE==t),0) for t in(2024,2025,2026)};A=triples(gm,0)
  C=[(i,j,k) for i in range(N) for j in range(i+1,N) if OK2[i,j] for k in range(j+1,N) if OK2[i,k] and OK2[j,k] and all(ST[t][i][0][j,k]>=mn for t in ST)]
  print(f'RB == TRIPLES, {lab}, kinds {len(C)}, average back {np.mean([A[i][1][j,k] for i,j,k in C]):.3f}')
  for tn,sel in(('no passer with own catcher',lambda c:not(TIE[c[0],c[1]] or TIE[c[0],c[2]] or TIE[c[1],c[2]])),('with one',lambda c:TIE[c[0],c[1]] or TIE[c[0],c[2]] or TIE[c[1],c[2]])):
    J=[c for c in C if sel(c)]
    for te in ST:
      o=[t for t in ST if t!=te];tr=lambda c:sum(ST[t][c[0]][1][c[1],c[2]]*ST[t][c[0]][0][c[1],c[2]] for t in o)/sum(ST[t][c[0]][0][c[1],c[2]] for t in o)
      top=sorted(((tr(c),c) for c in J),reverse=True)[:100];S_=[stats(list(c),gm&(SE==te)) for _,c in top];print(f"  RB {tn}: best 100 of {len(J)} picked without {te}: back {np.mean([x for x,_ in top]):.2f}, then on {te} {np.mean([s[3] for s in S_]):.2f}, hit {100*np.mean([s[1] for s in S_]):.1f} luck {100*np.mean([s[2] for s in S_]):.1f}")
    seen=[]
    for c in sorted(J,key=lambda c:-min(ST[t][c[0]][1][c[1],c[2]] for t in ST)):
      if any(len(set(c)&set(z))>1 for z in seen):continue
      seen.append(c);s=stats(list(c),gm);print(f"  RB TRI {nm(c):112} n {s[0]} hit {100*s[1]:.1f} luck {100*s[2]:.1f} pays {s[4]:.1f} back {s[3]:.2f} | {' '.join(f'{ST[t][c[0]][1][c[1],c[2]]:.2f}' for t in ST)}")
      if len(seen)>13:break
