import copy,sys,numpy as np,pandas as pd,earlymove as E
FULL={f'Team{i}':f'T{i}' for i in range(16)};BK=['fanduel','draftkings','betmgm','pinnacle','bovada','caesars'];am=lambda p:round(-100*p/(1-p)) if p>=.5 else round(100*(1-p)/p);T0=pd.Timestamp('2026-10-25T00:00:00Z')
def world(seed,plant=0,late=False):
  g=np.random.default_rng(seed);R=[];tip={};C={};al='abcdefghijklmnop';rate=g.uniform(.3,.8,(16,8));n=0;H={}
  for d in range(65):
    o=list(g.permutation(16))
    for k,(a,h) in enumerate(zip(o[::2],o[1::2])):
      n+=1;gid=f'g{n}';t=T0+pd.Timedelta(days=d,hours=0 if k else -5);tip[gid]=t.timestamp();iso=t.strftime('%Y-%m-%dT%H:%M:%SZ')
      if d>=36 and d<64:
        r=[]
        for q in(a,h):
          for p in range(8):
            mine=np.mean(H.get((q,p),[10]));L=round(mine+g.normal()*1.5)+.5;sig=(mine-L)/(L+1)**.5;pr=float(np.clip(g.normal(.5,.02),.42,.58));mv=plant*sig+g.normal()*.8;up=1 if mv>1 else -1 if mv<-1 else 0
            for b in BK:
              x=pr+g.normal()*.004;y=x+plant*.012*sig+g.normal()*.004;v=lambda f:(am(min(.7,f+.022)),am(min(.7,1-f+.022)));s=[[-70000,L,*v(x)]]
              if g.random()<.9:s.append([-9000,L+up,*v(y)])
              r.append([b,'player_points',f'{al[q]}x {al[p]}y',s])
            if late:r.append(['hardrock','player_points',f'{al[q]}x {al[p]}y',[[-3000,L+9,-110,-110]]]);r+=[[b,'player_points',f'{al[q]}x {al[p]}y',[[-3000,L+9,-110,-110]]] for b in('betway','bet365','espnbet','fanatics','novig','bet99','heritage')]
        C[gid]=dict(t=iso,a=f'City Team{a}',h=f'City Team{h}',r=r)
      for q,w in((a,h),(h,a)):
        for p in range(8):
          if g.random()<.08:continue
          m=float(np.clip(g.normal(27,5),8,40));pt=float(g.poisson(rate[q,p]*m));H.setdefault((q,p),[]).append(pt);R.append(dict(game_id=gid,athlete_id=f'{q}-{p}',athlete_display_name=f'{al[q]}x {al[p]}y',team_abbreviation=f'T{q}',opponent_team_abbreviation=f'T{w}',minutes_real=m,**{c:float(g.integers(1,9)) for c in E.USED}));R[-1]['points']=pt
  return pd.DataFrame(R),tip,C
