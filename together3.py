"""Same game stories with easier numbers (alt lines), his ask, Dec 28, 2026. The easier number's chance comes from how often that bet lands in the gap in the OTHER seasons, its price is .92 / that chance (.865 on throws and completions). Totals only. python together3.py"""
import os,sys,subprocess,pickle,collections,math,random,statistics as st
HOOK='''
import pickle
KE=('g','b','p','mk','s','l','f','dec','y','raw','ru','cu','cold','hh','rk','pos','t','n','few','sml','hi','tp','ea','d')
RW=[];SL={};PV={}
for k_,q_ in D.items():
  for r in pool_(q_,0)[2]:PV[r['d'],r['b'],r['g'],r['p'],r['mk'],r['s']]=r['v']
  for r in q_:RW.append({**{k:r.get(k) for k in KE},'x':STAT.get(('nfl',r['mk'],r['p']),{}).get(r['d'],0)})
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
Y=[];F=[];D=[];SE=[];SP=[];TT=[];LN=[];XX=[];AL=collections.defaultdict(list)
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
    y=np.full(N,np.nan);f=np.full(N,np.nan);dd=np.full(N,np.nan);ln=np.full(N,np.nan);xx=np.full(N,np.nan);ng+=1
    for (_,p_),M_ in P.items():
      for m_,(o_,u_) in M_.items():AL[m_].append((te,o_['l'],o_['x']))
    for t in T:
      side='A' if t==A else 'Z';me=[(p,M) for (tt,p),M in P.items() if tt==t];ps=lambda p:PO[d,g,p]
      L=lambda M,m:M[m][0]['l'] if m in M else -1
      Q=sorted([x for x in me if ps(x[0])=='QB' and ('player_pass_yds' in x[1] or 'player_pass_attempts' in x[1])],key=lambda x:-L(x[1],'player_pass_yds'))[:1]
      RB=sorted([x for x in me if ps(x[0]) in('RB','FB','HB') and ('player_rush_attempts' in x[1] or 'player_rush_yds' in x[1])],key=lambda x:(-L(x[1],'player_rush_yds'),-L(x[1],'player_rush_attempts')))[:2]
      W=sorted([x for x in me if ps(x[0]) in('WR','TE') and 'player_reception_yds' in x[1]],key=lambda x:-L(x[1],'player_reception_yds'))[:3]
      for r,(p,M) in [('QB',x) for x in Q]+[(f'RB{i+1}',x) for i,x in enumerate(RB)]+[(f'W{i+1}',x) for i,x in enumerate(W)]:
        for m in USE[r]:
          if m in M:
            o,u=M[m];i=IX[side,r,m,'o'];y[i],f[i],dd[i]=o['y'],o['f'],o['dec'];ln[i],xx[i]=o['l'],o['x']
            if u:j=IX[side,r,m,'u'];y[j],f[j],dd[j]=u['y'],u['f'],u['dec'];ln[j],xx[j]=u['l'],u['x']
    Y.append(y);LN.append(ln);XX.append(xx);F.append(f);D.append(dd);SE.append(te);SP.append(S_[A][0]);TT.append(S_[A][1])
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

def B_(*a):return list(a)
ry='player_rush_yds';ra='player_rush_attempts';rl='player_rush_longest';py='player_pass_yds';pa='player_pass_attempts';pc_='player_pass_completions';c1='player_receptions';cy='player_reception_yds';cl='player_reception_longest'
def L(side,roles,mks,s):return [(side,r,m,s) for r in roles for m in mks]
def st_(X,Z):  # X the team it is about, Z the other
  return {
  'GAME STORY PAIR: his back carries over + other passer throws over':[L(X,['RB1'],[ra],'o'),L(Z,['QB'],[pa],'o')],
  'same with rush yards / completions / pass yards':[L(X,['RB1'],[ra,ry],'o'),L(Z,['QB'],[pa,pc_,py],'o')],
  'back over + other back under':[L(X,['RB1'],[ra,ry],'o'),L(Z,['RB1'],[ra,ry],'u')],
  'back over + both other backs under':[L(X,['RB1'],[ra,ry],'o'),L(Z,['RB1'],[ra,ry],'u'),L(Z,['RB2'],[ra,ry],'u')],
  'back over + other back under + other passer over':[L(X,['RB1'],[ra,ry],'o'),L(Z,['RB1'],[ra,ry],'u'),L(Z,['QB'],[pa,pc_,py],'o')],
  'back over + own passer under':[L(X,['RB1'],[ra,ry],'o'),L(X,['QB'],[pa,pc_],'u')],
  'back over + own passer under + other back under':[L(X,['RB1'],[ra,ry],'o'),L(X,['QB'],[pa,pc_],'u'),L(Z,['RB1'],[ra,ry],'u')],
  'back over + own top receiver under':[L(X,['RB1'],[ra,ry],'o'),L(X,['W1'],[c1,cy],'u')],
  'both backs on one team under':[L(X,['RB1'],[ra,ry],'u'),L(X,['RB2'],[ra,ry],'u')],
  'both backs on one team over':[L(X,['RB1'],[ra,ry],'o'),L(X,['RB2'],[ra,ry],'o')],
  'passer over + own back rushing under':[L(X,['QB'],[pa,pc_,py],'o'),L(X,['RB1'],[ra,ry],'u')],
  'passer over + one own catcher over':[L(X,['QB'],[pa,pc_,py],'o'),L(X,['W1','W2','W3'],[c1,cy],'o')],
  'passer over + two own catchers over':[L(X,['QB'],[pa,pc_,py],'o'),L(X,['W1'],[c1,cy],'o'),L(X,['W2','W3'],[c1,cy],'o')],
  'passer under + one own catcher under':[L(X,['QB'],[pa,pc_,py],'u'),L(X,['W1','W2','W3','RB1'],[c1,cy],'u')],
  'passer under + two own catchers under':[L(X,['QB'],[pa,pc_,py],'u'),L(X,['W1','RB1'],[c1,cy],'u'),L(X,['W2','W3'],[c1,cy],'u')],
  'two catchers, one team, under, no passer':[L(X,['W1'],[c1,cy],'u'),L(X,['W2','W3','RB1'],[c1,cy],'u')],
  'two catchers, one team, over, no passer':[L(X,['W1'],[c1,cy],'o'),L(X,['W2','W3','RB1'],[c1,cy],'o')],
  'three catchers, one team, under':[L(X,['W1'],[c1,cy],'u'),L(X,['W2'],[c1,cy],'u'),L(X,['W3','RB1'],[c1,cy],'u')]}
  
SY={'both passers over':[L('A',['QB'],[pa,pc_,py],'o'),L('Z',['QB'],[pa,pc_,py],'o')],'both passers under':[L('A',['QB'],[pa,pc_,py],'u'),L('Z',['QB'],[pa,pc_,py],'u')],'top receivers, both teams, under':[L('A',['W1'],[c1,cy],'u'),L('Z',['W1'],[c1,cy],'u')],'top receivers, both teams, over':[L('A',['W1'],[c1,cy],'o'),L('Z',['W1'],[c1,cy],'o')],'both passers over + a receiver each over':[L('A',['QB'],[py,pc_],'o'),L('Z',['QB'],[py,pc_],'o'),L('A',['W1'],[c1,cy],'o'),L('Z',['W1'],[c1,cy],'o')]}
LN=np.array(LN);XX=np.array(XX);STEP={ry:10,ra:3,rl:4,py:20,pa:3,pc_:3,c1:1,cy:10,cl:4};HARD={pa,pc_};MEM={}
def gain(m,l,d,te):
  c=(m,round(l),d,te)
  if c not in MEM:
    B=[(a,v) for t,a,v in AL[m] if t!=te];q=[x for x in B if .75*l<=x[0]<=1.33*l];q=q if len(q)>=100 else B;MEM[c]=np.mean([(v>a-d)*1.-(v>a) for a,v in q])
  return MEM[c]
def leg(i,n):  # leg i moved n steps easier: hit, fair, pays
  if (i,n) in MEM:return MEM[i,n]
  a,r,m,s=LEG[i];y,f,d=Y0[:,i].copy(),F0[:,i].copy(),D0[:,i].copy()
  if n:
    for g in np.where(V[:,i])[0]:
      dn=STEP[m]*n
      if s=='o' and LN[g,i]-dn<=0:dn=0
      if not dn:continue
      nl=LN[g,i]-dn if s=='o' else LN[g,i]+dn;gg=gain(m,LN[g,i],dn if s=='o' else -dn,SE[g]);f[g]=min(.93,F0[g,i]+(gg if s=='o' else -gg));y[g]=(XX[g,i]>nl)==(s=='o');d[g]=(.865 if m in HARD else .92)/f[g]
  MEM[i,n]=(y,f,d);return MEM[i,n]
def fam(n,H,gm,mv,lab):
  G=np.zeros((len(SE),5));k=len(H);pf=PF.get(k,1)
  for c in itertools.product(*H):
    C=[IX[l] for l in c];v=V[:,C].all(1)&gm;Q=[leg(i,mv(LEG[i])) for i in C];y=np.prod([q[0] for q in Q],0);f=np.prod([q[1] for q in Q],0);d=np.prod([q[2] for q in Q],0)*pf
    G[v,0]+=1;G[v,1]+=y[v];G[v,2]+=f[v];G[v,3]+=(y*d)[v];G[v,4]+=d[v]
  g=G[:,0]>0
  if g.sum()<60:return
  P=G[g]/G[g][:,[0]];r_=np.random.default_rng(3);b=np.sort([P[r_.integers(0,len(P),len(P)),3].mean() for _ in range(500)]);s_=SE[g];h=P[:,1].mean()
  print(f"  RB ALT {lab:34} games {g.sum():3} hit {100*h:.1f} luck {100*P[:,2].mean():.1f} pays {P[:,4].mean():.1f} back {P[:,3].mean():.2f} [{b[12]:.2f} {b[-13]:.2f}] | {' '.join(f'{P[s_==t,3].mean():.2f}' for t in(2024,2025,2026))} | stands a cut of {100*(1-1/P[:,3].mean()):.0f}% | $5 wins {5*P[:,4].mean():.0f}")
W4={'favorite of 3 to 7':ALLW['favorite of 3 to 7'],'all games':ALLW['all games']}
isu=lambda l:l[3]=='u';MV={'regular numbers':lambda l:0,'unders one easier':lambda l:1*isu(l),'unders two easier':lambda l:2*isu(l),'the over one easier':lambda l:1*(not isu(l)),'all one easier':lambda l:1,'all two easier':lambda l:2,'unders one HARDER':lambda l:-1*isu(l),'all one HARDER':lambda l:-1}
for lab,gm in W4.items():
  for w,(X,Z) in(('favorite',('A','Z')),('underdog',('Z','A'))):
    S4=st_(X,Z)
    S5={'1 RUNS, OTHERS CANNOT':S4['back over + both other backs under'],'2 GRINDS IT OUT':S4['back over + own passer under + other back under'],'3 COLD PASSING':S4['passer under + two own catchers under'],'4 GAME STORY PAIR':S4['GAME STORY PAIR: his back carries over + other passer throws over'],
     '5 RUNS + THROWS':S4['back over + other back under + other passer over'],'6 FOUR: 1 + own passer under':S4['back over + both other backs under']+[L(X,['QB'],[pa,pc_],'u')],'7 FOUR: 1 + other passer throws over':S4['back over + both other backs under']+[L(Z,['QB'],[pa],'o')],'8 FOUR: cold passing + other back over':S4['passer under + two own catchers under']+[L(Z,['RB1'],[ra,ry],'o')],'9 OVERS: passer + two catchers':S4['passer over + two own catchers over'],'10 OVERS, SHOOTOUT: both passers + top receiver each':[L('A',['QB'],[py,pc_],'o'),L('Z',['QB'],[py,pc_],'o'),L('A',['W1'],[c1,cy],'o'),L('Z',['W1'],[c1,cy],'o')]}
    for n,H in S5.items():
      if n[:2] in('10','4 ') and w=='underdog':continue
      print(f'  RB == {n} | about the {w} | {lab}')
      for a,mv in MV.items():fam(n,H,gm,mv,a)
