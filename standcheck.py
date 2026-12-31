"""Did the two bugs in stand() touch the one run? Old rule against new on the same saved file. Counts only: no direction, no scores, no results, no requests."""
import collections,gzip,json,subprocess,math,earlymove as E
from common import unlock
def old(seg,at,strictly=False):
  q=[z for z in seg if (z[0]<at if strictly else z[0]<=at)]
  if not q:return None
  t,pt,o,u=max(q,key=lambda z:z[0])
  if not all(isinstance(v,(int,float)) and math.isfinite(v) for v in(t,pt,o,u)) or not pt%1 or min(abs(o),abs(u))<100:return None
  a,z=E.ip(o),E.ip(u);return (pt,a/(a+z),t) if 1<=a+z<1.2 else None
g_=lambda *a:subprocess.run(['git',*a],capture_output=True,check=True).stdout;g_('fetch','-q','--depth','1','origin','clockpast');C=json.loads(gzip.decompress(unlock(json.loads(g_('show','FETCH_HEAD:nba.json')))))
N=collections.Counter();bk=collections.Counter()
for v in C.values():
  P=collections.defaultdict(list);W=collections.defaultdict(set)
  for b,m,p,seg in v['r']:
    if b in E.SKIP or m not in E.PARTS:continue
    k=(E.key(p),m,E.GR.get(b,b));P[k]+=seg;W[k].add((b,p));N['prices in the file']+=len(seg);N['prices on a quarter number']+=sum(E.real(z[1]) and z[1]*2%1!=0 for z in seg);N['prices on a number of zero or below']+=sum(E.real(z[1]) and z[1]<=0 for z in seg);N['prices with a malformed odds']+=sum(not(E.american(z[2]) and E.american(z[3])) for z in seg)
  for k,s in P.items():
    N['book lines']+=1;N['book lines made of more than one feed']+=len(W[k])>1;t=collections.defaultdict(set);[t[z[0]].add(tuple(z[1:])) for z in s];N['book lines with two prices at one second, anywhere']+=any(len(x)>1 for x in t.values())
    for nm,a in(('cutoff',(-E.H12,)),('end',(0,True))):
      x,y=old(s,*a),E.stand(s,*a);N[f'standing price at the {nm}']+=bool(x);N[f'standing price at the {nm} that changes with the fix']+=x!=y
print('SC',json.dumps(dict(N),indent=0).replace(chr(10),' '))
