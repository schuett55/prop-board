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
sys.path.insert(0,os.getcwd());from common import unlock;import io,zipfile
def L2(n,p):return {(r['p'],r['m'],r['t']):r for r in load(D[n],p)[0]['sports']['nba']['rows']}
H={n:{p:{json.dumps(k):dict(lg=r['lg'],rk=r.get('rk')) for k,r in L2(n,p).items()} for p in('','/pp')} for n in('r9','r10')}
def old(b):  # a saved history: what every open line cost when it was written
  subprocess.check_call(['git','fetch','-q','--depth','1','origin',b]);z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(subprocess.check_output(['git','show','FETCH_HEAD:history.json'])))));O={}
  for p in('','/pp'):O[p]={(r['player'],r['market'],r['team']):r for f in z.namelist() if f.startswith(p[1:]+('/' if p else '')+'log/lines-') for r in csv.DictReader(io.StringIO(z.read(f).decode())) if r['sport']=='nba' and r['date']=='2027-01-01' and not r['res'] and r['fair']}
  return O
BD={'about 10 AM':old('keep-history-before-3c5376b'),'2:21 PM':old(HIST),'newest saved':old('history')}
INJ="""_V=json.load(open('/tmp/inj.json'))['1' if PP else '']
_I={(r['p'],r['m']):(r['pid'],r['mk']) for r in rows['nba']}
_W=[]
for r in rows['nba']:
  o=_V['px'].get(json.dumps((r['p'],r['mk'],r['t'])));h=_V['h'].get(json.dumps((r['p'],r['m'],r['t'])))
  if o and h:_W.append(dict(r,f=float(o['fair']),n=int(float(o['books'] or 0)),om=float(o['om']) if o['om'] else None,um=float(o['um']) if o['um'] else None,l=float(o['line']),**h))
rows['nba']=_W;json.dump([{k:r.get(k) for k in('p','m','mk','t','l','f','lg','rk','ns','tm')} for r in _W],open('/tmp/used'+('1' if PP else '')+'.json','w'))
"""
def play(n,sets):  # one saved board's prices, with the history each release had
  d='/tmp/b_play';shutil.rmtree(d,ignore_errors=True);shutil.copytree(D['r10'],d,ignore=shutil.ignore_patterns('.git','work'));h=json.load(open('/tmp/h.json'));shutil.copy('/tmp/h.json',d+'/history/history.json');J={}
  for p in('','/pp'):
    W={k:dict(v) for k,v in H['r10'][p].items()}
    for src,keys in sets:
      for k,o in H[src][p].items():W.setdefault(k,dict(o)).update({q:o[q] for q in keys})
    J['1' if p else '']=dict(px={json.dumps(k):v for k,v in BD[n][p].items()},h=W)
  json.dump(J,open('/tmp/inj.json','w'));e=open(d+'/engine.py').read();m='# --- pick slips';open(d+'/engine.py','w').write(e.replace(m,INJ+m))
  r=subprocess.run([sys.executable,'run.py'],cwd=d,capture_output=True,text=True)
  if r.returncode:print('EX error',n,r.stderr[-500:]);sys.exit(1)
  return {p:{(s['size'],s.get('k'),s.get('ov')):s for s in load(d,p)[1] if s['sport']=='nba' and s['date']>='2027-01-01' and not s.get('res')} for p in('','/pp')},{x:json.load(open('/tmp/used'+x+'.json')) for x in('','1')}
dif=lambda a,b:[k for k in a if k in b and sorted(map(LEG,a[k]['legs']))!=sorted(map(LEG,b[k]['legs']))]
def parts(r,s):
  h=sum(v>r['l'] for v in r['lg'])/len(r['lg']) if r['lg'] else .5;e=0 if not r.get('rk') or r.get('tm') else (31-2*r['rk'])/29;e=min(0,e) if r.get('ns') else e;k=1 if s=='o' else -1;c=r['f'] if s=='o' else 1-r['f'];return dict(chance=round(c,4),over=f"{sum(v>r['l'] for v in r['lg'])} of {len(r['lg'])}",form=round(.04*k*(h-.5),4),rank=r.get('rk'),match=round(.037*k*e,4))
for n in BD:
  a,JA=play(n,[('r9',('lg','rk'))]);b,JB=play(n,[('r10',('lg','rk'))]);f,_=play(n,[('r10',('rk',)),('r9',('lg',))]);g,_=play(n,[('r10',('lg',)),('r9',('rk',))])
  print('EX board',n,'| R9 history against R10 history, same prices: ud',len(dif(a[''],b[''])),'pp',len(dif(a['/pp'],b['/pp'])),sorted(dif(a['/pp'],b['/pp']),key=str),'| last 10 games put back: pp',len(dif(a['/pp'],f['/pp'])),'ud',len(dif(a[''],f[''])),'| matchup rank put back: pp',len(dif(a['/pp'],g['/pp'])),'ud',len(dif(a[''],g[''])),'| slips',len(a['']),len(a['/pp']))
  for p in('/pp',''):
    X,Y=[{(r['p'],r['m'],str(r['l']),r['t']):r for r in J['1' if p else '']} for J in(JA,JB)]
    for k in sorted(dif(a[p],b[p]),key=str):
      P,Q=a[p][k],b[p][k];A={LEG(l):l for l in P['legs']};B={LEG(l):l for l in Q['legs']};print('EX   slip',p[1:] or 'ud','legs',k[0]-(600 if k[0]>600 else 300),'number',k[1],'box',k[2],'| chance',P['prob'],'to',Q['prob'])
      for w,S in(('out',[A[x] for x in A if x not in B]),('in ',[B[x] for x in B if x not in A])):
        for l in S:
          q=(l['p'],l['m'],str(l['l']),l['t']);print('EX      ',w,l['mk'],l['s'],'| R9',parts(X[q],l['s']),'| R10',parts(Y[q],l['s']))
