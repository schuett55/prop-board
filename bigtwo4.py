"""The bigger bet 2, every kind Underdog has in one pool, touchdowns too, no interceptions since Underdog has none (his question, Dec 28, 2026): a kind gets in when it held in the other seasons, overs too, and what the days with only catches unders are worth. Totals only. python bigtwo4.py"""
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
T3=(2024,2025,2026)
def cell(f,te):
  z=collections.defaultdict(list)
  for k,o,u,q in S[te][0]:
    for r in(o,u):
      if r and f(r):z[r['g'],r['p'],r['mk'],r['s']].append((r['y']*r['dec'],r['y'],1/r['dec']))
  v=[(k[0],st.mean(a for a,_,_ in x),st.mean(b for _,b,_ in x),st.mean(c for _,_,c in x)) for k,x in z.items()];return v
def row(n,f,least=25):
  A=[];o=[]
  for te in T3:
    v=cell(f,te);A+=v;o.append(f"{te} {st.mean(x[1] for x in v):.2f} ({len(v)})" if len(v)>=least else f"{te} few ({len(v)})")
  v=cell(f,'UD');ud=f"{st.mean(x[1] for x in v):.2f} ({len(v)})" if len(v)>=least else f"few ({len(v)})"
  if len(A)<60:return
  C=collections.defaultdict(lambda:[0,0]);[(C[x[0]].__setitem__(0,C[x[0]][0]+x[1]),C[x[0]].__setitem__(1,C[x[0]][1]+1)) for x in A];c=list(C.values());b=sorted((lambda s:sum(p for p,_ in s)/sum(q for _,q in s))(rnd.choices(c,k=len(c))) for _ in range(300))
  print(f"  RB CELL {n:50} all {len(A):5} hit {100*st.mean(x[2] for x in A):.1f} needed {100*st.mean(x[3] for x in A):.1f} back {st.mean(x[1] for x in A):.2f} [{b[15]:.2f} to {b[-16]:.2f}] | {' '.join(o)} | UD {ud}")
u_=lambda r:r['s']=='u';o_=lambda r:r['s']=='o'
def bad(r):return r['few'] or r['mk']=='player_receptions' and r['l']>=5.5
def shift(trs):  # how far overs run from the books' chance by bet type, from these seasons only
  A=collections.defaultdict(list)
  for t in trs:
    z=collections.defaultdict(list)
    for k,o,u,q in S[t][0]:z[k[2],k[3],k[4]].append(o['y']-o['f'])
    for (g,p,m),v in z.items():A[m].append(st.mean(v));A['all'].append(st.mean(v))
  b0=st.mean(A['all']);return {m:(sum(A[m])+400*b0)/(len(A[m])+400) for m in MKS},b0
SH={t:shift([x for x in T3 if x!=t]) for t in T3};SH['UD']=shift([2024,2025]);print('  RB overs run under the books by',{str(t):round(100*SH[t][1],2) for t in SH},'points');print('  RB by bet type, from all three',{m[7:]:round(100*v,1) for m,v in shift(T3)[0].items()})
def rec(te,cap,strict=1,trap=1,overs=0,side=1,unders=0,w=1,floor=0):
  b=SH[te][0]
  def f(r):
    if r['dec']>=cap or r['raw']<floor:return None
    if o_(r):return None if unders or trap and bad(r) else r['raw']+w*b[r['mk']]*r['dec']
    return None if overs else r['raw']-side*w*b[r['mk']]*r['dec']
  return f
NG={}
for te in T3+('UD',):
  g=collections.defaultdict(set);[g[k[0]].add(k[2]) for k,*_ in S[te][0]];NG[te]=g
def days(z,mk_,only=None):
  R={}
  for te in T3+('UD',):
    by=collections.defaultdict(list)
    c=lambda d:.9 if len(NG[te][d])<z else 1
    if mk_ is None:
      for (k,zz,o2),L in S[te][1].items():
        if zz==z and o2==only:by[k[0]].append((int(all(y for y,_ in L)),c(k[0])*PF[z]*math.prod(d for _,d in L)))
    else:
      f=mk_(te);P=collections.defaultdict(list)
      for k,o,u,q in S[te][0]:
        for r in(o,u):
          if r:
            v=f(r)
            if v is not None:P[k[0],k[1]].append((v,r))
      for k,X in P.items():
        L=slip(X,z)
        if L:by[k[0]].append((int(all(r['y'] for r in L)),c(k[0])*PF[z]*math.prod(r['dec'] for r in L)))
    for d,x in by.items():R[te,d]=(st.mean(a*b for a,b in x),st.mean(a for a,_ in x),len(NG[te][d]))
  return R
