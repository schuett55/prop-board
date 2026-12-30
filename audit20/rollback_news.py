"""The alert watcher's memory, both ways: what the fixed one saves, read by the live one, and back."""
import sys,os,json,subprocess,tempfile
C='''import os,sys,json,time;os.environ.update(PROPLINE_KEY='none',BOARD_PASS='made-up-board-only',GH_TOKEN='x');sys.path.insert(0,sys.argv[1]);import news as N
N.SAVED=sys.argv[2];sent=[];asked=[];now=1798740000.0
def d(r,timeout=0):
  if 'dispatches' not in r.full_url:raise OSError
  asked.append(1)
N.urllib.request.urlopen=d;N.alerts.send=lambda *a,**k:sent.append(a[1]);N.LEFT[0]=4000
S=N.load();had=json.dumps(S,sort_keys=True)
if sys.argv[3]=='write':
  S.update(st={'nfl':{'a':'out'}},rel={'x':1},good=dict(d=str(N.datetime.fromtimestamp(now,N.CT).date()),g=['A@B'],n=1),want=now-60,kick={str(int(now+3600))+'b':[1,now]},redo=now-100,hr=now-50)
  open(N.SAVED,'w').write(json.dumps(N.common.lock(json.dumps(S).encode()) if hasattr(N,'common') else N.lock(json.dumps(S).encode())))
else:
  B=dict(at='2026-12-31T00:00:00Z',iv='1',sports=dict(nfl=dict(games=[],rows=[],rec={}),nba=dict(games=[],rows=[],rec={})))
  r=[]
  for f in('redo','hourly','checks','good','early'):
    g=getattr(N,f,None)
    if g is None:continue
    try:g(S,now) if f=='redo' else g(S,B,now);r.append(f)
    except Exception as e:r.append(f+' '+repr(e))
  print(json.dumps(dict(state={k:S.get(k) for k in('st','rel')},good=(S.get('good') or {}).get('g'),ran=r,sent=len(sent),asked=len(asked))))'''
new=open('/tmp/fixdir').read().strip();old='/home/claude/prop-board';bad=0;print('names',[l for l in open(new+'/news.py') if l.startswith('SAVED') or 'import' in l and 'common' in l][:2])
for a,b,n in((new,old,'fixed wrote it, live reads it'),(old,new,'live wrote it, fixed reads it')):
  f=tempfile.mktemp();[p:=subprocess.run([sys.executable,'-c',C,a,f,'write'],capture_output=True,text=True,cwd='/tmp')];q=subprocess.run([sys.executable,'-c',C,b,f,'read'],capture_output=True,text=True,cwd='/tmp')
  try:o=json.loads(q.stdout.strip().split('\n')[-1]);ok=o['state']['st']=={'nfl':{'a':'out'}} and o['good']==['A@B'] and all(' ' not in x for x in o['ran']) and o['sent']==0
  except Exception:o=(p.stderr+q.stderr)[-600:];ok=False
  bad+=not ok;print('ok  ' if ok else 'FAIL',n,o)
print('ROLLBACK ALERTS RESULT','PASS' if not bad else 'FAILED')
