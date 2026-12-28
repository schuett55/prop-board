"""Learn the football scoring from two seasons and grade it on the third, all three ways round; then learn from 2024 and 2025 only and grade it on Underdog's own prices of the last month (his ask, Dec 28, 2026). Totals only. python rebuild.py"""
import os,sys,subprocess,pickle,collections,math,random,statistics as st
HOOK='''
import pickle
KE=('g','b','p','mk','s','l','f','dec','y','raw','ru','cu','cold','hh','rk','pos','t','n','few','sml','hi','tp','ea','d')
RW=[];SL={}
for k_,q_ in D.items():
  a0={id(r):None for r in q_}
  for r in q_:RW.append({k:r.get(k) for k in KE})
  for oo_ in(0,1):
    for z_ in(2,3,4,5):
      L_=(build(q_,z_,oo_,top=1) or [None])[0]
      if L_:SL[k_,z_,oo_]=[(r['y'],r['dec']) for r in L_]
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
PASSM={'player_pass_yds','player_pass_attempts','player_pass_completions','player_longest_completion','player_pass_tds'};CATM={'player_receptions','player_reception_yds','player_reception_longest'}
def slip(P,z,floor=0):  # app's shape: one a player, spread over games, two of a kind, two teams, no passer with his own catcher
  P=sorted((r for r in P if r[0]>=floor),key=lambda r:-r[0]);ng=len({r[1]['g'] for r in P}) or 1
  for cap in range(-(-z//ng),z+1):
    L=[]
    for v,r in P:
      if any(q['p']==r['p'] for q in L) or sum(q['g']==r['g'] for q in L)>=cap or sum(q['mk']==r['mk'] for q in L)>1:continue
      if any(q['t']==r['t'] and (q['mk'] in PASSM and r['mk'] in CATM or r['mk'] in PASSM and q['mk'] in CATM) for q in L):continue
      if len(L)==z-1 and len({q['t'] for q in L+[r]})<2:continue
      L.append(r)
      if len(L)==z:return L
  return None
PF={2:1.0,3:.994,4:.981,5:.875};rnd=random.Random(4)
def rep(tag,n,by):
  ds=sorted(by)
  if len(ds)<6:return print(f'  RB {tag} SLIP {n:44} few ({len(ds)})')
  m=lambda f,z:st.mean(st.mean(f(x) for x in by[d]) for d in z);b=sorted(m(lambda x:x[0]*x[1],rnd.choices(ds,k=len(ds))) for _ in range(300));h=len(ds)//2
  print(f"  RB {tag} SLIP {n:44} days {len(ds):2} legs hit {100*m(lambda x:x[2],ds):.1f} pays {m(lambda x:x[1],ds):4.1f}x won {100*m(lambda x:x[0],ds):4.1f}% back {m(lambda x:x[0]*x[1],ds):.2f} [{b[15]:.2f} to {b[-16]:.2f}] halves {m(lambda x:x[0]*x[1],ds[:h]):.2f} {m(lambda x:x[0]*x[1],ds[h:]):.2f}");ALL[n].append((len(ds),m(lambda x:x[0],ds),m(lambda x:x[0]*x[1],ds)))
ALL=collections.defaultdict(list)
S={y:load(f'/tmp/q{y}.pkl') for y in(2024,2025,2026)};S['UD']=load('/tmp/qm.pkl')
NAMES=['m '+k[7:] for k in MKS]+['tough run','cold','cold none of 3','hardly runs','star catches','small yards','share trap','last 10','fair','pass ease','pass fav','pass total','pass line','pass last10','rush ease','rush fav','rush total','rush line','rush last10','rec ease','rec fav','rec total','rec line','rec last10','QB rush','TE','RB catching','own price']
def grade(te,trs):
  D_,SL=S[te];TR=[x for t in trs for x in S[t][0]];tag=f"on {te}"
  raw=[max(o['raw'],u['raw'] if u else 0) for k,o,u,q in D_];raw.sort();print(f"  RB {tag} bets {len(D_)} best side worth, middle {raw[len(raw)//2]:.3f}, top 10% {raw[-len(raw)//10]:.3f}, top 1% {raw[-len(raw)//100]:.3f}")
  # how hard to hold the learned part back: chosen inside the training seasons only
  best=None
  for lam in(5,20,60,200,600):
    c=st.mean(ll(S[a][0],pred(S[a][0],fit([x for t in trs if t!=a for x in S[t][0]],1,lam),1)) for a in trs) if len(trs)>1 else 0
    if best is None or c<best[0]:best=(c,lam)
  bT,bF=fit(TR,0,20),fit(TR,1,best[1]);pT,pF=pred(D_,bT,0),pred(D_,bF,1);p0=np.array([min(.97,max(.03,o['f'])) for k,o,u,q in D_])
  print(f"  RB {tag} miss: books {ll(D_,p0):.5f}, by bet type {ll(D_,pT):.5f}, everything learned {ll(D_,pF):.5f} (held back {best[1]})")
  Pk={}
  for nm,p in(('price only',p0),('by bet type',pT),('learned',pF)):
    rows=collections.defaultdict(list);bk=collections.defaultdict(lambda:collections.defaultdict(list))
    for (k,o,u,q),x in zip(D_,p):
      for r,c in((o,x),(u,1-x)):
        if r is None:continue
        v=c*r['dec'];rows[k[0],k[1]].append((v,r));bk[1.03 if v>=1.03 else 1.0 if v>=1 else .97 if v>=.97 else .94 if v>=.94 else 0][k[0],k[2],k[3],k[4],r['s']].append(r['y']*r['dec'])
    Pk[nm]=rows;print(f"  RB {tag} PICKS {nm:12} "+' | '.join(f"{'under .94' if not a else str(a)+'+'} n {len(bk[a])} back {st.mean(st.mean(z) for z in bk[a].values()):.2f}" for a in sorted(bk,reverse=True)))
    for sd in 'ou':
      z=collections.defaultdict(list);[z[r['g'],r['p'],r['mk']].append(r['y']*r['dec']) for v in rows.values() for w,r in v if w>=1 and r['s']==sd]
      if len(z)>30:print(f"  RB {tag} PICKS {nm:12} worth 1+ {'overs' if sd=='o' else 'unders'} n {len(z)} back {st.mean(st.mean(x) for x in z.values()):.2f}")
  for oo in(0,1):
    w='overs' if oo else 'both'
    for z in(2,3,4,5):
      by=collections.defaultdict(list)
      for (k,zz,o2),L in SL.items():
        if zz==z and o2==oo:by[k[0]].append((int(all(y for y,_ in L)),PF[z]*math.prod(d for _,d in L),sum(y for y,_ in L)/z))
      rep(tag,f'{w} {z} today',by)
      for nm,fl in(('price only',0),('by bet type',0),('learned',0),('learned',1.0)):
        by=collections.defaultdict(list)
        for k,P in Pk[nm].items():
          L=slip([x for x in P if not oo or x[1]['s']=='o'],z,fl)
          if L:by[k[0]].append((int(all(r['y'] for r in L)),PF[z]*math.prod(r['dec'] for r in L),sum(r['y'] for r in L)/z))
        rep(tag,f"{w} {z} {nm}{' every leg 1+' if fl else ''}",by)
  return bF
for te in(2024,2025,2026):
  b=grade(te,[t for t in(2024,2025,2026) if t!=te])
print('\n  RB THREE SEASONS TOGETHER, each graded by the other two')
for n,v in ALL.items():print(f"  RB ALL {n:44} days {sum(x[0] for x in v):3} won {100*sum(x[0]*x[1] for x in v)/sum(x[0] for x in v):4.1f}% back {sum(x[0]*x[2] for x in v)/sum(x[0] for x in v):.2f} | by season {' '.join(f'{x[2]:.2f}' for x in v)}")
ALL.clear();print('\n  RB UNDERDOG REAL PRICES, learned from 2024 and 2025 only');grade('UD',[2024,2025])
B=[fit(S[t][0],1,60) for t in(2024,2025,2026)];print('  RB what each season taught, over side, points of chance:')
for i,n in enumerate(NAMES):print(f"  RB LEARN {n:26} "+' '.join(f'{25*b[i]:+5.1f}' for b in B)+('  same way' if len({b[i]>0 for b in B})==1 else ''))
