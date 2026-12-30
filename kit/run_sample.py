"""Builds the whole app from the sample data, offline: Underdog and PrizePicks boards, both sports, then grades the day after.
python kit/run_sample.py            build, check, and leave the page in kit/out/site
python kit/run_sample.py serve      the same, then open http://localhost:8900 (passcode: made-up-board-only)
python kit/run_sample.py compare    the baseline engine (kit/baseline/engine.py) against ../engine.py: every row, slip, chance, payout and result"""
import sys,os;K=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[K,os.path.dirname(K)]
import offline,json,glob,shutil,subprocess,collections,hashlib
import pandas as pd
R=os.path.dirname(K);O=K+'/out';mode=sys.argv[1] if len(sys.argv)>1 else ''
def cache():
  for n,after in(('before',0),('after',1)):
    d=f'{O}/box_{n}';os.makedirs(d,exist_ok=True)
    for f in glob.glob(K+'/sample/box/*.parquet'):
      b=os.path.basename(f);x=pd.read_parquet(f)
      if not after:  # the morning of December 27: that day's games have not been played
        if 'game_date' in x:x=x[x.game_date.astype(str).str[:10]<'2026-12-27']
        elif 'game_id' in x:G=pd.read_parquet(K+'/sample/box/pbp2026.parquet',columns=['game_id','game_date']);x=x[x.game_id.isin(G[G.game_date.astype(str)<'2026-12-27'].game_id)]
        elif b.startswith('nbapbp'):pass
      x.to_parquet(f'{d}/{b}',index=False)
def eng(src,tag):  # the same engine, with a clock we can set and a block on the network
  d=f'{O}/engine_{tag}';os.makedirs(d,exist_ok=True);t=open(src).read();a="NOW=pd.Timestamp.now(tz='UTC')";assert t.count(a)==1,'the clock line in engine.py moved, update kit/run_sample.py'
  t=t.replace(a,"NOW=pd.Timestamp(os.environ['TNOW'])");i=t.index('import sys,os');open(d+'/engine.py','w').write(t[:i]+f'import sys;sys.path.insert(0,{K!r});import offline\n'+t[i:]);shutil.copy(R+'/h2h.json.gz',d) if os.path.exists(R+'/h2h.json.gz') else None;return d+'/engine.py'
def go(e,w,now,box,files,app=''):
  r=subprocess.run([sys.executable,e,w]+files,capture_output=True,text=True,env={**os.environ,'TNOW':now,'CACHE':f'{O}/box_{box}','APP':app})
  if r.returncode:print(r.stderr[-2500:]);sys.exit('ENGINE FAILED')
  [print('  ',l[:200]) for l in r.stdout.split('\n') if 'WARN' in l];return json.loads(open(w+'/data.js').read()[len('window.BOARD='):-1].replace('<\\/','</'))
def day(tag,src):
  e=eng(src,tag);out={}
  for app in('','pp'):
    w=f'{O}/work_{tag}{app}';shutil.rmtree(w,ignore_errors=True);os.makedirs(w+'/log');shutil.copy(K+'/sample/notes.json',w)
    for name,now,box,files in(('morning','2026-12-27T15:00:00Z','before',sorted(glob.glob(K+'/sample/odds/*.json'))),('graded','2026-12-29T15:00:00Z','after',[])):
      out[name,app]=go(e,w,now,box,files,app);out[name+' slips',app]=json.load(open(w+'/log/slips.json'));out[name+' lines',app]=sum((pd.read_csv(f,dtype=str,keep_default_na=False).to_dict('records') for f in sorted(glob.glob(w+'/log/lines-*.csv'))),[])
  return out
shutil.rmtree(O,ignore_errors=True);os.makedirs(O);cache();N=day('now',R+'/engine.py');bad=0
for app in('','pp'):
  B=N['morning',app]
  for sp in('nba','nfl'):
    s=[x for x in N['graded slips',app] if x['sp']==sp] if N['graded slips',app] and 'sp' in N['graded slips',app][0] else [x for x in N['graded slips',app] if x.get('sport')==sp];L=[x for x in N['graded lines',app] if x['sport']==sp];rows=B['sports'][sp]['rows'];g=sum(x['res']!='' for x in L)
    print(app or 'underdog',sp,'| lines on the board',len(rows),'| slips',len(s),'graded',sum(bool(x['res']) for x in s),'won',sum(x['res']=='won' for x in s),'| lines saved',len(L),'graded',g);bad+=not rows or not L or g<.8*len(L)
import common
J=N['morning',''];J['pp']={k:N['morning','pp'][k] for k in('asof','sports')};S=O+'/site';os.makedirs(S);[shutil.copy(f'{R}/{f}',S) for f in('index.html','manifest.webmanifest')];json.dump(dict(common.lock(json.dumps(J,separators=(',',':')).encode()),ver='x',at='2026-12-27T15:00:00Z'),open(S+'/board.json','w'))
t=open(S+'/index.html').read();open(S+'/index.html','w').write(t.replace('<script','<script>/* sample only: the clock stands at the morning of December 27 */(()=>{const D=Date,o=D.parse("2026-12-27T15:00:00Z")-D.now();window.Date=class extends D{constructor(...a){a.length?super(...a):super(D.now()+o)}static now(){return D.now()+o}}})()</script><script',1))
def diff(x,y):  # everything the baseline saved must be there and the same. New fields may be added
  if isinstance(x,dict):return any(k not in y or diff(v,y[k]) for k,v in x.items())
  if isinstance(x,list):return len(x)!=len(y) or any(diff(a,b) for a,b in zip(x,y))
  return x!=y
if mode=='compare':
  Q=day('base',K+'/baseline/engine.py');n=collections.Counter()
  for app in('','pp'):
    for sp in('nba','nfl'):
      a,b=Q['morning',app]['sports'][sp],N['morning',app]['sports'][sp];n['rows']+=len(a['rows']);n['rows different']+=sum(x!=y for x,y in zip(a['rows'],b['rows']))+abs(len(a['rows'])-len(b['rows']))
    for k in('morning slips','graded slips','graded lines'):a,b=Q[k,app],N[k,app];n[k]+=len(a);n[k+' different']+=sum(diff(x,y) for x,y in zip(a,b))+abs(len(a)-len(b))
  print('COMPARE',dict(n))
  bad+=any(v for k,v in n.items() if k.endswith('different'))
print('SAMPLE RESULT','FAIL' if bad else 'PASS')
if mode=='serve':print('Open http://localhost:8900 and type made-up-board-only. Ctrl+C stops it.');subprocess.run([sys.executable,'-m','http.server','8900','-d',S,'--bind','127.0.0.1'])
sys.exit(bool(bad))
