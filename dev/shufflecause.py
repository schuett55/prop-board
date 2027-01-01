"""Release 9 and Release 10 build the same board from exactly the same answers and the same clock, off to the side. Publishes nothing, saves nothing. Counts only."""
import subprocess,sys,os,json,glob,csv,collections as C,time,shutil,hashlib
OLD,NEW,HIST=sys.argv[1:4];sh=lambda *a:subprocess.check_call(a);now=int(time.time());cache='/tmp/apicache';shutil.rmtree(cache,ignore_errors=True);os.makedirs(cache);G={}
def git(b,f,o):
  subprocess.check_call(['git','fetch','-q','--depth','1','origin',b]);open(o,'wb').write(subprocess.check_output(['git','show','FETCH_HEAD:'+f]))
git(HIST,'history.json','/tmp/h.json');git('nbabox','nbabox.json','/tmp/nb.json')
SH='''
import pickle as _p,hashlib as _h,os as _o
_api=api;USED=[0]
def api(path,ok404=False,**q):
  f='/tmp/apicache/'+_h.sha256(repr((path,ok404,sorted(q.items()))).encode()).hexdigest()
  if _o.path.exists(f):v,l=_p.load(open(f,'rb'));LEFT[0]=l;return v
  v=_api(path,ok404,**q);_p.dump((v,LEFT[0]),open(f,'wb'));return v
'''
def build(n,sha):
  d='/tmp/b_'+n;sh('git','fetch','-q','--depth','1','origin',sha);sh('git','worktree','add','-q','--detach','--force',d,sha);open(d+'/common.py','a').write(SH)
  for f,a,b in(('run.py','now=datetime.now(timezone.utc)',f'now=datetime.fromtimestamp({now},timezone.utc)'),('engine.py',"NOW=pd.Timestamp.now(tz='UTC')",f"NOW=pd.Timestamp({now},unit='s',tz='UTC')")):
    s=open(f'{d}/{f}').read();assert s.count(a)==1,f;open(f'{d}/{f}','w').write(s.replace(a,b))
  os.makedirs(d+'/history',exist_ok=True);shutil.copy('/tmp/h.json',d+'/history/history.json');shutil.copy('/tmp/nb.json',d+'/history/nbabox.json')
  r=subprocess.run([sys.executable,'run.py'],cwd=d,capture_output=True,text=True);print('SP',n,sha[:7],'built',r.returncode==0,'| answers saved so far',len(os.listdir(cache)))
  if r.returncode:print('SP error',r.stderr[-400:]);sys.exit(1)
  return d
D={n:build(n,s) for n,s in(('r9',OLD),('r9again',OLD),('r10',NEW))}
def load(d,pre):
  W=d+'/work'+pre;J=json.loads(open(W+'/data.js').read()[len('window.BOARD='):-1].replace('<\\/','</'));return J,json.load(open(W+'/log/slips.json'))
LEG=lambda l:tuple(str(l.get(k)) for k in('p','mk','l','s','t'));KEY=lambda r:json.dumps([r.get(k) for k in('p','m','l','t','d')])
a=open(D['r9']+'/engine.py').read();b=open(D['r10']+'/engine.py').read();cut=lambda t:t[t.index('# --- pick slips'):t.index("DATA=dict(lv=LIVE")];x,y=cut(a).split('\n'),cut(b).split('\n');import difflib;dl=[l for l in difflib.unified_diff(x,y,lineterm='',n=0) if l[0] in'+-' and l[:3] not in('+++','---')]
print('EX slip and record code, lines',len(x),len(y),'| lines that differ',len(dl));[print('EX   ',l[:150]) for l in dl[:8]]
OLD_={p:{KEY(r):r for r in load(D['r9'],p)[0]['sports']['nba']['rows']} for p in('','/pp')};json.dump({('1' if p else ''):{k:dict(lg=r['lg'],rk=r.get('rk')) for k,r in v.items()} for p,v in OLD_.items()},open('/tmp/ov.json','w'))
def slips(d,p):return {(s['size'],s.get('k'),s.get('ov')):s for s in load(d,p)[1] if s['sport']=='nba' and s['date']>='2027-01-01' and not s.get('res')}
def variant(n,keys):  # Release 10 with only these inputs put back to what Release 9 had
  d='/tmp/b_'+n;shutil.rmtree(d,ignore_errors=True);shutil.copytree(D['r10'],d,ignore=shutil.ignore_patterns('.git','work'));shutil.copy('/tmp/h.json',d+'/history/history.json');e=open(d+'/engine.py').read();m='# --- pick slips';assert e.count(m)==1
  open(d+'/engine.py','w').write(e.replace(m,"_V=json.load(open('/tmp/ov.json'))['1' if PP else '']\nfor _r in rows['nba']:\n  _o=_V.get(json.dumps([_r.get(k) for k in('p','m','l','t','d')]))\n  if _o:_r.update({k:_o[k] for k in "+repr(keys)+"})\n"+m))
  r=subprocess.run([sys.executable,'run.py'],cwd=d,capture_output=True,text=True);
  if r.returncode:print('EX error',n,r.stderr[-300:]);sys.exit(1)
  return d
