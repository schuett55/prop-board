"""The review he asked for, Dec 28, 2026: main slips, the bigger bet 2 and the Hail Mary side by side on 2024, 2025, 2026 and Underdog's month. Next to every result, what the sportsbooks' own chances promised. Totals only. python exam.py"""
import os,sys,subprocess,pickle
H=os.path.dirname(os.path.abspath(__file__))
# 1. the Hail Mary's possible legs, by season: rulecheck's season loader with check.py's long shot part
S0=open(H+'/rulecheck.py').read();i=S0.index("T=open('twoleg.py').read()")
HM=S0[:i].replace("'rulecheck.py',str(Y)]","'hmexam_.py',str(Y)]")+'''
SRC=open('check.py').read();j=SRC.index("  D=DH\\n");SRC=SRC[:j]+"""  D=DH
  import pickle
  K_=('g','b','p','mk','d','dec','f','y','l','pos','t','rk','n','hh','h','own','gm','td','ru','raw','cold','tp')
  pickle.dump(({k:[{x:r.get(x) for x in K_} for r in v] for k,v in D.items()},{(k,z,s):[(r['y'],r['dec'],r['f'],r['td']) for r in L] for k,q in D.items() for z in(3,4,5) for s in(2,3) for L in hm(q,z,s)}),open(os.environ['HMX'],'wb'));print('  EX rows',sum(map(len,D.values())));sys.exit()
else:
  pass
"""
SRC=SRC.replace("def everything(tag):","def everything(tag):\\n  return\\ndef everything_old(tag):",1)
os.chdir(W);sys.argv=['check.py','season'];exec(compile(SRC,W+'/check.py','exec'),dict(__name__='__main__',__file__=W+'/check.py'))
'''
open(H+'/hmexam_.py','w').write(HM);HX={}
for y in(2024,2025,2026):
  f=f'/tmp/hm{y}.pkl';r=subprocess.run([sys.executable,'hmexam_.py',str(y)],env=dict(os.environ,HMX=f),capture_output=True,text=True)
  if os.path.exists(f):HX[y]=pickle.load(open(f,'rb'));print('EX Hail Mary',y,'days',len({k[0] for k in HX[y][0]}),'legs',sum(map(len,HX[y][0].values())))
  else:print('EX FAILED',y,r.stdout[-300:],r.stderr[-900:])
# 2. everything rebuild6.py loads
R6=open(H+'/rebuild6.py').read();exec(compile(R6[:R6.index("BK=sorted({k[1] for t in T3")],'rebuild6.py','exec'))
def summ(n,X):  # X: (season,day)->[(won,pay,promised chance)]
  o=[]
  for nm,f in(('2024',lambda k:k[0]==2024),('2025',lambda k:k[0]==2025),('2026',lambda k:k[0]==2026),('ALL 3',lambda k:k[0]!='UD'),('UD',lambda k:k[0]=='UD')):
    K=[k for k in X if f(k)]
    if len(K)<4:o.append(f'{nm} few ({len(K)})');continue
    m=lambda g,Q:st.mean(st.mean(g(a) for a in X[k]) for k in Q);b=sorted(m(lambda a:a[0]*a[1],rnd.choices(K,k=len(K))) for _ in range(400))
    o.append(f"{nm} ({len(K)}) won {100*m(lambda a:a[0],K):.1f} said {100*m(lambda a:a[2],K):.1f} pays {m(lambda a:a[1],K):.1f}x back {m(lambda a:a[0]*a[1],K):.2f} said {m(lambda a:a[2]*a[1],K):.2f}"+(f" [{b[20]:.2f} {b[-21]:.2f}]" if nm=='ALL 3' else ''))
  print(f'  EX {n:34}',' | '.join(o))
ch=lambda r:r['f'] if 'f' in r else None
def build_(z,rule,score=lambda r:r['raw'],two=False):
  X=collections.defaultdict(list)
  for te in T3+('UD',):
    P=collections.defaultdict(list)
    for k,o,u,q in S[te][0]:
      for r in(o,u):
        if r and rule(r):P[k[0],k[1]].append((score(r),r))
    for (d,b),Z in P.items():
      if two and len(NG[te][d])<2:continue
      L=slip(Z,z)
      if L and(not two or len({r['g'] for r in L})>1):X[te,d].append((int(all(r['y'] for r in L)),(.9 if len({r['g'] for r in L})<z else 1)*PF[z]*math.prod(r['dec'] for r in L),math.prod(r['f'] for r in L)))
  return X
up=lambda r:(u_(r) or r['mk']=='player_pass_yds') and not(r['mk']=='player_receptions' and r['l']<=.5)
P97=lambda r:up(r) and r['raw']>=.97 and r['dec']<1.95
NI=lambda r:r['mk']!='player_pass_interceptions'
def leg(n,f):
  A=[];o=[]
  for te in T3+('UD',):
    z=collections.defaultdict(list)
    for k,a,b,q in S[te][0]:
      for r in(a,b):
        if r and f(r):z[r['g'],r['p'],r['mk'],r['s']].append(r)
    v=[(k[0],st.mean(r['y'] for r in x),st.mean(r['f'] for r in x),st.mean(1/r['dec'] for r in x),st.mean(r['y']*r['dec'] for r in x)) for k,x in z.items()]
    if te!='UD':A+=v
    o.append(f"{te} ({len(v)}) hit {100*st.mean(x[1] for x in v):.1f} back {st.mean(x[4] for x in v):.2f}" if len(v)>19 else f'{te} few ({len(v)})')
  C=collections.defaultdict(list);[C[x[0]].append(x[4]) for x in A];c=[(sum(v),len(v)) for v in C.values()];b=sorted((lambda s:sum(p for p,_ in s)/sum(q for _,q in s))(rnd.choices(c,k=len(c))) for _ in range(400))
  print(f"  EX LEG {n:32} all 3 ({len(A)}) said {100*st.mean(x[2] for x in A):.1f} needed {100*st.mean(x[3] for x in A):.1f} hit {100*st.mean(x[1] for x in A):.1f} back {st.mean(x[4] for x in A):.3f} [{b[20]:.2f} {b[-21]:.2f}] |",' | '.join(o))