strip=lambda R:[{k:v for k,v in r.items() if k not in('a2','b2')} for r in R]
b,tip,C=world(1);X=E.Box(b,tip);R,N,Q,age=E.build(C,X,FULL);assert len(R)>2000 and N['used in A']==len(R),N
# 1 nothing after a cutoff changes a signal, and nothing from the tip on changes a price
g=sorted(C,key=lambda k:C[k]['t'])[len(C)//2];cut=E.ts(C[g]['t'])-E.H12;c=b.copy();lt=c.game_id.map(tip)+E.DONE>cut;assert lt.any() and (~lt).any()
for k in('points','minutes_real','field_goals_attempted'):c.loc[lt,k]=c.loc[lt,k]+7
one={g:C[g]};A1=E.build(one,X,FULL)[0];A2=E.build(one,E.Box(c,tip),FULL)[0];assert A1 and str(A1)==str(A2)
z=copy.deepcopy(one);[r[3].append([t,99.5,-110,-110]) for r in z[g]['r'] for t in(0,30)];assert str(E.build(z,X,FULL)[0])==str(A1)
# a game last night that started under 4 hours before the cutoff is not used
q=sorted(tip.values());a=next(iter(A1));L=[x for x in X.G[a['p']] if x['tip']+E.DONE<=cut];assert all(cut-x['tip']>=E.DONE for x in L)
near=dict(tip);last=L[-1]['g'];near[last]=cut-3*3600;f0=X.feat(a['p'],L[-1]['t'],'T0' if L[-1]['t']!='T0' else 'T1',cut)[0];f1=E.Box(b,near).feat(a['p'],L[-1]['t'],'T0' if L[-1]['t']!='T0' else 'T1',cut)[0];assert f0['avg']!=f1['avg']
# 2 who played tonight can not matter: take tonight's box score away
assert str(E.build(one,E.Box(b[b.game_id!=g],tip),FULL)[0])==str(A1)
# 3 a book added late moves nothing that is judged
_,_,D=world(1,late=True);S=E.build(D,X,FULL);assert str(strip(S[0]))==str(strip(R)) and any(x['a2']!=y['a2'] for x,y in zip(S[0],R)) and S[2]['lines where a book joined later']>0
# 4 quotes: missing is missing, never an older price; same books at both ends
s=E.stand;assert s([[-90000,10.5,-110,-110],[-50000,11,-110,-110]],-E.H12) is None and s([[-90000,10.5,-110,-110],[-50000,11.5,-110,None]],-E.H12) is None and s([[-90000,10.5,-110,-110]],-E.H12)[0]==10.5 and s([[-43200,9.5,-110,-110]],-E.H12)[0]==9.5 and s([[-43199,9.5,-110,-110]],-E.H12) is None and s([[0,9.5,-110,-110]],0,True) is None and s([[-90000,10.5,-110,300]],-E.H12) is None
# 4b the two bugs ChatGPT found, and what is next to them
import itertools
one_=lambda *z:s([[-90000,*z]],-E.H12);ok_=one_(10.5,-110,-110);assert ok_ and one_(.5,-110,-110)
for v in(10.25,10.75,.25,10,0,-.5,-10.5,True,None,'10.5',float('nan'),float('inf')):assert one_(v,-110,-110) is None,v
for v in(None,'-110',True,0,99,-99,50,-110.5,float('nan'),float('inf')):assert one_(10.5,v,-110) is None and one_(10.5,-110,v) is None,v
T=[[-90000,10.5,-110,-110],[-80000,10.5,-120,100],[-80000,11.5,-110,-110]];assert all(s(list(x),-E.H12) is None for x in itertools.permutations(T))  # two prices at one second: refused in every order
T[2]=[-80000,10.5,-120,100];assert len({s(list(x),-E.H12) for x in itertools.permutations(T)})==1 and s(T,-E.H12)  # the same price twice is one price
T=[[-90000,10.5,-110,-110],[-90000,11.5,-110,-110],[-80000,12.5,-110,-110]];assert all(s(list(x),-E.H12)[0]==12.5 for x in itertools.permutations(T))  # an older clash does not matter once a later price stands
assert s([[None,10.5,-110,-110],[-90000,10.5,-110,-110]],-E.H12) is None and s([[-90000,10.5,-110]],-E.H12) is None
# 4c nothing that comes in may crash it, and nothing that is not a number may pass
from decimal import Decimal;import random as rnd_
class Odd:
  __hash__=None
  def __eq__(s,o):raise RuntimeError
JUNK=[[10.5],[],{},{'a':1},set(),(10.5,),'10.5',b'1',None,True,False,float('nan'),float('inf'),-float('inf'),10**400,1e300,1j,Decimal('10.5'),np.float64(10.5),np.array([1,2]),Odd(),object(),len]
for j in JUNK:
  for k in range(4):
    z=[-90000,10.5,-110,-110];z[k]=j;assert s([z],-E.H12) is None and s([z],0,True) is None,(k,type(j));w=[-95000,10.5,-110,-110];assert s([w,z],-E.H12) is None and s([z,w],-E.H12) is None  # a bad newest price is missing: the older one is never used in its place
  assert s(j,-E.H12) is None and s([j],-E.H12) is None,type(j)
assert s([],-E.H12) is None and s([[-90000,10.5,-110,-110],[-80000,[10.5],-110,-110],[-70000,11.5,-110,-110]],-E.H12)[0]==11.5  # a bad price that a good one replaced does not matter
g_r=rnd_.Random(9)
for _ in range(20000):
  z=[[g_r.choice([-90000,-80000,-80000,g_r.choice(JUNK)]),g_r.choice([10.5,11.5,g_r.choice(JUNK)]),g_r.choice([-110,120,g_r.choice(JUNK)]),g_r.choice([-110,-130,g_r.choice(JUNK)])] for _ in range(g_r.randint(0,4))];x=s(z,-E.H12);y=s(z[::-1],-E.H12);assert x==y and (x is None or E.half(x[0]) and 0<x[1]<1)
nm=next(r[2] for r in C[g]['r'] if E.key(r[2]) and any(x['p']==a['p'] for x in A1));P=[r for r in C[g]['r'] if r[2]==nm];mk=lambda F:{g:dict(C[g],r=[[b,'player_points',nm,s] for b,s in F.items()])}
base=[-50000,10.5,-110,-110];y=E.build(mk({'fanduel':[base,[-100,10.5,-130,100]],'draftkings':[base,[-100,10.5,-130,100]],'betmgm':[base,[-100,10.5,-130,100]],'bovada':[[-50000,10.5,150,-190],[-100,11.5,-110,-110]]}),X,FULL)
if y[0]:r=y[0][0];assert r['a']==0 and 0<r['b']<8 and y[1]['used in B']==1  # Bovada left the number: out at both ends, so its +150 can't make a move
y=E.build(mk({k:[base,[-100,10.5,-110,None]] if k!='fanduel' else [base] for k in BK[:4]}),X,FULL);assert not y[0] and (y[1]['under 3 panel books left at the end']==1 or any('refused' in k for k in y[1])) and y[2]['missing or not usable at the end']==3
# 5 double names, missing numbers
c=b.copy();o=c[(c.team_abbreviation==L[-1]['t'])&(c.athlete_id!=a['p'])].athlete_id.iloc[0];c.loc[c.athlete_id==o,'athlete_display_name']=b[b.athlete_id==a['p']].athlete_display_name.iloc[0];M=E.build(one,E.Box(c,tip),FULL);assert M[1]['refused: two men with that name on these teams'] and all(r['p'] not in(o,a['p']) for r in M[0])
for v in(np.nan,np.inf,-1.):c=b.copy();c.loc[(c.athlete_id==a['p'])&(c.game_id==L[0]['g']),'rebounds']=v;M=E.build(one,E.Box(c,tip),FULL);assert M[1]['refused: a missing number in his earlier games'] and all(r['p']!=a['p'] for r in M[0])
# 6 scores by hand
P=np.array([[.2,.5,.3]]);assert abs(((P-[[1,0,0]])**2).sum()-(.64+.25+.09))<1e-12
v=np.array([0,0,0,1.,9]);assert abs(E.lad(np.ones((5,1)),v)[0])<1e-3;aa=np.array([1]*20+[0]*50+[-1]*30);assert np.allclose(E.soft(np.ones((1,1)),E.multi(np.ones((100,1)),aa,0)),[[.2,.5,.3]],atol=1e-6)
print('safeguards ok:',len(R),'made-up lines')
# 7 planted found, noise left alone
quiet=lambda *a:None;W=world(5,plant=.9);O=E.study(E.build(W[2],E.Box(W[0],W[1]),FULL)[0],400,quiet);print('planted:',O);assert O['a'] and O['b'] and 'LEAD' in(O['a','own rate'],O['a','season average']) and 'LEAD' in(O['b','own rate'],O['b','season average'])
f=t=0
for sd in range(20,32):
  W=world(sd);O=E.study(E.build(W[2],E.Box(W[0],W[1]),FULL)[0],400,quiet);f+=sum(v in('LEAD','real but too small') for v in O.values() if isinstance(v,str));t+=sum(v is True for v in O.values())
print(f'noise, 12 made-up seasons: {f} of 120 looks off zero, {t} of 24 together');assert f<=4 and t<=2