def show(n,A,B):
  o=[]
  for nm,f in(('2024+2025',lambda k,g:k[0] in(2024,2025)),('2026',lambda k,g:k[0]==2026),('all 2+ games',lambda k,g:k[0]!='UD' and g>1),('all 1 game',lambda k,g:k[0]!='UD' and g<2),('UD',lambda k,g:k[0]=='UD')):
    K=[k for k in A if k in B and f(k,A[k][2])]
    if len(K)<5:continue
    D=[B[k][0]-A[k][0] for k in K];b=sorted(st.mean(rnd.choices(D,k=len(D))) for _ in range(600))
    o.append(f"{nm} ({len(K)}) {100*st.mean(A[k][1] for k in K):.0f}%/{st.mean(A[k][0] for k in K):.2f} to {100*st.mean(B[k][1] for k in K):.0f}%/{st.mean(B[k][0] for k in K):.2f} diff [{b[30]:+.2f} {b[-31]:+.2f}]")
  print(f"  RB PAIR {n:34}",' | '.join(o))

def line(n,R):
  o=[]
  for nm,f in(('2024',lambda k:k[0]==2024),('2025',lambda k:k[0]==2025),('2026',lambda k:k[0]==2026),('all 3',lambda k:k[0]!='UD'),('UD',lambda k:k[0]=='UD')):
    K=[k for k in R if f(k)]
    if len(K)<4:o.append(f'{nm} few ({len(K)})');continue
    b=sorted(st.mean(R[k][0] for k in rnd.choices(K,k=len(K))) for _ in range(500));o.append(f"{nm} ({len(K)}) {100*st.mean(R[k][1] for k in K):.0f}%/{st.mean(R[k][0] for k in K):.2f}"+(f" [{b[25]:.2f} {b[-26]:.2f}]" if nm=='all 3' else ''))
  print(f"  RB LINE {n:38}",' | '.join(o))

def okk(r,side,cap):
  if r['dec']>=cap or o_(r) and bad(r):return False
  return side=='any' or side=='u' and u_(r) or side=='up' and (u_(r) or r['mk']=='player_pass_yds') or side=='o' and o_(r)
def picky(z,side='up',floor=.97,cap=1.95,order=0,over=0,tax=0,books=None,cnt=0,maxcap=None):
  R={};seed=random.Random(11)
  for te in T3+('UD',):
    by=collections.defaultdict(list);P=collections.defaultdict(list)
    for k,o,u,q in S[te][0]:
      if books and te!='UD' and k[1] not in books:continue
      for r in(o,u):
        if r is None:continue
        v=r['raw']+(SH[te][0][r['mk']]*r['dec'] if tax and o_(r) else 0)
        if v>=floor and okk(r,side,cap):P[k[0],k[1]].append((seed.random() if order else v,r))
        elif over and o_(r) and not bad(r) and r['dec']<cap and v>=over:P[k[0],k[1]].append((v-5,r))
    for k,X in P.items():
      if over:
        O=sorted((x for x in X if o_(x[1])),key=lambda x:-(x[0]%5 if x[0]<0 else x[0]));U=[x for x in X if u_(x[1])]
        if not O:continue
        X=[(99,O[0][1])]+U
        L=slip(X,z)
        if L and not any(o_(r) for r in L):L=None
      else:L=slip([x for x in X if x[0]>-1],z)
      if L and(z>2 or len({r['g'] for r in L})>1):by[k[0]].append((int(all(r['y'] for r in L)),(.9 if len({r['g'] for r in L})<z else 1)*PF[z]*math.prod(r['dec'] for r in L)))
    for d,x in by.items():R[te,d]=(st.mean(a*b for a,b in x),st.mean(a for a,_ in x),len(NG[te][d]))
  return R
