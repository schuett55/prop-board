"""Both Flex candidates, against the two recordings of January 2, 2027. python tests/test_flexcand.py. The engine's own flex() is read from the file, the page's worth() is run with node."""
import re,os,json,subprocess,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');E=open(R+'/engine.py').read();P=open(R+'/index.html').read()
A='4:[7.2,1.4]' in P;B='mx=Math.max(mx,y)' in P;bad=0
def ok(n,c):
  global bad;bad+=not c;print('ok  ' if c else 'BAD ',n)
def eng(PP):
  N=dict(PP=PP,BASE={2:3.5,3:6.5,4:12,5:20});exec(E[E.index('FLEX={3:(3,1)'):E.index('# --- what a slip')],N);return N['flex']
J=P[P.index('function worth('):P.index('// Slip comparison (look')]
def page(L,F,bo=0):
  js='const FLEX=%s,BASE={2:3.5,3:6.5,4:12,5:20},mu=(d,s)=>d.x,odds=L=>({p:L.reduce((a,x)=>a*x.d.f,1),hit:false});%s;console.log(JSON.stringify(worth(%s,1,%s)))'%(F,J,json.dumps([dict(d=dict(x=x,f=f),s='o') for x,f in L]),bo);return json.loads(subprocess.check_output(['node','-e',js]))
U=re.search(r'F:(\{3:\[3\.25.*?\]\})',P)[1];cut=lambda v:int(v*100+1e-9)/100
ov=[1.04,.91,.95];four=ov+[1.0];un=[.91,1.04,1.04]
w=page([(x,.5) for x in four],U);ok(f"4 legs all hit: {cut(w['full'])}",cut(w['full'])==(6.47 if A else 5.39))
for X in(ov,un):ok('3 legs all hit as on the screen',cut(page([(x,.5) for x in X],U)['full'])==(2.92 if X==ov else 3.19))
if B:
  for X,m in((ov,1.07),(four,1.38),(un,1.17)):ok(f'miss one, up to {m}',cut(page([(x,.5) for x in X],U)['mx'])==m)
# the average on a miss, worked out here leg by leg with different chances
L=[(1.2,.4),(.8,.6),(1.0,.5),(.95,.55)];w=page(L,U,.25);full=(7.2 if A else 6);p=1;q=[]
for x,f in L:full*=x;p*=f
for j in range(4):
  c=1-L[j][1];v=1.4
  for i,(x,f) in enumerate(L):
    if i!=j:c*=f;v*=x if B else min(1,x)
  q.append((c,v))
b=lambda v:v+max(0,v-1)*.25;ok('the average with a 25% boost',abs(w['W']-(p*b(full)+sum(c*b(v) for c,v in q)))<1e-9);ok('chance to miss exactly one',abs(w['pm']-sum(c for c,_ in q))<1e-9)
def s(d,r,X):return dict(date=d,legs=[dict(r=a,x=x) for a,x in zip(r,X)])
W=['won']*4;f=eng(0)
ok('Record, an old 4 leg win stays at 6',abs(f(s('2027-01-01',W,[1]*4))[1]-12)<1e-9);ok('Record, a new one',abs(f(s('2027-01-02',W,[1]*4))[1]-(14.4 if A else 12))<1e-9)
M=['lost','won','won','won'];X=[.9,1.2,1,.95]
ok('Record, an old miss stays as it was',abs(f(s('2027-01-01',M,X))[1]-2*1.4*.95)<1e-9);ok('Record, a new miss',abs(f(s('2027-01-02',M,X))[1]-2*1.4*.95*(1.2 if B else 1))<1e-9)
ok('a leg that missed never counts',f(s('2027-01-02',['lost','won','won','won'],[5,1,1,1]))==f(s('2027-01-02',M,[.1,1,1,1])))
ok('two misses pay nothing',f(s('2027-01-02',['lost','lost','won','won'],X))[1]==0);ok('a void makes it a 3 leg Flex',abs(f(s('2027-01-02',['void','won','won','won'],X))[1]-2*3.25*1.2*.95)<1e-9);ok('not graded yet: nothing',f(s('2027-01-02',['','won','won','won'],X)) is None)
g=eng(1);ok('PrizePicks untouched',g(s('2027-01-02',W,[1]*4))==(0,12) and g(s('2027-01-02',M,[1]*4))==(1,3) and '4:[6,1.5],5:[10,2,.4]' in P)
print('FLEX CANDIDATES',dict(base=A,miss=B),'failed',bad);sys.exit(bool(bad))
