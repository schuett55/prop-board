"""The morning grading audit, for the first grades from PropLine box scores. Counts and reasons only: no names, lines, odds or results. Reads, never writes. No PropLine request.
python dev/gradeaudit.py BACKUP_BRANCH [BACKUP_BRANCH ...] [copies=SHA,SHA,...]   first one = the last save before the new box scores. copies: every saved history since then, so the mark on each grade can be found in the very copy it was made from
python dev/gradeaudit.py selftest                            made-up games, each with one fault put in on purpose
Every new basketball grade is worked out a second time here, straight from the saved box score, without the app's own code."""
import io,json,csv,re,sys,os,math,hashlib,zipfile,subprocess,unicodedata,collections as C
ST=['points','rebounds','assists','threes','steals','blocks','turnovers'];SUM=dict(points_rebounds_assists=ST[:3],points_rebounds=ST[:2],points_assists=['points','assists'],rebounds_assists=['rebounds','assists'],blocks_steals=['blocks','steals'])
def get(b):
  from common import unlock
  subprocess.check_call(['git','fetch','-q','--depth','1','origin',b]);f=[x for x in subprocess.check_output(['git','ls-tree','--name-only','FETCH_HEAD'],text=True).split() if x.endswith('.json')]
  z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(subprocess.check_output(['git','show','FETCH_HEAD:'+f[0]])))));return {n:z.read(n) for n in z.namelist()}
def rows(Z,pre):return [dict(r,_f=f) for f in sorted(Z) if f.startswith(pre+'log/lines-') for r in csv.DictReader(io.StringIO(Z[f].decode()))]
def slips(Z,pre):
  f=pre+'log/slips.json';o=json.loads(Z[f]) if f in Z else [];return o if isinstance(o,list) else [x for v in o.values() for x in v]
def store(Z):
  import gzip
  f=next((x for x in Z if x.endswith('nbabox.json.gz')),None);return json.loads(gzip.decompress(Z[f])) if f else None
PERIOD=('','q1','h1');TEAMBET=('h2h','spreads','totals')
def num(x):  # a real, finite number, or None. 'nan' and 'inf' are not grades
  try:v=float(x)
  except (TypeError,ValueError):return None
  return v if math.isfinite(v) else None