def cmp_(n,A,B):  # days today had a slip too, the two seasons nobody tuned on
  K=[k for k in A if k in B and k[0] in(2024,2025)];D=[B[k][0]-A[k][0] for k in K];b=sorted(st.mean(rnd.choices(D,k=len(D))) for _ in range(800));print(f"  RB SAME {n:34} fresh days {len(K)}: {st.mean(A[k][0] for k in K):.2f} to {st.mean(B[k][0] for k in K):.2f}, difference [{b[40]:+.2f} {b[-41]:+.2f}]")

def likely(z,lo,hi,floor,side,cap=9,rank='v'):
  R={}
  for te in T3+('UD',):
    by=collections.defaultdict(list);P=collections.defaultdict(list)
    for k,o,u,q in S[te][0]:
      for r in(o,u):
        if r is None:continue
        c=r['f'] if o_(r) else r['f'] if r.get('cs') else r['f']
        if lo<=c<hi and r['raw']>=floor and okk(r,side,cap):P[k[0],k[1]].append((r['raw'] if rank=='v' else c,r))
    for k,X in P.items():
      L=slip(X,z)
      if L and len({r['g'] for r in L})>=min(z,2):by[k[0]].append((int(all(r['y'] for r in L)),PF[z]*math.prod(r['dec'] for r in L)*(.9 if len({r['g'] for r in L})<z else 1)))
    for d,x in by.items():R[te,d]=(st.mean(a*b for a,b in x),st.mean(a for a,_ in x),len(NG[te][d]),st.mean(b for _,b in x))
  return R

U='https://github.com/nflverse/nflverse-data/releases/download/';FT={}
CO=['game_id','game_date','posteam','defteam','qtr','yardline_100','score_differential','rusher_player_id','receiver_player_id','passer_player_id','rush_attempt','pass_attempt','sack','qb_kneel','qb_scramble','two_point_attempt','yards_gained','rushing_yards','receiving_yards','complete_pass','qb_dropback']
H=collections.defaultdict(lambda:collections.defaultdict(dict))  # name -> key -> date -> value
for Y in T3:
  p=pd.read_parquet(U+f'pbp/play_by_play_{Y}.parquet',columns=CO);p=p[p.posteam.notna()&(p.two_point_attempt!=1)].copy();p['d']=p.game_date.astype(str).str[:10]
  ro=pd.read_parquet(U+f'rosters/roster_{Y}.parquet').drop_duplicates('gsis_id').set_index('gsis_id').position.to_dict()
  ru=p[(p.rush_attempt==1)&(p.qb_kneel!=1)&p.rusher_player_id.notna()].assign(i=lambda x:x.rusher_player_id,y=lambda x:x.rushing_yards.fillna(0));re_=p[(p.pass_attempt==1)&p.receiver_player_id.notna()].assign(i=lambda x:x.receiver_player_id,y=lambda x:x.receiving_yards.fillna(0));pa=p[(p.pass_attempt==1)&(p.sack!=1)&p.passer_player_id.notna()].assign(i=lambda x:x.passer_player_id,y=lambda x:x.yards_gained.fillna(0))
  sn=p[(p.qb_dropback==1)|(p.rush_attempt==1)]
  for g,x in(('rush',ru),('rec',re_),('pass',pa)):
    x=x.assign(rz=(x.yardline_100<=20)*1.,ten=(x.yardline_100<=10)*1.,q1=(x.qtr==1)*1.,h1=(x.qtr<=2)*1.,q4=(x.qtr>=4)*1.,up=(x.score_differential>=7)*1.,dn=(x.score_differential<=-7)*1.,y1=x.y*(x.qtr<=2),n=1.,pos=x.i.map(ro))
    c=['n','y','y1','rz','ten','q1','h1','q4','up','dn'];P_=x.groupby(['i','posteam','d'])[c].sum();T_=x.groupby(['posteam','d'])[c].sum();O_=x.groupby(['defteam','d'])[c].sum();OP=x.groupby(['defteam','pos','d'])[c].sum()
    for (i,t,d),v in P_.iterrows():
      for k in c:H[g,'p',k][i][d]=v[k]
      for k in('n','rz','ten','q1','h1'):H[g,'pt',k][i][d]=T_.loc[(t,d),k]
    for (t,d),v in T_.iterrows():
      for k in c:H[g,'t',k][t][d]=v[k]
    for (t,d),v in O_.iterrows():
      for k in c:H[g,'o',k][t][d]=v[k]
    for (t,q_,d),v in OP.iterrows():
      for k in('n','y','rz','h1','y1'):H[g,'op',k][t,q_][d]=v[k]
  for (t,d),x in sn.groupby(['posteam','d']):
    H['s','t','plays'][t][d]=len(x);H['s','t','plays1'][t][d]=(x.qtr<=2).sum();H['s','t','rz'][t][d]=(x.yardline_100<=20).sum();H['s','t','run1'][t][d]=((x.qtr<=2)&(x.rush_attempt==1)).sum()/max(1,(x.qtr<=2).sum());H['s','t','run2'][t][d]=((x.qtr>2)&(x.rush_attempt==1)).sum()/max(1,(x.qtr>2).sum());H['s','t','lead'][t][d]=x[x.qtr<=2].score_differential.mean()
  for (t,d),x in sn.groupby(['defteam','d']):H['s','o','plays'][t][d]=len(x);H['s','o','rz'][t][d]=(x.yardline_100<=20).sum();H['s','o','run1'][t][d]=((x.qtr<=2)&(x.rush_attempt==1)).sum()/max(1,(x.qtr<=2).sum());H['s','o','run2'][t][d]=((x.qtr>2)&(x.rush_attempt==1)).sum()/max(1,(x.qtr>2).sum())
  gd=p.drop_duplicates('game_id').set_index('game_id').d.to_dict();opp={};[opp.update({(a,d):b}) for a,b,d in p[['posteam','defteam','d']].drop_duplicates().itertuples(index=False)];FT.setdefault('opp',{}).update(opp)
  sc=pd.read_parquet(U+f'snap_counts/snap_counts_{Y}.parquet');rk_=pd.read_parquet(U+f'rosters/roster_{Y}.parquet').drop_duplicates('gsis_id');px=dict(zip(rk_.pfr_id,rk_.gsis_id)) if 'pfr_id' in rk_ else {}
  for r in sc.itertuples():
    if px.get(r.pfr_player_id) and r.game_id in gd:H['s','p','snap'][px[r.pfr_player_id]][gd[r.game_id]]=r.offense_pct
  print('  RB loaded',Y,len(p),'snaps matched',sum(1 for r in sc.pfr_player_id if px.get(r)),'of',len(sc))
