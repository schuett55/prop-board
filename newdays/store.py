"""Where days are kept. One file a day, made once. Nothing here can change or remove a file that exists: files are opened with 'x', which fails when the file is there. Logs only grow."""
import os,json,gzip,hashlib,sys,time
B=os.environ.get('ND_STORE') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def p(*a):q=os.path.join(B,*a);os.makedirs(os.path.dirname(q),exist_ok=True);return q
def add(d,r,board,lock):  # the locked board first, then the locked record that names it
  h=hashlib.sha256(board).hexdigest();assert r['board']==h;f,b=p('records',d+'.json'),p('boards',f'{d}-{h[:16]}.json')
  if os.path.exists(f):raise FileExistsError(d+' is already saved')
  if os.path.exists(b):
    if hashlib.sha256(open(b,'rb').read()).hexdigest()!=h:raise ValueError('a different board is there')
  else:
    with open(b,'xb') as o:o.write(board)
  with open(f,'x') as o:json.dump(lock(gzip.compress(json.dumps(r,separators=(',',':')).encode())),o)
def load(unlock):
  q=os.path.join(B,'records');return {f[:-5]:json.loads(gzip.decompress(unlock(json.load(open(q+'/'+f))))) for f in sorted(os.listdir(q)) if f.endswith('.json')} if os.path.isdir(q) else {}
def skip(d,why):
  with open(p('skipped',d+'.txt'),'x') as o:o.write(why+'\n')
def skipped():
  q=os.path.join(B,'skipped');return {f[:-4]:open(q+'/'+f).read().strip() for f in sorted(os.listdir(q)) if f.endswith('.txt')} if os.path.isdir(q) else {}
def note(d,what,why):  # the log: time, day, saved | skipped | failed | warning, reason
  t=time.gmtime()
  with open(p('logs',time.strftime('%Y-%m',t)+'.jsonl'),'a') as o:o.write(json.dumps(dict(at=time.strftime('%Y-%m-%dT%H:%M:%SZ',t),day=d,what=what,why=why))+'\n')
def due(now=None):  # is there anything to do? Needs no passcode and no packages. Yesterday or today (US Eastern) without a record
  from datetime import datetime,timedelta,timezone
  from zoneinfo import ZoneInfo
  n=(now or datetime.now(timezone.utc)).astimezone(ZoneInfo('America/New_York'));have=lambda d:any(os.path.exists(os.path.join(B,*x)) for x in(('records',d+'.json'),('skipped',d+'.txt')));return [d for d in((n-timedelta(days=1)).strftime('%Y-%m-%d'),n.strftime('%Y-%m-%d')) if d>='2026-12-31' and not have(d)]
if __name__=='__main__':
  if sys.argv[1:]==['due']:print('due='+','.join(due()));sys.exit()
  import tempfile;from datetime import datetime,timezone
  B=tempfile.mkdtemp();T=[];lk=lambda b:{'x':b.hex()};un=lambda j:bytes.fromhex(j['x']);b1,b2=b'board one',b'board two';r=lambda b,n:dict(board=hashlib.sha256(b).hexdigest(),n=n,fp='a')
  def fails(f,e):
    try:f()
    except e:return True
    return False
  T.append(load(un)=={});add('2026-12-31',r(b1,1),b1,lk);T.append(load(un)['2026-12-31']['n']==1);k=open(p('records','2026-12-31.json')).read()
  T+=[fails(lambda:add('2026-12-31',r(b2,2),b2,lk),FileExistsError),open(p('records','2026-12-31.json')).read()==k,fails(lambda:add('2027-01-01',r(b1,1),b2,lk),AssertionError),'2027-01-01' not in load(un)]
  skip('2027-01-02','under 3 games');T+=[fails(lambda:skip('2027-01-02','x'),FileExistsError),skipped()=={'2027-01-02':'under 3 games'}]
  note('a','failed','x');note('b','saved','y');q=p('logs',time.strftime('%Y-%m',time.gmtime())+'.jsonl');T.append([json.loads(z)['day'] for z in open(q)]==['a','b'])
  D=lambda *a:due(datetime(*a,tzinfo=timezone.utc));T+=[D(2026,12,30,20)==[],D(2027,1,1,4)==[],D(2027,1,1,14)==['2027-01-01'],D(2027,1,2,14)==['2027-01-01'],D(2027,1,3,14)==['2027-01-03'],D(2027,1,4,14)==['2027-01-03','2027-01-04']]
  print('ND storage tests',sum(T),'of',len(T));assert all(T),[i for i,t in enumerate(T) if not t]
