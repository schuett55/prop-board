"""Read only. The app's real saved history through the live engine and the fixed one: nothing already graded may change. Counts only, no names, no picks, no odds requests. Writes nothing anywhere."""
import os,sys,io,json,csv,glob,zipfile,shutil,subprocess,hashlib,collections
os.environ['PROPLINE_KEY']='none';H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,H);import common
g=lambda *a:subprocess.run(['git','-C',H,*a],check=True,capture_output=True).stdout
g('fetch','-q','--depth','1','origin','history');raw=g('show','FETCH_HEAD:history.json');g('fetch','-q','--depth','1','origin','main');T='/tmp/hc';shutil.rmtree(T,ignore_errors=True);os.makedirs(T+'/live');open(T+'/live/engine.py','wb').write(g('show','FETCH_HEAD:engine.py'));shutil.copy(H+'/h2h.json.gz',T+'/live')
print('HISTORY file fingerprint',hashlib.sha256(raw).hexdigest()[:16]);Z=zipfile.ZipFile(io.BytesIO(common.unlock(json.loads(raw))))
for n in('was','live','new'):os.makedirs(f'{T}/{n}w',exist_ok=True);Z.extractall(f'{T}/{n}w')
L=lambda d:[r for f in sorted(glob.glob(d+'/log/lines-*.csv')) for r in csv.DictReader(open(f))];J=lambda d,f:json.load(open(f'{d}/log/{f}.json')) if os.path.exists(f'{d}/log/{f}.json') else []
for app in('','pp'):
  R={}
  for n,e in(('live',T+'/live/engine.py'),('new',H+'/engine.py')):
    w=f'{T}/{n}w'+('/pp' if app else '')
    if not os.path.isdir(w+'/log'):print('no',app);break
    json.dump({'games':{}},open(w+'/notes.json','w'));r=subprocess.run([sys.executable,e,w],capture_output=True,text=True,env={**os.environ,'APP':app,'CACHE':T+'/cache'});print('RUN',app or 'ud',n,r.returncode,[l[:140] for l in r.stdout.split('\n') if 'WARN' in l])
    if r.returncode:print(r.stderr.strip().split('\n')[-1][:200]);sys.exit(1)
    R[n]=json.loads(open(w+'/data.js').read()[13:-1].replace('<\\/','</'))
  W={n:f'{T}/{n}w'+('/pp' if app else '') for n in('was','live','new')};a,b,c=[J(W[n],'slips') for n in('was','live','new')];gr=[(x,y) for x,y in zip(a,c) if x['res']]
  leg=lambda s:{**s,'legs':[{k:v for k,v in l.items() if k!='r'} for l in s['legs']]}
  print('SLIPS',app or 'ud','saved',len(a),len(c),'graded before',len(gr),'result, payout, chance or legs changed',sum(leg(x)!=leg(y) for x,y in gr),'| leg marks changed',sum(any(p.get('r') and p.get('r')!=q.get('r') for p,q in zip(x['legs'],y['legs'])) for x,y in gr))
  N=[(x,y,z) for x,y,z in zip(a,b,c) if not x['res']];print('  not graded before',len(N),'| live engine grades now',sum(bool(y['res']) for x,y,z in N),'| new',sum(bool(z['res']) for x,y,z in N),'| both graded but different',sum(bool(y['res'] and z['res'] and (y['res'],y['ret'])!=(z['res'],z['ret'])) for x,y,z in N))
  p,q,s=[L(W[n]) for n in('was','live','new')];P=[(x,z) for x,z in zip(p,s) if x['res']!=''];print('LINES saved',len(p),len(s),'graded before',len(P),'changed',sum({k:v for k,v in z.items() if k!='gv'}!=x for x,z in P))
  for f in('star','quiet'):
    x,z=J(W['was'],f),J(W['new'],f);print(' ',f,'graded entries',sum(bool(i.get('res')) for i in x),'changed',sum(leg(i)!=leg(k) if 'legs' in i else i!=k for i,k in zip(x,z) if i.get('res')))
  for sp in('nfl','nba'):
    r=R['new']['sports'][sp]['rec'];o=R['live']['sports'][sp]['rec'];print('RECORD',app or 'ud',sp,'older',r['older'],'| top old',o['top'],'| top new',r['top'],'| shuffles old',o['shuf']['sizes'],'new',r['shuf']['sizes'])
  ow={(x['date'],x['sport'],x['pid'],x['market']):x for x in p}
  ns=open(H+'/engine.py').read();i=ns.index('def older(sp):');probe=ns.replace("print('long shots'","for r in LOG:\n  if r['res']!='' and not r.get('gv') and r['sport'] in TM:\n    v=actual(r['sport'],r['pid'],r['market'],r['team'],r['date']);a=r['res']\n    if v!='' and not(v==a or 'void' not in(v,a) and float(v)==float(a)):print('WHY',r['sport'],r['date'],r['market'],'void' if a=='void' else 'number','to','void' if v=='void' else 'number',('off by %g'%(float(v)-float(a))) if 'void' not in(v,a) else '','side of the line changed' if 'void' not in(v,a) and (float(v)>float(r['line']))!=(float(a)>float(r['line'])) else '')\nprint('long shots'",1);open(H+'/probe.py','w').write(probe);q_=subprocess.run([sys.executable,H+'/probe.py',W['new']],capture_output=True,text=True,env={**os.environ,'APP':app,'CACHE':T+'/cache'});print(collections.Counter(l for l in q_.stdout.split('\n') if l.startswith('WHY')),q_.stderr[-200:])
  whole=collections.Counter((x['sport'],float(x['line'])%1==0) for x in p if x['line'] and x['market'] not in('h2h','h2h@q1','h2h@h1'));print('WHOLE NUMBER lines',dict(whole))
  tie=collections.Counter((x['sport'],float(x['res'])==float(x['line'])) for x in p if x['line'] and x['res'] not in('','void') and float(x['line'])%1==0 and not x['market'].startswith('h2h'));print('  graded ones that tied',dict(tie))