def last(k,key,d,n=8,least=4,L0=None):
  v=[x for a,x in sorted(H[k].get(key,{}).items()) if a<d and int(d[:4])*12+int(d[5:7])-int(a[:4])*12-int(a[5:7])<6];return v[-n:] if len(v)>=least else None
mean=lambda v:None if not v else sum(v)/len(v)
def div(a,b):return None if a is None or b is None or not sum(b) else sum(a)/sum(b)
def feat(r):
  g=grp(r['mk']);i,d,t=r['p'],r['d'],r['t'];o=FT['opp'].get((t,d));F={}
  P=lambda k:last((g,'p',k),i,d);Q=lambda k:last((g,'pt',k),i,d);n=P('n')
  F['his share of the work']=div(n,Q('n'));a,b=last((g,'p','n'),i,d,3),last((g,'pt','n'),i,d,3);F['share going up lately']=None if F['his share of the work'] in(None,0) or a is None else (div(a,b) or 0)/F['his share of the work']
  s_=last(('s','p','snap'),i,d);F['snaps']=mean(s_);z=last(('s','p','snap'),i,d,3);F['snaps going up lately']=mean(z)/mean(s_) if s_ and z and mean(s_) else None
  F['share of the red zone work']=div(P('rz'),Q('rz'));F['share inside the 10']=div(P('ten'),Q('ten'));F['red zone part of his work']=div(P('rz'),n)
  F['1st quarter part of his work']=div(P('q1'),n);F['1st half part of his work']=div(P('h1'),n);F['4th quarter part of his work']=div(P('q4'),n);F['1st half part of his yards']=div(P('y1'),P('y'));F['work while ahead by 7+']=div(P('up'),n);F['work while behind by 7+']=div(P('dn'),n);F['yards a touch']=div(P('y'),n)
  S_=lambda k:mean(last(('s','t',k),t,d));O=lambda k:mean(last(('s','o',k),o,d))
  F['his team plays a game']=S_('plays');F['his team red zone plays']=S_('rz');F['his team runs, 1st half']=S_('run1');F['his team runs, 2nd half']=S_('run2');F['his team lead, 1st half']=S_('lead')
  F['plays the defense faces']=O('plays');F['red zone plays the defense faces']=O('rz');F['runs it faces, 1st half']=O('run1');F['runs it faces, 2nd half']=O('run2')
  pk=(o,r['pos']);X=lambda k:last((g,'op',k),pk,d);F['work it gives his position']=mean(X('n'));F['yards it gives his position']=mean(X('y'));F['yards a touch it gives his position']=div(X('y'),X('n'));F['red zone work it gives his position']=mean(X('rz'));F['1st half part of what it gives up']=div(X('h1'),X('n'))
  a,b=F['his share of the work'],mean(last((g,'o','n'),o,d));F['his share times what it faces, against the line']=a*b/max(r['l'],.5) if a and b and r['mk'] in('player_rush_attempts','player_pass_attempts') else None
  a,b=mean(P('y')),F['yards it gives his position'];F['his yards against the line']=a/max(r['l'],1) if a is not None and r['mk'] in('player_rush_yds','player_reception_yds','player_pass_yds') else None
  return F
