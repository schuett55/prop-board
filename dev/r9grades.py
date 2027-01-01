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
