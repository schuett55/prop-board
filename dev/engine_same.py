"""Old engine against new on the same saved odds, with the clock stopped. python dev/engine_same.py OLD.py NEW.py WORKDIR NOW ODDS...   Local only, no requests to PropLine."""
import sys,subprocess,shutil,os,json,re
old,new,w,now=sys.argv[1:5];F=sys.argv[5:];o=[]
for n,e in(('a',old),('b',new)):
  d=f'{w}/{n}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/log');[shutil.copy(f'{w}/log/{f}',d+'/log') for f in(os.listdir(w+'/log') if os.path.isdir(w+'/log') else [])];json.dump({},open(d+'/notes.json','w'))
  s=open(e).read();a="NOW=pd.Timestamp.now(tz='UTC')";assert s.count(a)==1;p=os.path.join(os.path.dirname(os.path.abspath(e)),f'_same_{n}.py');open(p,'w').write(s.replace(a,f"NOW=pd.Timestamp('{now}')"))
  for app in('','pp'):
    r=subprocess.run([sys.executable,p,d]+F,env=dict(os.environ,APP=app,CACHE=w+'/cache'),capture_output=True,text=True)
    if r.returncode:print(n,app or 'ud','FAILED',r.stderr[-700:]);sys.exit(1)
    [shutil.copy(d+'/'+x,f'{w}/{y}') for x,y in(('data.js','ud.js'),('log/slips.json','slips.json'))] if app=='' and n=='b' else 0;o.append((n,app,json.loads(open(d+'/data.js').read()[13:-1].replace('<\\/','</')),json.load(open(d+'/log/slips.json'))));[os.remove(d+'/log/'+f) for f in os.listdir(d+'/log')] if app=='' else 0
    [shutil.copy(f'{w}/log/{f}',d+'/log') for f in(os.listdir(w+'/log') if os.path.isdir(w+'/log') else [])]
  os.remove(p)
G={(n,a):(x,y) for n,a,x,y in o}
for app in('','pp'):
  (x,sx),(y,sy)=G['a',app],G['b',app];
  def bare(o):return {k:bare(v) for k,v in o.items() if k not in('fa','cor')} if isinstance(o,dict) else [bare(v) for v in o] if isinstance(o,list) else o
  Y0=y;x,y=bare(x),bare(y);st=lambda S:[{k:([{a:b for a,b in l.items() if a!='fa'} for l in v] if k=='legs' else v) for k,v in s.items() if k not in('un','cv','ev')} for s in S];print(app or 'ud','board identical',x==y,'| slips identical but the mark',st(sx)==st(sy),len(sy),'| marked',sum(bool(s.get('un')) for s in sy),'| rows',{k:len(v['rows']) for k,v in y['sports'].items()})
  if x!=y:
    for sp in y['sports']:
      for k in y['sports'][sp]:
        if x['sports'][sp].get(k)!=y['sports'][sp][k]:print('  differs',sp,k)