D=collections.defaultdict(list);C_={}
for te in T3+('UD',):
  z=collections.defaultdict(list)
  for k,o,u,q in S[te][0]:
    for r in(o,u):
      if r and r['raw']>=.95 and r['dec']<1.95 and not(o_(r) and bad(r)):z[r['g'],r['p'],r['mk'],r['s']].append(r)
  for k,v in z.items():
    c=(k[0],k[1],k[2]);C_[c]=C_.get(c) or feat(v[0]);D[te].append(dict(s=k[3],g=grp(k[2]),d=v[0]['d'],F=C_[c],b=st.mean(x['y']*x['dec'] for x in v),y=st.mean(x['y'] for x in v),f=st.mean(x['f'] for x in v),need=st.mean(1/x['dec'] for x in v)))
print('  RB bets with a good price',{str(t):len(v) for t,v in D.items()},'with usage',{str(t):sum(x['F']['his share of the work'] is not None for x in v) for t,v in D.items()})
NM=list(next(iter(C_.values())))
def look(shuf=None,say=0):
  n=0;K=0;out=[]
  for sd in 'uo':
    for g in('rush','rec','pass'):
      for f in NM:
        R=[];ok=1
        for te in T3:
          X=[(x['F'][f],x['b']-1) for x in D[te] if x['s']==sd and x['g']==g and x['F'][f] is not None]
          if len(X)<120:ok=0;break
          if shuf:y=[b for _,b in X];shuf.shuffle(y);X=[(a,b) for (a,_),b in zip(X,y)]
          X.sort(key=lambda q:q[0]);h=len(X)//3;R.append((st.mean(b for _,b in X[:h]),st.mean(b for _,b in X[-h:]),h))
        if not ok:continue
        K+=1;df=[b-a for a,b,_ in R];pool=[sum(r[j]*r[2] for r in R)/sum(r[2] for r in R) for j in(0,1)]
        if (min(df)>.03 or max(df)<-.03) and abs(pool[1]-pool[0])>.06:
          n+=1
          X=sorted((x['F'][f],x['b']) for x in D['UD'] if x['s']==sd and x['g']==g and x['F'][f] is not None);h=len(X)//3;out.append((abs(pool[1]-pool[0]),f"{'under' if sd=='u' else 'over'} {g}: {f}: low third {1+pool[0]:.2f}, high third {1+pool[1]:.2f} | by season {' '.join(f'{1+a:.2f}/{1+b:.2f}' for a,b,_ in R)} | n {sum(r[2] for r in R)} each | UD {st.mean(b for _,b in X[:h]):.2f}/{st.mean(b for _,b in X[-h:]):.2f} ({h})" if h>14 else f'{sd} {g} {f} UD few'))
  if say:
    for _,t in sorted(out,reverse=True):print('  RB HOLDS',t)
  return n,K

