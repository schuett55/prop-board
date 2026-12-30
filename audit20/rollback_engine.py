"""Going back, on the real saved days: the fixed engine runs first, then the live engine takes over its files (old after new), then forward again. Counts only."""
import sys,json,glob,csv,shutil,os,collections;sys.path.insert(0,'/home/claude/fx');import run
O=run.O;E={'old':run.eng(run.OLD,'rbold'),'new':run.eng(run.NEW,'rbnew')};bad=0
def say(n,ok,x=''):
  global bad;bad+=not ok;print('ok  ' if ok else 'FAIL',n,x)
S=[('2026-12-20T15:00:00Z','d20'),('2026-12-20T19:30:00Z','d20'),('2026-12-21T15:00:00Z',''),('2026-12-27T15:00:00Z','d27'),('2026-12-27T19:30:00Z','d27'),('2026-12-28T15:00:00Z','d28'),('2026-12-29T15:00:00Z','')]
L=lambda w:{(r['date'],r['sport'],r['pid'],r['market']):r for f in sorted(glob.glob(w+'/log/lines-*.csv')) for r in csv.DictReader(open(f))}
SL=lambda w:json.load(open(w+'/log/slips.json'));F=lambda w,f:json.load(open(f'{w}/log/{f}')) if os.path.exists(f'{w}/log/{f}') else None
def step(k,w,now,d,app):json.dump({'games':{}},open(w+'/notes.json','w'));return run.go(E[k],w,now,sorted(glob.glob(O+d+'/odds-*.json')) if d else [],app)
KEEP=('res','ret','pay','k','size','date','sport','legs')
sid=lambda s:json.dumps({k:v for k,v in s.items() if k in('date','sport','size','k','kind','ov','g','side')}|{'L':[(l.get('pid'),l.get('m'),l.get('l'),l.get('s')) for l in s.get('legs',[])]},sort_keys=True)
def same(a,b):  # every field the first had, unchanged
  if isinstance(a,dict):return all(k in b and same(v,b[k]) for k,v in a.items() if k not in('gv','nv'))
  if isinstance(a,list):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
  return a==b
for app in('','pp'):
  P={}
  for name,plan in(('live all along','ooooooo'),('fixed for five steps, then back','nnnnnoo'),('fixed until graded, then back','nnnnnno')):
    w=f'{O}rb_{len(P)}{app}';shutil.rmtree(w,ignore_errors=True);os.makedirs(w+'/log');keep=None
    for i,((now,d),k) in enumerate(zip(S,plan)):
      if i and plan[i-1]=='n' and k=='o':keep=(SL(w),L(w),F(w,'star.json'),F(w,'older.json'))
      B=step({'o':'old','n':'new'}[k],w,now,d,app)
    P[name]=(w,B);s1,l1=SL(w),L(w);tag=f"{app or 'ud'}, {name}:"
    if not keep:continue
    s0,l0,st,ol=keep;g=[(a,b) for a,b in zip(s0,s1) if a['res']]
    say(f'{tag} slips graded before going back, result, money and legs the same',all(same(a,b) for a,b in g) and len(s1)>=len(s0),f'{len(g)} graded of {len(s0)}')
    q=[k for k,r in l0.items() if r['res']!=''];say(f'{tag} lines graded before going back the same',all(l1[k]['res']==l0[k]['res'] for k in q),f'{len(q)} graded')
    w_=[k for k,r in l0.items() if r['res']==''];say(f'{tag} lines still open: finished by the live version or still open, none lost',all(k in l1 for k in w_),f"{len(w_)} open, {sum(l1[k]['res']!='' for k in w_)} finished after")
    wn=[(a,b) for a,b in zip(s0,s1) if not a['res']];say(f'{tag} open slips: none lost, picks and payout untouched',all(same({k:v for k,v in a.items() if k not in('res','ret','legs')},b) and [(l.get('pid'),l.get('m'),l.get('l')) for l in a['legs']]==[(l.get('pid'),l.get('m'),l.get('l')) for l in b['legs']] for a,b in wn),f"{len(wn)} open, {sum(bool(b['res']) for _,b in wn)} finished after")
    s_=F(w,'star.json');say(f'{tag} Prop of the day log kept, only an open one gets its result',all(same({k:v for k,v in x.items() if v not in(None,'') or k not in x or x.get('res')},y) for x,y in zip(st or [],s_ or [])) and len(s_ or [])>=len(st or []),[[k for k in x if x[k]!=y.get(k)] for x,y in zip(st or [],s_ or [])])
    # Record as the live version shows it after going back, against the live version all along
    wo,Bo=P['live all along'];lo,so=L(wo),SL(wo)
    dl=[k for k in lo if k in l1 and lo[k]['res']!=l1[k]['res']];ds=[(a['res'],b['res'],a.get('ret'),b.get('ret')) for a,b in zip(so,s1) if (a['res'],a.get('ret'))!=(b['res'],b.get('ret'))]
    print('    against the live version all along: lines',len(lo),len(l1),'different results',len(dl),collections.Counter(('void' if lo[k]['res']=='void' else 'none' if lo[k]['res']=='' else 'number')+' -> '+('void' if l1[k]['res']=='void' else 'none' if l1[k]['res']=='' else 'number') for k in dl).most_common(),'| slips',len(so),len(s1),'different result or money',len(ds),ds[:5])
    for sp in('nfl','nba'):
      a,b=Bo['sports'][sp]['rec'],B['sports'][sp]['rec'];say(f'{tag} Record in {sp} has every part and the same tables',set(a or {})==set(b or {}),'parts that differ: '+str([k for k in (a or {}) if a[k]!=b.get(k)]))
    rows=[sum(x!=y for x,y in zip(Bo['sports'][sp]['rows'],B['sports'][sp]['rows'])) for sp in('nfl','nba')];say(f'{tag} no pick on the board differs',rows==[0,0],rows)
    B2=step('new',w,'2026-12-29T16:00:00Z','',app);s2,l2=SL(w),L(w);say(f'{tag} forward again: every result the same',all(same(a,b) for a,b in zip(s1,s2) if a['res']) and all(l2[k]['res']==r['res'] for k,r in l1.items() if r['res']!=''),f'{len(s2)} slips, {len(l2)} lines')
print('ROLLBACK ENGINE RESULT','PASS' if not bad else f'{bad} FAILED')