def mark(g):return hashlib.sha256(json.dumps([g.get(k) for k in('nba','d','h','a','s','p','q','per','sat')],sort_keys=True).encode()).hexdigest()[:12]  # worked out here from the saved box score: league number, day, teams, score, players, quarters, inactive
def label(x,g):return isinstance(x,str) and x.count('@')==1 and x.split('@')==[g['a'],g['h']]  # away@home
ID=lambda r:(r.get('date'),r.get('sport'),r.get('pid') or r.get('team'),r.get('market'),num(r.get('line')) if num(r.get('line')) is not None else r.get('line'))  # one bet, whatever file it sits in and however its line is written
K=lambda r:tuple(r.get(c) for c in('date','sport','team','pid','market','line','_f'))
a_=lambda x:x.startswith('copies=')
def audit(OLD,B,key,out=print,copies=()):
  BAD=C.Counter();S=store(B)
  if S is None:out('GA no box score file in the saved history');return C.Counter({'no box score file':1})
  def fault(w,n=1):
    if n:BAD[w]+=n
  # the box scores, by team and day
  T={};WHO={};names=C.defaultdict(set)
  for i,g in S['g'].items():
    for t in(g['h'],g['a']):
      if (t,g['d']) in T:fault('a team with two games on a day')
      T[t,g['d']]=(i,g)
    for p,v in g['p'].items():WHO.setdefault(p,(S.get('who',{}).get(p) or ['','',''])[2] if len(S.get('who',{}).get(p) or [])>2 and S['who'][p][2] else v[0]);names[key(WHO[p])].add(p)
    for p,v in g.get('sat',{}).items():w=S.get('who',{}).get(p) or [];WHO.setdefault(p,w[2] if len(w)>2 and w[2] else v[0]);names[key(WHO[p])].add(p)
    for p,v in g['p'].items():names[key(v[0])].add(p)
  dis=S.get('dis',{});MARK=C.defaultdict(dict)
  for z in [S,*copies]:
    for i,g in (z or {}).get('g',{}).items():MARK[i].setdefault(mark(g),g)
  def truth(pid,m,t,d,rec=None):  # -> (number, 'void' or None, why not). rec: the copy its mark belongs to
    if (t,d) not in T:return None,'no box score for that game yet'
    i,g=T[t,d];g=rec or g;D=dis.get(i,{});b,at,per=str(m).partition('@')
    if per not in PERIOD or at and not per:return None,'a period this app does not have'
    if not b.startswith('player_') and b not in TEAMBET:return None,'a bet type this audit does not know'
    if not b.startswith('player_'):
      if D.get('team'):return None,'the score is disputed'
      s=g['s'] if not per else g['per'] and g['per'][0 if per=='q1' else 1]
      if not s:return None,'no team quarters'
      return float(sum(s) if b=='totals' else (s[0]-s[1])*(1 if t==g['h'] else -1)),''
    P=names.get(pid,set());stat=b[7:];cs=SUM.get(stat,[stat])
    if len(P)>1 and len({p for p in P if p in g['p'] or p in g.get('sat',{})})!=1:return None,'two men with one name' if any(p in g['p'] for p in P) else 'nobody can say if he played'
    p=next((p for p in P if p in g['p']),None)
    if p is None:
      w=[g['sat'][p][1] for p in P if p in g.get('sat',{})]
      return (None,'nobody can say if he played') if not w else ('void','') if w==[t] else (None,'he was inactive for the other team')
    if stat not in ST and stat not in SUM:return None,'a stat this audit does not know'
    if g['p'][p][1]!=t:return None,'he was with another team'
    if set(D.get('full',{}).get(p,()))&{stat,*cs} or per and set(D.get('part',{}).get(p,()))&{stat,*cs}:return None,'a disputed number'
    if not per:
      if any(c not in ST for c in cs):return None,'a stat this audit does not know'
      return float(sum(g['p'][p][3+ST.index(c)] for c in cs)),''
    if not g.get('q') or p not in g['q']:return None,'no quarter numbers for the game'
    j=0 if per=='q1' else 3;v=[g['q'][p][j+ST.index(c)] if c in ST[:3] else None for c in cs]
    return (None,'his quarter numbers do not add up or are missing') if None in v else (float(sum(v)),'')
  def source(src,t,d):
    m=re.fullmatch(r'propline/(\S+) ([0-9a-f]{12})',src or '')
    if not m:return 'no source on it'
    return 'its source is another game' if (t,d) not in T or T[t,d][0]!=m[1] else '' if m[2] in MARK[m[1]] else 'its mark fits no saved copy of that box score'
  def copy_(src):  # the box score a grade was made from
    m=re.fullmatch(r'propline/(\S+) ([0-9a-f]{12})',src or '');return MARK.get(m[1],{}).get(m[2]) if m else None
  def bet(l,d,r,who):  # one pick with a side: its source, its game, its result
    w=source(l.get('src'),l['t'],d);fault(f'{who}: '+w,bool(w));v,why=truth(l['pid'],l['mk'],l['t'],d,copy_(l.get('src')))
    if l.get('g') and (l['t'],d) in T:fault(f'{who}: the game on it is not the game it was graded from',not label(l['g'],T[l['t'],d][1]))
    n=num(l.get('l'));want=None if v is None or n is None or l.get('s') not in('o','u') else 'void' if v=='void' else 'push' if v==n else 'won' if (v>n)==(l['s']=='o') else 'lost'
    fault(f'{who} graded wrong',want!=r);return v
  res={}
  for pre,nm in(('','Underdog'),('pp/','PrizePicks')):
    R=rows(B,pre);I=C.defaultdict(list)
    for r in R:I[K(r)].append(r)
    Y=C.defaultdict(list)
    for r in R:Y[ID(r)].append(r)
    dup=sum(len(v)-1 for v in Y.values());fault('a graded line saved twice',sum(len(v)-1 for v in Y.values() if any(r['res'] for r in v)));fault('a waiting line saved twice',sum(len(v)-1 for v in Y.values() if not any(r['res'] for r in v)))
    y_=C.Counter(json.dumps([s.get(k) for k in('date','sport','size','k','g','ov')]) for s in slips(B,pre) if s['date']>='2026-12-31');fault('a slip saved twice',sum(n-1 for n in y_.values()))
    base=C.Counter()
    for n,(bn,A) in enumerate(OLD):
      g=ch=lo=0
      for r in rows(A,pre):
        if n==0 and r['res']:base[K(r)]+=1
        if not r['res']:continue
        g+=1;q=I.get(K(r))
        if not q:lo+=1
        elif not any(all(r[c]==x.get(c) for c in r if c!='_f') for x in q):ch+=1
      a=[json.dumps(s,sort_keys=True) for s in slips(A,pre) if s.get('res')];y=C.Counter(json.dumps(s,sort_keys=True) for s in slips(B,pre));sc=sum(k not in y for k in a)
      # a lost slip may still get its last legs filled in. That is how it has always worked, so look closer
      core=C.Counter(json.dumps([s.get(k) for k in('date','sport','size','k','g','ov','res','ret')]+[[l['pid'],l['mk'],l['l'],l['s'],l['x']] for l in s['legs']]) for s in slips(B,pre));real=sum(json.dumps([s.get(k) for k in('date','sport','size','k','g','ov','res','ret')]+[[l['pid'],l['mk'],l['l'],l['s'],l['x']] for l in s['legs']]) not in core for s in slips(A,pre) if s.get('res'))
      legch=0;J={json.dumps([s.get(k) for k in('date','sport','size','k','g','ov')]):s for s in slips(B,pre)}
      for s in slips(A,pre):
        q=J.get(json.dumps([s.get(k) for k in('date','sport','size','k','g','ov')]))
        if q and s.get('res'):legch+=sum(bool(l.get('r')) and not any(l['pid']==x['pid'] and l['mk']==x['mk'] and l['r']==x.get('r') for x in q['legs']) for l in s['legs'])
      out(f'GA {nm}: saved grades against {bn}: lines {g}, changed {ch}, lost {lo} | slips {len(a)}, result or picks changed {real}, a graded leg changed {legch}, only later legs filled in {sc-real}')
      fault('a saved line grade changed',ch);fault('a saved line grade lost',lo);fault('a saved slip result changed',real);fault('a saved leg result changed',legch)
      f=pre+'log/star.json'
      if f in A:
        x=[json.dumps(s,sort_keys=True) for s in json.loads(A[f]) if isinstance(s,dict) and s.get('res')] if isinstance(json.loads(A[f]),list) else [];z=C.Counter(json.dumps(s,sort_keys=True) for s in json.loads(B[f])) if f in B and x else {};fault('a saved Prop of the Day changed',sum(k not in z for k in x))
    new=[r for r in R if r['res'] and not base[K(r)]];fault('a grade that is not a number',sum(r['res'] not in('','void') and num(r['res']) is None for r in R));by=C.Counter();W=C.Counter();V=C.Counter();chk=C.Counter()
    for r in new:
      by[r['date'],r['sport']]+=1;V[r['sport'],'void' if r['res']=='void' else 'result']+=1
      if r['sport']!='nba':fault('a football grade with a basketball source',bool(r.get('src')));chk['football, not worked out again here']+=1;continue
      w=source(r.get('src'),r['team'],r['date']);fault('a new grade: '+w,bool(w));g=copy_(r.get('src'));v,why=truth(r['pid'],r['market'],r['team'],r['date'],g);chk['marks found in a saved copy']+=g is not None
      if (r['team'],r['date']) in T:fault('a new grade: the game on the line is not the game it was graded from',not label(r.get('game'),T[r['team'],r['date']][1]))
      if g is not None and truth(r['pid'],r['market'],r['team'],r['date'])[0]!=v:chk['box score changed after the grade']+=1
      if r['res']!='void' and num(r['res']) is None:continue
      if v is None:fault('graded, but '+why);chk['should have waited']+=1
      elif v=='void' or r['res']=='void':fault('void against a result',v!=r['res']);chk['voids checked']+=1
      else:fault('a wrong number',abs(float(r['res'])-v)>1e-9);chk['numbers worked out again']+=1
    last=max([r['date'] for r in R if r['res'] and r['sport']=='nba'],default='')
    for r in R:
      if r['res']:continue
      if r['sport']=='nba':
        v,why=truth(r['pid'],r['market'],r['team'],r['date']);done=(r['team'],r['date']) in T
        W[r['date'] if r['date']>='2026-12-28' else 'older',why if v is None else 'READY BUT NOT GRADED' if (r['team'],r['date']) in T else why]+=1
    out(f'GA {nm}: new grades {len(new)}',dict(sorted(by.items())),dict(V),'| checked',dict(chk),'| lines saved twice',dup)
    for k,n in sorted(W.items()):out(f'GA {nm}: waiting, basketball, {k[0]}: {k[1]}: {n}')
    out(f'GA {nm}: waiting, football',dict(sorted(C.Counter(r['date'] if r['date']>='2026-12-28' else 'older' for r in R if not r['res'] and r['sport']=='nfl').items())))
    fault('ready but not graded',sum(n for k,n in W.items() if 'READY' in k[1]))
    sl=C.Counter()
    for s in slips(B,pre):
      if s['sport']!='nba' or s['date']<'2026-12-31':continue
      sl[s['date'],s.get('res') and 'graded' or 'waiting']+=1
      for l in s['legs']:
        if not l.get('r') or not l.get('src'):
          if l.get('r') and s['date']>='2027-01-01':fault('a slip leg without a source')
          continue
        bet(l,s['date'],l['r'],'a slip leg');sl['legs checked']+=1
      if s.get('res') and s['date']>='2027-01-01':
        L=[l.get('r') for l in s['legs']];w='lost' if 'lost' in L else 'won' if L.count('won')>1 and all(L) else 'refund' if all(L) else None;fault('a slip result that does not follow from its legs',w!=s['res'])
    out(f'GA {nm}: basketball slips since Dec 31',{str(k):v for k,v in sorted(sl.items(),key=str)});res[nm]={(r['date'],r['pid'],r['market'],r['team']):r['res'] for r in new if r['sport']=='nba'}
  # Prop of the Day, Underdog only. Its result and the number under it
  sf=json.loads(B['log/star.json']) if 'log/star.json' in B else [];b0=json.loads(OLD[0][1]['log/star.json']) if OLD and 'log/star.json' in OLD[0][1] else [];done={(x['date'],x['sport'],x['pid'],x['mk']) for x in b0 if x.get('res')};sc=C.Counter();LN={(r['date'],r['pid'],r['market']):r['res'] for r in rows(B,'') if r['res']}
  fault('two Props of the Day on one day',sum(n-1 for n in C.Counter((x['date'],x['sport']) for x in sf).values()))
  for x in sf:
    if not x.get('res'):sc[x['sport'],'waiting']+=1;continue
    if (x['date'],x['sport'],x['pid'],x['mk']) in done:sc['graded before, unchanged or counted above']+=1;continue
    sc[x['sport'],'newly graded']+=1;a=num(x.get('a'))
    if x['res']!='void' and a is None:fault('Prop of the Day: no number under its result')
    if x['sport']=='nba':
      v=bet(x,x['date'],x['res'],'Prop of the Day');fault('Prop of the Day: a wrong number under it',x['res']!='void' and a!=v)
    elif x['res']!='void' and a is not None:fault('Prop of the Day graded wrong',x['res']!=('push' if a==x['l'] else 'won' if (a>x['l'])==(x['s']=='o') else 'lost'))
    q=LN.get((x['date'],x['pid'],x['mk']));fault('Prop of the Day against its own line',q is not None and (q=='void')!=(x['res']=='void') or q not in(None,'void') and a is not None and num(q)!=a);sc['also found as a line']+=q is not None
  for x in sf:
    if x['sport']=='nba' and not x.get('res') and (x['t'],x['date']) in T:fault('Prop of the Day: ready but not graded',truth(x['pid'],x['mk'],x['t'],x['date'])[0] is not None)
  out('GA Prop of the Day:',{str(k):v for k,v in sorted(sc.items(),key=str)})
  order=sum(not label(r['game'],T[r['team'],r['date']][1]) for p_ in('','pp/') for r in rows(B,p_) if r['sport']=='nba' and (r['team'],r['date']) in T);out('GA basketball lines on file whose game label differs from the box score, old ones too:',order)
  out('GA box score copies looked through for marks:',1+len(copies),'| different versions of a game',sum(len(v)-1 for v in MARK.values()))
  a,b=res['Underdog'],res['PrizePicks'];c=set(a)&set(b);fault('the two boards disagree on a result',sum(a[k]!=b[k] for k in c));out('GA both boards graded the same player and stat:',len(c))
  G=S['g'].values();out('GA box scores: on file',len(S['g']),'| held back',len(S.get('held',{})),dict(C.Counter(h.get('why','') for h in S.get('held',{}).values())),'| without quarters, by month',dict(sorted(C.Counter(S['g'][i]['d'][:7] for i in S.get('noq',{}) if i in S['g']).items())),'| still to look at',len(S.get('open',{})),'| corrections kept',sum(map(len,S.get('was',{}).values())))
  for d in sorted({g['d'] for g in G})[-4:]:
    g=[x for x in G if x['d']==d];out(f'GA games {d}:',len(g),'| second look done',sum(x['n']>1 for x in g),'| lineup in',sum(x.get('lu')=='ok' for x in g),'| with quarters',sum(bool(x.get('q')) for x in g),'| quarter numbers left out',sum(x.get('qno') or 0 for x in g))
  out('GA open questions between the two sources: games',len(dis),'(46 when it went live)');fault('the list of open questions changed',len(dis)!=46 and not getattr(audit,'test',0))
  out('GA FAULTS',dict(BAD) or 'none');return BAD
