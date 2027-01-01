"""Every NBA bet the app has already graded, looked up again with the new source and the real grader. Reads the saved history and the staging checkpoint. Writes nothing, asks for nothing, counts only."""
import collections,csv,gzip,io,json,os,subprocess,sys,tempfile,time,zipfile
from common import unlock,lock
from nbastore import Store
g_=lambda *a:subprocess.run(['git',*a],capture_output=True,check=True).stdout
S=Store(g_('remote','get-url','origin').decode().strip(),'nba-staging',lock,unlock,auth=g_('config','--get-all','http.https://github.com/.extraheader').decode().strip()).load()
g_('fetch','-q','--depth','1','origin','history');z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(g_('show','FETCH_HEAD:history.json')))))
d=tempfile.mkdtemp();os.makedirs(d+'/cache');gzip.open(d+'/cache/nbabox.json.gz','wt').write(json.dumps(S));src=open('engine.py').read();sys.argv=['engine.py',d];g={'__name__':'x','__file__':os.path.abspath('engine.py')};exec(compile(src.split('# --- what is needed')[0],'engine.py','exec'),g);g['load_nba']();i=src.index('def tres(');exec(compile(src[i:src.index('# --- grade',i)],'engine.py','exec'),g)
i=src.index('def fits(');exec(src[i:src.index('SRC=',i)],g)  # the bet's own game
T={t for r in S['g'].values() for t in((r['h'],r['d']),(r['a'],r['d']))};LU={(r['d'],t):r for r in S['g'].values() for t in(r['h'],r['a'])};key=g['key']
def one(P,C,pid,mk,t,d,res,game=None):
  k='team bet' if mk.partition('@')[0] in g['TEAM'] else 'quarter or half' if '@' in mk else 'full game'
  if (t,d) not in T:C[k,'game not on file']+=1;return
  if not g['fits']('nba',d,t,game):C[k,'ANOTHER GAME THAN THE BET']+=1;return
  y=g['actual']('nba',pid,mk,t,d);a='void' if res=='void' else 'number';b='void' if y=='void' else 'number' if y!='' else 'unknown'
  if a=='number'==b:C[k,'same number' if float(res)==float(y) else 'NUMBER DIFFERS']+=1;return
  w=''
  if b=='unknown':
    r=LU[d,t];dr={key(v[0]) for v in r.get('dressed',{}).values()};w=' (WITH ANOTHER TEAM THAT DAY)' if g['WHERE'].get((pid,d),t)!=t else ' (dressed, not in the box score)' if pid in dr else ' (no quarters)' if '@' in mk and not r['q'] else ' (no usable lineup)' if r.get('lu')!='ok' else ' (on no list)'
  C[k,f'{a} before, {b} now{w}']+=1
for pre,nm in(('log/','Underdog board'),('pp/log/','PrizePicks board')):
  C=collections.Counter();D=set()
  for n in z.namelist():
    if n.startswith(pre+'lines-') and n.endswith('.csv'):
      for r in csv.DictReader(io.StringIO(z.read(n).decode())):
        if r['sport']=='nba' and r['res']!='':one(None,C,r['pid'],r['market'],r['team'],r['date'],r['res'],r['game']);D.add(r['date'])
  print('GRADED',nm,'| days',len(D),'| bets',sum(C.values()));[print('GRADED  ',*k,v) for k,v in sorted(C.items())]
  L=collections.Counter()
  if pre+'slips.json' in z.namelist():
    for s in json.loads(z.read(pre+'slips.json')):
      if s['sport']!='nba':continue
      for l in s['legs']:
        r=l.get('r')
        if not r:L['leg not graded yet']+=1;continue
        if (l['t'],s['date']) not in T:L['game not on file']+=1;continue
        y=g['actual']('nba',l['pid'],l['mk'],l['t'],s['date']);v='unknown' if y=='' else 'void' if y=='void' else 'push' if float(y)==float(l['l']) else 'won' if (float(y)>float(l['l']))==(l['s']=='o') else 'lost';L[f'{r} before, {v} now' if v!=r else 'same']+=1
    print('GRADED slip legs',nm,dict(L))
