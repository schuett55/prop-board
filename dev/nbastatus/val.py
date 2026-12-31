import sys;sys.path[:0]=['/tmp/ns','/tmp'];import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):exec(open('/tmp/truth.py').read().split("R=collections.defaultdict(list)")[0])
from inj import lists
for f,m,J,Pl in lists():
  if not Pl or m>max(T(c['changed_at']) for c in C)+600:continue
  S={}
  for p in Pl:S[p['player_name']]=(p['status'] if p['status_source']=='espn' else None,p.get('official_status'))
  X=collections.Counter();ex=[]
  for k,L in P.items():
    L=sorted(L,key=lambda c:c['changed_at'])
    if T(L[0]['changed_at'])>m:continue
    e,et,o,ot,rp=at(L,m);r=(e,o);s=S.get(k)
    X['not on the list, but rebuilt as '+str(r) if s is None and r!=(None,None) else 'ok, gone' if s is None else 'same' if s==r else f'list {s} rebuilt {r}']+=1
  print(f0(m),len(S),X.most_common(14))
L=[c for c in C if c['change_type']=='espn' and c['new_status'] is None];print('espn removed rows',len(L))
print(collections.Counter((c['source'],c['old_status'],c['new_status'],c['new_status_code'],c['change_type']) for c in C if c['new_status'] is None or c['new_status_code'] in('removed','cleared','available')).most_common(12))