def selftest():
  import gzip,copy;audit.test=1
  key=lambda x:unicodedata.normalize('NFKD',x).encode('ascii','ignore').decode().lower()
  def P(n,t,*v):return [n,t,30.,*v,10,4,2,1]
  g=dict(nba='0022600500',d='2027-01-01',h='AAA',a='BBB',s=[110,100],per=[[30,25],[60,50]],n=1,lu='ok',qno=0,p={'nba:1':P('Al One','AAA',20,5,7,2,1,0,3),'nba:2':P('Bo Two','BBB',11,9,1,0,0,2,1)},q={'nba:1':[6,1,2,12,3,None],'nba:2':[2,3,0,4,5,1]},sat={'nba:3':['Cy Three','AAA'],'nba:5':['Ed Five','BBB']})
  S=dict(g={'77':g},who={},held={},noq={},open={},dis={'77':{'full':{'nba:2':['rebounds']}}});H=['date','sport','game','team','pid','market','line','res','gv','src'];s='propline/77 '+mark(g)
  def L(t,p,m,res='',d='2027-01-01',sp='nba',src=None,l='5.5'):return [d,sp,'BBB@AAA',t,p,m,l,res,'2' if res else '',(s if res and sp=='nba' else '') if src is None else src]
  good=[L('AAA','al one','player_points','20.0'),L('AAA','al one','player_points_rebounds_assists','32.0'),L('AAA','al one','player_points@q1','6.0'),L('AAA','cy three','player_points','void'),L('BBB','bo two','player_rebounds'),L('AAA','al one','player_assists@h1'),L('AAA','dd four','player_points'),L('AAA','','totals','210.0'),L('BBB','','spreads','-10.0'),L('XX','q b','player_pass_yds','250.0',sp='nfl'),L('AAA','old man','player_points','9.0',d='2026-12-28',src='')]
  legs=lambda a='won',b='won':[dict(pid='al one',mk='player_points',t='AAA',l=5.5,s='o',x=1,r=a,src=s),dict(pid='bo two',mk='player_points',t='BBB',l=5.5,s='o',x=1,r=b,src=s)]
  sl=[dict(date='2027-01-01',sport='nba',size=3,legs=legs(),res='won',ret=9),dict(date='2026-12-28',sport='nba',size=3,legs=legs(),res='won',ret=9)]
  star=[dict(date='2026-12-30',sport='nba',t='AAA',pid='al one',mk='player_points',l=5.5,s='o',res='won',a=9.,g='BBB@AAA'),dict(date='2027-01-01',sport='nba',t='AAA',pid='al one',mk='player_points',l=5.5,s='o',res='won',a=20.,g='BBB@AAA',src=s)]
  def Z(R,sl,S,star=star):
    f=io.StringIO();w=csv.writer(f);w.writerow(H);w.writerows(R);o={}
    for pre in('','pp/'):o[pre+'log/lines-2027-01.csv']=f.getvalue().encode();o[pre+'log/slips.json']=json.dumps(sl).encode()
    o['log/star.json']=json.dumps(star).encode();o['log/nbabox.json.gz']=gzip.compress(json.dumps(S).encode());return o
  A=Z([good[-1]],[sl[1]],S,star[:1]);n=bad=0
  def t(name,want,R=good,q=sl,s_=S,st=star,cp=()):
    nonlocal n,bad
    B=audit([('before',A)],Z(R,q,s_,st),key,out=lambda *a:None,copies=cp);ok=(not B) if want is None else any(want in k for k in B);n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else dict(B))
  def sw(i,**k):
    R=[list(r) for r in good]
    for a,b in k.items():R[i][H.index(a)]=b
    return R
  def leg_(f):q=copy.deepcopy(sl);f(q);return q
  t('a clean morning: no fault',None);t('a wrong number','a wrong number',sw(0,res='21.0'));t('a wrong sum','a wrong number',sw(1,res='31.0'));t('a wrong quarter number','a wrong number',sw(2,res='20.0'))
  t('no source','no source',sw(0,src=''));t('the source of another game','another game',sw(0,src='propline/78 '+mark(g)));t('a disputed number graded','a disputed number',sw(4,res='9.0',gv='2',src=s));t('a missing half number graded as 0','quarter numbers',sw(5,res='0.0',gv='2',src=s))
  t('nobody knows if he played, graded void','nobody can say',sw(6,res='void',gv='2',src=s));t('inactive, graded as 0','void against a result',sw(3,res='0.0'));t('he played, graded void','void against a result',sw(0,res='void'))
  t('ready but left open','ready but not graded',sw(0,res='',gv='',src=''));t('an old grade changed','a saved line grade changed',sw(10,res='10.0'));t('an old grade gone','a saved line grade lost',good[:-1]);t('an old grade got a source later','a saved line grade changed',sw(10,src=s))
  t('a football grade with a basketball source','football',sw(9,src=s));t('a leg graded wrong','leg graded wrong',q=leg_(lambda q:q[0]['legs'][0].update(r='lost')));t('a slip won with a lost leg','does not follow',q=leg_(lambda q:q[0].update(res='lost')));t('an old slip changed','saved slip result',q=leg_(lambda q:q[1].update(res='lost')));t('an old leg changed','saved leg',q=leg_(lambda q:q[1]['legs'][0].update(r='lost')))
  t('a team margin the wrong way round','a wrong number',sw(8,res='10.0'));T2=copy.deepcopy(S);T2['dis']['77']['team']=True;t('a disputed score graded','the score is disputed',s_=T2)
  T3=copy.deepcopy(S);T3['g']['77']['q']=None;s3='propline/77 '+mark(T3['g']['77']);t('no quarters in the box score, still graded','no quarter numbers',sw(2,src=s3),s_=T3)
  # ChatGPT's five, January 1, 2027, each with a neighbour
  t('1. a graded line twice','graded line saved twice',good+[good[0]]);t('1b. twice, its line written another way','graded line saved twice',good+[sw(0,line='5.50')[0]]);t('1c. a waiting line twice','waiting line saved twice',good+[good[4]])
  for x in('nan','NaN','inf','-inf','abc',' '):t(f'2. a grade that says {x!r}','not a number',sw(0,res=x))
  t('2b. an old grade is NaN','not a number',sw(10,res='nan'));t('2c. a football grade is NaN','not a number',sw(9,res='nan'))
  for x in('q9','q2','h2','Q1','','ot1'):t(f'3. period @{x}','period',good+[L('AAA','al one','player_points@'+x,'20.0')])
  t('3b. a team bet on a period we do not have','period',good+[L('AAA','','totals@q9','210.0')]);t('3c. a stat nobody knows','does not know',good+[L('AAA','al one','player_dunks','20.0')]);t('3d. a bet type nobody knows','does not know',good+[L('AAA','','corners','20.0')])
  t('4. another game on the line','game on the line',sw(0,game='CCC@AAA'));t('4b. home and away turned round','game on the line',sw(0,game='AAA@BBB'));t('4c. no game on the line','game on the line',sw(0,game=''));t('4d. another game on a slip leg','game on it',q=leg_(lambda q:q[0]['legs'][0].update(g='CCC@AAA')))
  t('5. inactive for the other team, graded void','inactive for the other team',good+[L('AAA','ed five','player_points','void')]);t('5b. inactive for his own team is fine',None,good+[L('BBB','ed five','player_points','void')]);t('5c. the same on a slip leg','slip leg graded wrong',q=leg_(lambda q:q[0]['legs'][0].update(pid='ed five',r='void')))
  # Prop of the Day
  sp=lambda **k:[star[0],dict(star[1],**k)]
  t('Prop of the Day graded wrong','Prop of the Day graded wrong',st=sp(res='lost'));t('Prop of the Day, wrong number under it','wrong number under it',st=sp(a=21.));t('Prop of the Day, no number','no number under',st=sp(a=None));t('Prop of the Day, NaN under it','no number under',st=sp(a=float('nan')));t('Prop of the Day without a source','Prop of the Day: no source',st=sp(src=''))
  t('Prop of the Day, another game','Prop of the Day: the game',st=sp(g='CCC@AAA'));t('Prop of the Day void, he played','Prop of the Day graded wrong',st=sp(res='void'));t('Prop of the Day ready and left open','ready but not graded',st=sp(res='',src=None));t('an old Prop of the Day changed','saved Prop of the Day changed',st=[dict(star[0],res='lost'),star[1]]);t('two on one day','two Props',st=star+[star[1]])
  # every mark
  t('a mark nobody can find','fits no saved copy',sw(0,src='propline/77 '+'a'*12));t('a slip leg with a mark nobody can find','fits no saved copy',q=leg_(lambda q:q[0]['legs'][0].update(src='propline/77 '+'b'*12)))
  T4=copy.deepcopy(S);T4['g']['77']['p']['nba:1'][3]=22;T4['g']['77']['s']=[112,100]
  t('the box score was corrected later: the grade fits the older copy it names',None,[x for x in good if x[5]!='x'],s_=T4,cp=[S]);t('the same without the older copy: the mark is not found','fits no saved copy',s_=T4)
  t('a box score number changed behind its mark','fits no saved copy',s_=T4,cp=[T4])
  print('GRADE AUDIT TESTS',n,'failed',bad);return bad
if __name__=='__main__':
  if sys.argv[1]=='selftest':sys.exit(bool(selftest()))
  sys.path.insert(0,'.');src=open('engine.py').read();import re as _r
  ns={};m=_r.search(r'^def key\(x\):\n(?:[ \t]+.*\n)+',src,_r.M);exec('import re,unicodedata\n'+m[0],ns)
  cp=[x for a in sys.argv[1:] if a.startswith('copies=') for x in a[7:].split(',') if x];OLD=[(b,get(b)) for b in sys.argv[1:] if not a_(b)];sys.exit(bool(audit(OLD,get('history'),ns['key'],copies=[store(get(x)) for x in cp])))
