"""Inventory only: what is saved for football and the NBA. Opens our own locked files, counts, prints totals. No PropLine, no tests, no names, lines or prices."""
import json,gzip,io,zipfile,csv,collections,glob,os
from common import unlock
def op(f):
  b=unlock(json.load(open(f)))
  try:b=gzip.decompress(b)
  except Exception:pass
  return b
def J(f):return json.loads(op(f))
DFS={'underdog','prizepicks','sleeper','dabble','parlayplay','pick6','betr'}
def tl(f):
  try:f()
  except Exception as e:print('  could not count',type(e).__name__,str(e)[:80].split("'")[0])
def span(T):T=sorted(t[:10] for t in T if t);return (T[0],T[-1]) if T else None
def closing(n,S):
  G=[g for g in S.values() if g.get('r')];R=[(i,r) for i,g in S.items() for r in g.get('r') or []];bk=collections.Counter(r[0] for _,r in R);sb=collections.defaultdict(set);ud=set();two=collections.defaultdict(set)
  for i,r in R:
    if r[1] in('spreads','totals'):continue
    k=(i,r[2],r[1],r[3])
    if r[0]=='underdog':ud.add(k)
    elif r[0] not in DFS and r[4] is not None and r[5] is not None:two[k].add(r[0])
  print('INV',n,'games',len(S),'with lines',len(G),'dates',span([g['t'] for g in G]),'months',dict(collections.Counter(g['t'][:7] for g in G)),'rows',len(R),'books',len(bk),'| numbers priced both ways by 3+ sportsbooks',sum(len(v)>2 for v in two.values()),'| Underdog numbers',len(ud),'| both',sum(len(two.get(k,()))>2 for k in ud),'| top books',bk.most_common(8))
def moves(n,S,g='r'):
  G=[x for x in S.values() if x.get(g)];print('INV',n,'games',len(S),'with history',len(G),'dates',span([x['t'] for x in G]),'series',sum(len(x[g]) for x in G))
def past():
  P=J('d/past/past.json');closing('nfl closing',P['g']);U=J('d/past/ud.json');U=U.get('g',U);moves('nfl underdog number history',U);print('INV    first seen hours before, middle',sorted(s[2][0][0] for x in U.values() for s in x['r'])[sum(len(x['r']) for x in U.values())//2]);B=J('d/past/bk.json');B=B.get('g',B);moves('nfl sportsbook history',{k:v for k,v in B.items() if isinstance(v,dict)}) ;print('INV    kind',type(next(iter(B.values()))).__name__,len(B))
def nba():
  closing('nba closing',J('d/nbapast/close.json'));M=J('d/nbapast/moves.json');moves('nba underdog number history',M);moves('nba sportsbook history',M,'b')
def last():
  A=J('d/lastyear/lines.json');print('INV lastyear type',type(A).__name__,list(A)[:6] if len(str(list(A)[:6]))<200 else len(A))
  G=A.get('g',A) if isinstance(A,dict) else A;print('INV lastyear games',len(G),'by season',dict(collections.Counter(k[:4] for k in G)));v=next(x for x in G.values() if x);print('INV    entry',type(v).__name__,list(v)[:8] if isinstance(v,dict) else len(v));n=0
  for x in G.values():
    q=x if isinstance(x,list) else x.get('r') or x.get('props') or x.get('players') or [];n+=len(q)
  print('INV    rows',n)
def clock():
  for s in('nba','nfl'):
    D=J(f'd/clockpast/{s}.json');moves('clock '+s,D);print('INV    books',len({r[0] for x in D.values() for r in x['r']}),'price points',sum(len(r[3]) for x in D.values() for r in x['r']))
def half():
  H=J('d/halfpast/half.json');print('INV halftime games',len(H),'dates',span([x.get('t','') for x in H.values() if isinstance(x,dict)]))
def apps():
  A=J('d/apps/apps.json');print('INV apps closing, nfl: games',len(A),'with lines',sum(bool(v) for v in A.values()),'rows',dict(collections.Counter(r[0] for v in A.values() for r in v)),'kinds',dict(collections.Counter(str(r[6]) for v in A.values() for r in v)),'not stale',sum(not r[10] for v in A.values() for r in v))
def history():
  z=zipfile.ZipFile(io.BytesIO(unlock(json.load(open('d/history/history.json')))));print('INV history files',[(i.filename,i.file_size) for i in z.infolist()][:40])
  for p in('','pp/'):
    N=[n for n in z.namelist() if n.split('/')[-1].startswith('lines-') and (('pp/' in n)==bool(p))];R=[r for n in N for r in csv.DictReader(io.StringIO(z.read(n).decode()))];C=collections.defaultdict(collections.Counter)
    for r in R:C[r['date'],r['sport']]['void' if r['res']=='void' else 'open' if r['res']=='' else 'graded']+=1
    print('INV live board lines',p or 'underdog',len(R),{f'{a} {b}':dict(c) for (a,b),c in sorted(C.items())})
    f=[n for n in z.namelist() if n.endswith('slips.json') and (('pp/' in n)==bool(p))]
    if f:SL=json.loads(z.read(f[0]));C=collections.defaultdict(collections.Counter);[C[s['date'],s.get('sport')].update([s['res'] or 'open']) for s in SL];print('INV live slips',p or 'underdog',len(SL),{f'{a} {b}':dict(c) for (a,b),c in sorted(C.items())},'fields',sorted(SL[-1]))
def shadow():
  A=J('d/nbashadowlog/nbashadowlog.json');print('INV nba shadow',{d:(len(v.get('one',[])),len(v.get('slips',[])),len(v.get('early',{})),len(v.get('close',{}))) for d,v in A.items() if isinstance(v,dict)},'singles, slips, early looks, closing looks')
  A=J('d/shadowlog/'+os.listdir('d/shadowlog')[0]);print('INV nfl shadow',list(A)[:5],len(A))
def movelog():
  for f in sorted(glob.glob('d/movelog/*')):
    try:A=J(f);print('INV movelog',f.split('/')[-1],type(A).__name__,len(A),list(A)[:4] if isinstance(A,dict) and len(str(list(A)[:4]))<120 else '')
    except Exception as e:print('INV movelog',f.split('/')[-1],type(e).__name__)
for f in(past,nba,last,clock,half,apps,history,shadow,movelog):print('--',f.__name__);tl(f)