base={p:slips(D['r9'],p) for p in('','/pp')};T={'Release 10 as it is':D['r10'],'with the old last 10 games':variant('lg',['lg']),'with the old matchup rank':variant('rk',['rk']),'with both put back':variant('both',['lg','rk'])}
for n,d in T.items():
  for p in('','/pp'):
    z=slips(d,p);c=[k for k in base[p] if k in z and sorted(map(LEG,base[p][k]['legs']))!=sorted(map(LEG,z[k]['legs']))];print('EX',n,'|',p[1:] or 'ud','| slips that differ from Release 9:',len(c),'of',len(base[p]),sorted(c,key=str))
J={n:{KEY(r):r for r in load(D[n],'/pp')[0]['sports']['nba']['rows']} for n in('r9','r10')};BE=.5503
def parts(r,s):
  h=sum(v>r['l'] for v in r['lg'])/len(r['lg']) if r['lg'] else .5;e=0 if not r.get('rk') or r.get('tm') else (31-2*r['rk'])/29;e=min(0,e) if r.get('ns') else e;k=1 if s=='o' else -1;return dict(chance=round(r['f'] if s=='o' else 1-r['f'],3),form=round(.04*k*(h-.5),4),match=round(.037*k*e,4),games=len(r['lg']))
z=slips(D['r10'],'/pp')
n0=0
for k in base['/pp']:
  p,q=base['/pp'][k],z.get(k)
  if not q:continue
  A={LEG(l):l for l in p['legs']};B={LEG(l):l for l in q['legs']}
  if set(A)==set(B):continue
  n0+=1;print('EX slip',n0,'size',k[0]-300,'shuffle',k[1],'Overs only' if k[2] else 'Overs + unders','| chance',p['prob'],'to',q['prob'],'| legs swapped',len(set(A)-set(B)))
  for w,S in(('out',[A[x] for x in A if x not in B]),('in',[B[x] for x in B if x not in A])):
    for l in S:
      f=lambda R:next((r for r in R.values() if (r['p'],r['m'],str(r['l']),r['t'])==(l['p'],l['m'],str(l['l']),l['t'])),None);o,t=f(J['r9']),f(J['r10']);print('EX   ',w,l['mk'],'| before',parts(o,l['s']) if o else None,'| after',parts(t,l['s']) if t else None)
C_=C.Counter()
for k in J['r9']:
  if k in J['r10']:
    o,t=parts(J['r9'][k],'o'),parts(J['r10'][k],'o')
    if o!=t:C_['quarter or half' if any(w in k for w in('1Q','1H','quarter','half')) else 'full game',('form' if o['form']!=t['form'] else '')+(' matchup' if o['match']!=t['match'] else '')+('' if o['form']!=t['form'] or o['match']!=t['match'] else 'games count only')]+=1
mx=max((abs(parts(J['r9'][k],'o')['form']-parts(J['r10'][k],'o')['form'])+abs(parts(J['r9'][k],'o')['match']-parts(J['r10'][k],'o')['match']) for k in J['r9'] if k in J['r10']),default=0)
print('EX PrizePicks NBA lines whose ranking inputs moved',{' / '.join(k):v for k,v in C_.items()},'of',len(J['r9']),'| biggest move in the score',round(mx,4))
