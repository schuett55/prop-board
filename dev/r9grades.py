"""Saved grades before Release 9 against now, and what is still waiting. Counts and reasons only, no names, lines or odds."""
import io,json,csv,zipfile,subprocess,collections as C,sys,os
sys.path.insert(0,".");from common import unlock
def get(b):
  subprocess.check_call(['git','fetch','-q','--depth','1','origin',b]);f=[x for x in subprocess.check_output(['git','ls-tree','--name-only','FETCH_HEAD'],text=True).split() if x.endswith('.json')];print('HIST',b,f);return zipfile.ZipFile(io.BytesIO(unlock(json.loads(subprocess.check_output(['git','show','FETCH_HEAD:'+f[0]])))))
A,B=get(sys.argv[1]),get('history');bad=0
rd=lambda z,f:list(csv.DictReader(io.StringIO(z.read(f).decode())))
for pre in('','pp/'):
  n=ch=lost=0;W=C.Counter()
  for f in A.namelist():
    if not f.startswith(pre+'log/lines-'):continue
    a=rd(A,f);cols=list(a[0]) if a else [];rc=[c for c in cols if c in('res','result','actual','a','y')];key=[c for c in cols if c in('id','date','sport','game','player','market','line','team','opp','p','m','l','t')]
    b=C.defaultdict(list)
    for r in (rd(B,f) if f in B.namelist() else []):b[tuple(r.get(c) for c in key)].append(r)
    for r in a:
      if not any(r.get(c) for c in rc):continue
      n+=1;q=b.get(tuple(r[c] for c in key))
      if not q:lost+=1
      elif not any(all(r[c]==x.get(c) for c in rc) for x in q):ch+=1
  print('GR',pre or 'ud','graded lines before',n,'changed',ch,'lost',lost,'| result fields',rc,'| keys',key);bad+=ch+lost
  for z in B.namelist():
    if z.startswith(pre+'log/lines-'):
      for r in rd(B,z):
        if not any(r.get(c) for c in rc) and '2026-12-26'<=r.get('date','')<='2026-12-31':W[r['date'],r.get('sport'),r.get('market') or r.get('m')]+=1
  print('GR',pre or 'ud','still open, Dec 26 to 31',sum(W.values()),dict(list(W.items())[:30]))
  for nm in('slips','star'):
    f=f'{pre}log/{nm}.json'
    if f not in A.namelist():continue
    a,b=json.loads(A.read(f)),json.loads(B.read(f));fl=lambda o:o if isinstance(o,list) else [x for v in o.values() for x in (v if isinstance(v,list) else [v])]
    x=[json.dumps(s,sort_keys=True) for s in fl(a) if isinstance(s,dict) and s.get('res')];y=C.Counter(json.dumps(s,sort_keys=True) for s in fl(b) if isinstance(s,dict));m=sum(k not in y for k in x);print('GR',pre or 'ud',nm,'graded before',len(x),'changed or lost',m);bad+=m
print('GR bad',bad)
if len(sys.argv)>2:  # the last board before against the first after: open lines and slips
  for pre in('','pp/'):
    f=sorted(x for x in B.namelist() if x.startswith(pre+'log/lines-'))[-1];k=lambda r:tuple(r.get(c) for c in('date','sport','team','player','market','line'));a={k(r):r for r in rd(A,f) if not r.get('res')} if f in A.namelist() else {};b={k(r):r for r in rd(B,f) if not r.get('res')}
    for sp in('nfl','nba'):
      x={q for q in a if q[1]==sp};y={q for q in b if q[1]==sp};D=C.Counter(c for q in x&y for c in a[q] if a[q][c]!=b[q].get(c));print('CMP',pre or 'ud',sp,'open lines before',len(x),'after',len(y),'in both',len(x&y),'fields that moved',dict(D.most_common(9)))
    s,t=[json.loads(z.read(pre+'log/slips.json')) for z in(A,B)];g=lambda S,sp:{(q['size'],q.get('k'),q.get('g'),q.get('ov')):[(l.get('p') or l.get('player'),l.get('m') or l.get('market'),l.get('l') or l.get('line'),l.get('s')) for l in q['legs']] for q in S if q['sport']==sp and q['date']>='2027-01-01'}
    for sp in('nfl','nba'):
      x,y=g(s,sp),g(t,sp);z=[q for q in x if q in y and x[q]!=y[q]];print('CMP',pre or 'ud',sp,'slips before',len(x),'after',len(y),'legs different',len(z),sorted(q[0] for q in z),'legs changed',sum(len(set(map(str,x[q]))-set(map(str,y[q]))) for q in z))
  src=C.Counter((r.get('src') or 'none')[:8] for f in B.namelist() if 'log/lines-' in f for r in rd(B,f) if r.get('res') and r.get('date','')>='2026-12-31');print('CMP source of grades since Dec 31',dict(src))