PAIRS=[(sd,g) for sd in 'uo' for g in('rush','rec','pass')]
def picks(trs,shuf=None):  # facts that point the same way in every training season, and which end is good. Cut points from training
  K={}
  for sd,g in PAIRS:
    for f in NM:
      R=[]
      for te in trs:
        X=[(x['F'][f],x['b']-1) for x in D[te] if x['s']==sd and x['g']==g and x['F'][f] is not None]
        if len(X)<120:break
        X.sort(key=lambda q:q[0]);h=len(X)//3;R.append((st.mean(b for _,b in X[-h:])-st.mean(b for _,b in X[:h]),X[h][0],X[-h][0]))
      if len(R)==len(trs) and (min(r[0] for r in R)>.03 or max(r[0] for r in R)<-.03) and abs(st.mean(r[0] for r in R))>.06:
        K[sd,g,f]=(1 if R[0][0]>0 else -1,st.mean(r[1] for r in R),st.mean(r[2] for r in R))
  return K
def count(F,sd,g,K):
  n=0
  for (a,b,f),(w,lo,hi) in K.items():
    if a==sd and b==g and F[f] is not None:n+=w if F[f]>=hi else -w if F[f]<=lo else 0
  return n
KS={};tot=collections.defaultdict(list)
for te in T3+('UD',):
  KS[te]=picks([t for t in T3 if t!=te and not(te=='UD' and t==2026)] if te!='UD' else [2024,2025]);print('  RB PICKED for',te,len(KS[te]),'facts')
  for sd,g in PAIRS:
    if not any(a==sd and b==g for a,b,_ in KS[te]):continue
    B=collections.defaultdict(list)
    for x in D[te]:
      if x['s']==sd and x['g']==g:c=count(x['F'],sd,g,KS[te]);B[0 if c<0 else 1 if c==0 else 2 if c<3 else 3].append(x['b']);tot[sd,g,0 if c<0 else 1 if c==0 else 2 if c<3 else 3,'UD' if te=='UD' else 'real'].append(x['b'])
    print(f"  RB LEFTOUT {te} {'under' if sd=='u' else 'over'} {g}: against {st.mean(B[0]) if B[0] else 0:.2f} ({len(B[0])}), even {st.mean(B[1]) if B[1] else 0:.2f} ({len(B[1])}), 1 or 2 for {st.mean(B[2]) if B[2] else 0:.2f} ({len(B[2])}), 3+ for {st.mean(B[3]) if B[3] else 0:.2f} ({len(B[3])})")
for sd,g in PAIRS:
  print(f"  RB LEFTOUT all three {'under' if sd=='u' else 'over'} {g}:",' | '.join(f"{n} {st.mean(tot[sd,g,k,'real']):.2f} ({len(tot[sd,g,k,'real'])})" for k,n in((0,'against'),(1,'even'),(2,'1-2 for'),(3,'3+ for')) if tot[sd,g,k,'real']))
# by hand, the ones that make sense, middle of each season as the cut
def cnt(r):
  c=(r['g'],r['p'],r['mk']);F=C_.get(c)
  if F is None:F=C_[c]=feat(r)
  return F
CN={}
def nudge(te,r):
  k=(te,r['g'],r['p'],r['mk'],r['s'])
  if k not in CN:CN[k]=count(cnt(r),r['s'],grp(r['mk']),KS[te])
  return CN[k]
def pk(z,w=0,need=None,lo=0,floor=.97,side='up',nocatch=0):
  R={}
  for te in T3+('UD',):
    by=collections.defaultdict(list);P=collections.defaultdict(list)
    for k,o,u,q in S[te][0]:
      for r in(o,u):
        if r is None or r['raw']<floor or r['f']<lo or r['mk']=='player_receptions' and (r['l']<=.5 or nocatch) or not okk(r,side,1.95):continue
        c=nudge(te,r) if w or need is not None else 0
        if need is not None and c<need:continue
        P[k[0],k[1]].append((r['raw']+w*max(-3,min(3,c)),r))
    for k,X in P.items():
      L=slip(X,z)
      if L and (z>2 or len({r['g'] for r in L})>1):by[k[0]].append((int(all(r['y'] for r in L)),(.9 if len({r['g'] for r in L})<z else 1)*PF[z]*math.prod(r['dec'] for r in L)))
    for d,x in by.items():R[te,d]=(st.mean(a*b for a,b in x),st.mean(a for a,_ in x),len(NG[te][d]),st.mean(b for _,b in x))
  return R
