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
LEG=lambda l:tuple(str(l.get(k)) for k in('id','p','m','l','s','t'))
for pre in('','/pp'):
  X={n:load(d,pre) for n,d in D.items()}
  for other in('r9again','r10'):
    (a,sa),(b,sb)=X['r9'],X[other]
    for sp in('nfl','nba'):
      ra,rb=[{json.dumps([r.get(k) for k in('p','m','l','t','d')]):r for r in J['sports'][sp]['rows']} for J in(a,b)];both=set(ra)&set(rb);F=C.Counter(k for q in both for k in set(ra[q])|set(rb[q]) if k not in('id',) and ra[q].get(k)!=rb[q].get(k))
      ka,kb=[{(s['size'],s.get('k'),s.get('g'),s.get('ov')):s for s in S if s['sport']==sp and s['date']>='2027-01-01' and not s.get('res')} for S in(sa,sb)];z=[q for q in ka if q in kb and sorted(map(LEG,ka[q]['legs']))!=sorted(map(LEG,kb[q]['legs']))]
      sec=[k for k in a['sports'][sp] if k not in('rows',) and a['sports'][sp].get(k)!=b['sports'][sp].get(k)]
      print('SP',pre[1:] or 'ud',sp,'r9 against',other,'| lines',len(ra),len(rb),'in both',len(both),'| fields that differ',dict(F.most_common(12)),'| slips',len(ka),len(kb),'with other legs',len(z),sorted(q[0] for q in z),'| parts that differ',sec[:12])
print('SP requests used',len(os.listdir(cache)))
for pre in('','/pp'):
  (a,_),(b,_)=load(D['r9'],pre),load(D['r10'],pre);K=lambda r:json.dumps([r.get(k) for k in('p','m','l','t','d')]);ra,rb=[{K(r):r for r in J['sports']['nba']['rows']} for J in(a,b)];T=C.Counter();P=C.Counter();Q=C.Counter()
  for q in set(ra)&set(rb):
    x,y=ra[q],rb[q];early=any(w in str(x.get('m')) for w in('1Q','1H','quarter','half'));kind='quarter or half' if early else 'full game';T[kind]+=1;v,w=x.get('v') or [],y.get('v') or []
    if v==w:P[kind,'history the same']+=1
    elif len(w)<len(v):P[kind,'fewer games known']+=1
    elif len(w)>len(v):P[kind,'more games known']+=1
    else:P[kind,f'same count, {sum(i!=j for i,j in zip(v,w))} values differ']+=1
    for k in('f','om','um','n'):Q[k]+=x.get(k)!=y.get(k)
  print('SQ',pre[1:] or 'ud','lines',dict(T),'| player history',{' / '.join(k):n for k,n in P.most_common(14)},'| chance, over price, under price, books that differ',dict(Q))
  def walk(x,y,p,o):
    if type(x)!=type(y):o[p]+=1
    elif isinstance(x,dict):[walk(x.get(k),y.get(k),p+'.'+(str(k) if len(str(k))<14 and p.count('.')<2 else '*'),o) for k in set(x)|set(y)]
    elif isinstance(x,list):
      if len(x)!=len(y):o[p+f' length {len(x)} to {len(y)}']+=1
      else:[walk(i,j,p+'[]',o) for i,j in zip(x,y)]
    elif x!=y:o[p]+=1
  for s in('rec','hot'):
    o=C.Counter();walk(a['sports']['nba'].get(s),b['sports']['nba'].get(s),s,o);print('SQ',pre[1:] or 'ud',s,'differs in',dict(o.most_common(12)))
  g=lambda d:{(r['date'],r['player'],r['market'],r['line']):r.get('res') for f in glob.glob(d+'/work'+pre+'/log/lines-*.csv') for r in csv.DictReader(open(f)) if r['sport']=='nba'};x,y=g(D['r9']),g(D['r10']);print('SQ',pre[1:] or 'ud','results',len(x),'changed',sum(bool(x[k]) and x[k]!=y.get(k) for k in x),'newly graded by r10',sum(not x[k] and bool(y.get(k)) for k in x),'only r9',sum(bool(x[k]) and not y.get(k) for k in x))