print('\nEX 1 LEGS');leg('picky: unders + pass yds .97+',P97);leg('picky without interceptions',lambda r:P97(r) and NI(r));leg('  its unders',lambda r:P97(r) and NI(r) and u_(r));leg('  its pass yards overs',lambda r:P97(r) and o_(r));leg('  interception unders',lambda r:P97(r) and not NI(r));leg('all other overs .97+',lambda r:o_(r) and r['mk']!='player_pass_yds' and r['raw']>=.97 and r['dec']<1.95)
B2=lambda r:u_(r) and NI(r) and r['mk']!='player_receptions' and r['f']>=.56 and r['raw']>=.93
leg('bigger bet legs',B2)
print('\nEX 2 MAIN SLIPS');
for z in(3,4,5):summ(f'{z} picky',build_(z,P97));summ(f'{z} picky, no interceptions',build_(z,lambda r:P97(r) and NI(r)));line(f'{z} today',days(z,None,0));line(f'{z} today overs only',days(z,None,1))
print('\nEX 3 THE BIGGER BET');summ('2 bigger bet',build_(2,B2,two=True));summ('2 bigger bet, any 2 books day',build_(2,lambda r:B2(r) and r['raw']>=.95,two=True))
print('\nEX 4 HAIL MARY, overs at 40 to 50% and touchdowns')
def hx(n,z,f):
  X=collections.defaultdict(list)
  for y,(D,L0) in HX.items():
    for k,q in D.items():
      L=f(y,k,q,z)
      if L:X[y,k[0]].append((int(all(a[0] for a in L)),PF[z]*math.prod(a[1] for a in L),math.prod(a[2] for a in L)))
  summ(f'HM {z} {n}',X)
def pick(rule,score):
  def f(y,k,q,z):
    C=sorted((r for r in q if rule(r)),key=lambda r:-score(r));bp={}
    for r in C:bp.setdefault((r['p'],r['mk']),r)
    L=slip([(score(r),dict(r,s='o')) for r in bp.values()],z);return [(r['y'],r['dec'],r['f']) for r in L] if L else None
  return f
bado=lambda r:r['ru'] or r['cold'] or r['tp'] or r['mk']=='player_receptions' and r['l']>=5.5
for z in(3,4,5):
  hx('as the app does it',z,lambda y,k,q,z:HX[y][1].get((k,z,3)));hx('without its touchdown spots',z,lambda y,k,q,z:HX[y][1].get((k,z,2)));hx('no touchdowns, reasons, price',z,pick(lambda r:not r['td'] and r['own'] and r['raw']>=.9 and not bado(r),lambda r:r['raw']));hx('best price only, no TDs',z,pick(lambda r:not r['td'] and r['raw']>=.9 and not bado(r),lambda r:r['raw']));hx('worth .97+, no TDs',z,pick(lambda r:not r['td'] and r['raw']>=.97 and not bado(r),lambda r:r['raw']));hx('touchdowns only, best price',z,pick(lambda r:r['td'],lambda r:r['raw']))
def hleg(n,f):
  o=[]
  for y,(D,_) in HX.items():
    z=collections.defaultdict(list);[z[r['g'],r['p'],r['mk'],r['l']].append(r) for q in D.values() for r in q if f(r)];v=list(z.values())
    if len(v)>19:o.append(f"{y} ({len(v)}) said {100*st.mean(r['f'] for x in v for r in x):.1f} hit {100*st.mean(st.mean(r['y'] for r in x) for x in v):.1f} back {st.mean(st.mean(r['y']*r['dec'] for r in x) for x in v):.2f}")
  print(f'  EX HM LEG {n:34}',' | '.join(o))
for n,f in(('all overs 40 to 50%',lambda r:not r['td']),('  with a reason',lambda r:not r['td'] and r['own']),('  no reason',lambda r:not r['td'] and not r['own']),('  2+ reasons',lambda r:not r['td'] and r['own']+r['gm']>1),('  worth .97+',lambda r:not r['td'] and r['raw']>=.97),('  went over in 5+ of 10',lambda r:not r['td'] and r['h']>=5),('  pass yards',lambda r:r['mk']=='player_pass_yds'),('touchdowns 35 to 55%',lambda r:r['td']),('  scored in 4+ of 10',lambda r:r['td'] and r['h']>=4),('  the saved spot, 2 to 2.6x',lambda r:r['td'] and r['h']>=4 and 2<=r['dec']<=2.6)):hleg(n,f)
print('\nEX 5 A LONG SHOT FROM THE SAME GOOD LEGS (unders and pass yards overs), bigger prices')
for z in(3,4,5):
  for lo,hi,fl in((1.95,2.6,.95),(1.95,2.6,.97),(1.7,2.6,.97)):summ(f'{z} at {lo} to {hi}x, {fl}+',build_(z,lambda r:up(r) and NI(r) and r['raw']>=fl and lo<=r['dec']<hi))