def go(n,z,**a):
  R=pk(z,**a)
  if len([k for k in R if k[0]!='UD'])>11:line(f'{n} pays {st.mean(v[3] for v in R.values()):.2f}',R)


TDM='''
import os,pickle
exec(open('moves.py').read().split("print('Games',len(U)")[0])
Q=collections.defaultdict(list)
for gid,g in S['g'].items():
  for b_,mk,p,pt,o,u in g['r']:
    if b_!='underdog' and mk.rstrip('+')=='player_anytime_td' and o is not None and (pt is None or pt==.5):Q[gid,key(p)].append(ip(o))
O=[];nm={}
for gid,g in U.items():
  for p,mk,_ in g['r']:
    for t in(TM.get(g['a'].split()[-1]),TM.get(g['h'].split()[-1])):
      w=WHO.get(('nfl',key(p),t))
      if w:nm[gid,w[0]]=(key(p),t)
for x in X:
  if x['mk']!='player_anytime_td':continue
  r=fin(x,'o');k=nm.get((x['g'],x['p']))
  if r and k:
    q=Q.get((x['g'],k[0]),[]);O.append(dict(g=x['g'],d=x['d'],p=x['p'],t=k[1],y=r['y'],dec=r['dec']*BEV,f=st.median(q)*.95 if len(q)>=2 else None,L=x['L'],pos=x['pos']))
pickle.dump(O,open('/tmp/tdm.pkl','wb'));print('ok',len(O))
'''
open('tdm_.py','w').write(TDM);r=subprocess.run([sys.executable,'tdm_.py'],capture_output=True,text=True);print('  RB BIG td month',r.stdout.strip()[-60:] if r.returncode==0 else r.stderr[-700:])
TDR=collections.defaultdict(list)
ip_=lambda a:100/(a+100) if a>0 else -a/(100-a);de_=lambda a:1+(a/100 if a>0 else 100/-a);E_=LY.load();G_=G.set_index('game_id');T_={}
for y in T3:
  d=pd.read_parquet(f'{LY.NV}stats_player/stats_player_week_{y}.parquet')
  for r in d.to_dict('records'):T_[y,int(r['week']),r['player_id']]=r
fx=lambda x:0 if x is None or x!=x else x
GK={}
for te in T3:
  for k,o,u,q in S[te][0]:GK[te,k[0],o['t']]=o['g']
for i,v in E_.items():
  y=int(i[:4]);g=G_.loc[i];B=collections.defaultdict(dict)
  for pid,n,m,bk,l,o,u,t in v:
    if m=='player_anytime_td' and o is not None and pid:B[pid][bk]=o
  for pid,bb in B.items():
    a=T_.get((y,int(g.week),pid))
    if not a:continue
    sc=int(sum(fx(a.get(c)) for c in('rushing_tds','receiving_tds','special_teams_tds'))>0);tm=a.get('team') or a.get('recent_team')
    for bk,o in bb.items():
      rest=[ip_(x) for z,x in bb.items() if z!=bk]
      if len(rest)>=2:
        f=st.median(rest)*.95;TDR[y].append(dict(g=GK.get((y,g.gameday,tm),i),d=g.gameday,b=bk,p=pid,t=tm,y=sc,dec=de_(o),f=f,raw=f*de_(o),mk='player_anytime_td',s='o',l=.5,ru=0,cu=0,cold=0,few=0))
if os.path.exists('/tmp/tdm.pkl'):
  bs={k[1] for k,*_ in S['UD'][0]}
  for r in pickle.load(open('/tmp/tdm.pkl','rb')):
    if r['f']:
      for b_ in bs:TDR['UD'].append(dict(r,b=b_,raw=r['f']*r['dec'],mk='player_anytime_td',s='o',l=.5,few=0))
def one(n,f):
  o=[];A=[]
  for te in T3+('UD',):
    z=collections.defaultdict(list)
    for r in TDR[te]:
      if f(r):z[r['g'],r['p']].append(r)
    v=[(st.mean(r['y']*r['dec'] for r in x),x[0]['y'],st.mean(1/r['dec'] for r in x)) for x in z.values()]
    if te!='UD':A+=v
    o.append(f"{te} "+(f"hit {100*st.mean(x[1] for x in v):.0f} needs {100*st.mean(x[2] for x in v):.0f} {st.mean(x[0] for x in v):.2f} ({len(v)})" if len(v)>9 else f'few ({len(v)})'))
  if A:print(f"  RB BIG TD {n:28} all hit {100*st.mean(x[1] for x in A):.1f} needs {100*st.mean(x[2] for x in A):.1f} back {st.mean(x[0] for x in A):.2f} ({len(A)}) |",' | '.join(o))
one('every one',lambda r:1)
for a,c in((.3,.4),(.4,.5),(.5,.58),(.58,.9)):one(f'chance {a} to {c}',lambda r:a<=r['f']<c);one(f'chance {a} to {c} worth .93+',lambda r:a<=r['f']<c and r['raw']>=.93)
def pool(te,td):
  P=collections.defaultdict(list)
  for k,o,u,q in S[te][0]:
    for r in(o,u):
      if r and r['mk']!='player_pass_interceptions' and not(r['mk']=='player_receptions' and r['l']<=.5) and not(r['s']=='o' and bad(r)):P[k[0],k[1]].append(r)
  if td:
    for r in TDR[te]:P[r['d'],r['b']].append(r)
  return P
PL={(te,td):pool(te,td) for te in T3+('UD',) for td in(0,1)}
def bt(rule,lo=.58,floor=.93,td=1,cap=9,order='raw'):
  R={}
  for te in T3+('UD',):
    by=collections.defaultdict(list)
    for k,X in PL[te,td].items():
      X=[(r[order],r) for r in X if r['raw']>=floor and r['f']>=lo and r['dec']<cap and rule(te,r)];L=slip(X,2)
      if L and len({r['g'] for r in L})>1:by[k[0]].append((int(all(r['y'] for r in L)),math.prod(r['dec'] for r in L)))
    for d,x in by.items():R[te,d]=(st.mean(a*b for a,b in x),st.mean(a for a,_ in x),len(NG[te][d]),st.mean(b for _,b in x))
  return R
def out(n,R):
  if len([k for k in R if k[0]!='UD'])>5:line(f'BIG {n} pays {st.mean(v[3] for v in R.values()):.2f}',R)
nc=lambda te,r:r['s']=='u' and r['mk']!='player_receptions';au=lambda te,r:r['s']=='u';an=lambda te,r:True;pg=lambda te,r:r['s']=='u' or r['mk']=='player_pass_yds'
for lo,fl in((.54,.95),(.54,.97),(.56,.93),(.56,.95),(.56,.97),(.58,.93),(.58,.95),(.58,.97),(.6,.93)):
  for n,ru in(('any kind',an),('any under',au),('any under + pass yards over',pg),('unders no catches',nc)):out(f'{n} {lo}+ {fl}+',bt(ru,lo,fl))
out('any kind, best price, any chance .97+',bt(an,.4,.97));out('any kind, likeliest first .58 .95',bt(an,.58,.95,order='f'))
# like his example: a touchdown that is likely with a yards or catches over from another game
def mix(n,fa,fb):
  R={}
  for te in T3+('UD',):
    by=collections.defaultdict(list)
    for k,X in PL[te,1].items():
      A=sorted((r for r in X if r['mk']=='player_anytime_td' and fa(r)),key=lambda r:-r['raw'])[:1];Bq=sorted((r for r in X if r['mk'] in('player_reception_yds','player_receptions') and r['s']=='o' and fb(r) and (not A or r['g']!=A[0]['g'])),key=lambda r:-r['raw'])[:1]
      if A and Bq:by[k[0]].append((A[0]['y']*Bq[0]['y'],A[0]['dec']*Bq[0]['dec']))
    for d,x in by.items():R[te,d]=(st.mean(a*b for a,b in x),st.mean(a for a,_ in x),2,st.mean(b for _,b in x))
  out(n,R)
mix('TD 50%+ and a catching over',lambda r:r['f']>=.5,lambda r:r['f']>=.5);mix('TD 45%+ and a catching over .95+',lambda r:r['f']>=.45,lambda r:r['f']>=.5 and r['raw']>=.95)
