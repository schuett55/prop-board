"""Today's locked board through two engines, no odds requests. The board's own lines, chances and multipliers are turned back into engine input, the clock is set to the minute the board was made, and both engines start from the same saved history. Nothing is published. Counts only, no names or prices.
python dev/zeros_board.py OLD_ENGINE NEW_ENGINE BOARD.json HISTORY.json"""
import sys,os,json,io,re,zipfile,shutil,subprocess,collections,csv
from common import unlock
OLD,NEW,BF,HF=sys.argv[1:5];PP=os.environ.get('APP')=='pp';J=json.loads(unlock(json.load(open(BF))));AT_=J.get('at');J=J['pp'] if PP else J;SRC=open(OLD).read();AT=AT_ or json.load(open(BF)).get('at');R='/tmp/zboard';shutil.rmtree(R,ignore_errors=True);os.makedirs(R+'/odds')
n={};i=SRC.index('\nLAB={');exec('import re\n'+SRC[i:SRC.index('\n',SRC.index('for sp_ in PMK:'))],n);LAB=n['LAB'];cut=float(re.search(r'TDCUT=([\d.]+)',SRC)[1]);am=lambda q:100*(1-q)/q if q<.5 else -100*q/(1-q);SP=dict(nfl='football_nfl',nba='basketball_nba');files=[];notes={};lost=collections.Counter()
TB=dict(Moneyline='h2h');own=re.search(r"OWN='?(\w+)",SRC);own='prizepicks' if PP else 'underdog'
for sp in('nfl','nba'):
  S=J['sports'][sp];M={v:k for k,v in LAB[sp].items()};X=collections.defaultdict(lambda:collections.defaultdict(lambda:collections.defaultdict(list)));q=set();T={k:v for k,v in re.findall(r"'([\w@]+)':'([^']+)'",re.search(r"\nTEAM=\{[^\n]*",SRC)[0])} if re.search(r"\nTEAM=\{",SRC) else {}
  for r in S['rows']:
    mk=M.get(r['m'])
    if r.get('tm'):
      t=next((k for k,v in T.items() if v==r['m']),None)
      if not t or not (r.get('hm') or t.startswith('totals')):continue
      b,_,p=t.partition('@');l=r['l'];f=r['f'];pt=l if b=='totals' else -l
      for z in range(max(1,r['n'])):X[r['g']][f'book{z}'][b,p,'main'].append([dict(name='Over' if b=='totals' else 'h',side='home',price=am(f*1.00001),point=None if b=='h2h' else pt),dict(name='Under' if b=='totals' else 'a',side='away',price=am((1-f)*1.00001),point=None if b=='h2h' else pt if b=='totals' else -pt)])
      continue
    if not mk:lost['kind not known']+=1;continue
    b,_,p=mk.partition('@');f=min(.98,max(.02,r['f']));N=dict(description=r['p'],point=r['l'])
    if r.get('q'):q.add(r['p'])
    if b=='player_1st_td':lost['first touchdown, for looking only']+=1;continue
    if r['om'] or r['um']:X[r['g']][own][b,p,''].append([dict(N,name=s,price=100,payout_multiplier=v,dfs_odds_type='standard') for s,v in(('Over',r['om']),('Under',r['um'])) if v])
    for z in range(r['n']):
      X[r['g']][f'book{z}'][b,p,''].append([dict(name='Yes',description=r['p'],price=am(min(.98,f/cut)))] if b=='player_anytime_td' else [dict(N,name='Over',price=am(f*1.00001)),dict(N,name='Under',price=am((1-f)*1.00001))])
  notes[sp]=dict(out=sorted({i['p'] for g in S['games'] for i in g.get('inj') or [] if i.get('s')=='out'}),q=sorted(q|{i['p'] for g in S['games'] for i in g.get('inj') or [] if i.get('s')=='q'}))
  for g in S['games']:
    a,h=g['n'].split(' at ');d=dict(id=sp+g['k'],sport_key=SP[sp],away_team=a,home_team=h,commence_time=g['t'],bookmakers=[dict(key=bk,last_update=AT,markets=[dict(key=b,period=p or None,line_type='main',last_update=AT,outcomes=o) for (b,p,_),L in v.items() for o in L]) for bk,v in X[g['k']].items()]);f=f"{R}/odds/{sp}-{len(files)}.json";json.dump(d,open(f,'w'));files.append(f);notes.setdefault('games',{})[g['k']]=dict(x=g.get('x',''),wind=g.get('w') or 0)
H=zipfile.ZipFile(io.BytesIO(unlock(json.load(open(HF)))));LG_='pp/log/' if PP else 'log/';print('ZB BOARD','PrizePicks' if PP else 'Underdog');B={};G={}
for tag,e in(('old',OLD),('new',NEW)):
  W=f'{R}/{tag}';os.makedirs(W);H.extractall(W);PP and (shutil.rmtree(W+'/log',ignore_errors=True),shutil.move(W+'/pp/log',W+'/log'));json.dump(notes,open(W+'/notes.json','w'));s=open(e).read();k="NOW=pd.Timestamp.now(tz='UTC')";assert s.count(k)==1;s=s.replace(k,f"NOW=pd.Timestamp('{AT}').tz_convert('UTC') if pd.Timestamp('{AT}').tzinfo else pd.Timestamp('{AT}',tz='UTC')")
  if tag=='new':s=s.replace('import pandas as pd\n','import pandas as pd\n',1)
  f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..',f'_zb_{tag}.py');open(f,'w').write(s);r=subprocess.run([sys.executable,f,W]+files,capture_output=True,text=True,env={**os.environ,'CACHE':R+'/cache'});os.remove(f)
  if r.returncode:sys.exit(f'ZB {tag} engine failed: '+(r.stderr.strip().split('\n') or ['?'])[-1][:200])
  print('ZB',tag,'warnings',[x[:110] for x in r.stdout.split('\n') if x.startswith('WARNING')]);B[tag]=json.loads(open(W+'/data.js').read()[len('window.BOARD='):-1].replace('<\\/','</'));G[tag]=dict(s=json.load(open(W+'/log/slips.json')),l=[r for x in sorted(os.listdir(W+'/log')) if x.startswith('lines-') for r in csv.DictReader(open(W+'/log/'+x))])
K=lambda r:(r['g'],r['p'],r['m'],r['l']);bad=0
print('ZB board made',AT,'left out of the rebuild',dict(lost))
F_=['gi','lg','av','se','ha','vs','rk','v','gp','sn','us','cu','tp','bu','tx','sm','uc','lc','sy','ru']
for sp in('nfl','nba'):
  for x in(J,B['old'],B['new']):
    for r in x['sports'][sp]['rows']:
      if r.get('gi') is not None:r['gi']=x['sports'][sp]['gl'][r['gi']]  # the chart's own game labels, not their place in the list
  L,o,w=[{K(r):r for r in x['sports'][sp]['rows'] if not r.get('tm')} for x in(J,B['old'],B['new'])];c=L.keys()&o.keys();same=collections.Counter(x for k in c for x in F_ if L[k].get(x)==o[k].get(x))
  print(f"ZB {sp} IS THE REBUILD RIGHT? lines on the real board {len(L)}, rebuilt with the live engine {len(o)}, in both {len(c)}. Fields equal to the real board:",{x:f'{100*same[x]/max(1,len(c)):.1f}%' for x in F_})
  print(f"ZB {sp}   chance within .002: {sum(abs(L[k]['f']-o[k]['f'])<=.002 for k in c)}, books equal {sum(L[k]['n']==o[k]['n'] for k in c)}, multipliers equal {sum(L[k]['om']==o[k]['om'] and L[k]['um']==o[k]['um'] for k in c)}")
  c=o.keys()&w.keys();ch=collections.Counter(x for k in c for x in sorted(set(o[k])|set(w[k])) if o[k].get(x)!=w[k].get(x));kinds=collections.Counter(k[2] for k in c if o[k]!=w[k])
  print(f"ZB {sp} BEFORE AND AFTER: lines {len(o)} and {len(w)}, lines that differ at all {sum(o[k]!=w[k] for k in c)}, fields {dict(ch)}");assert all(len(r['gi'])==len(r['v']) for r in w.values() if r.get('gi') is not None),'a chart has more labels than bars';print(f"ZB {sp}   by kind",dict(kinds.most_common(14)))
  h=lambda r:sum(v>r['l'] for v in r['lg']);print(f"ZB {sp}   last 10 hit count changes on {sum(h(o[k])!=h(w[k]) or len(o[k]['lg'])!=len(w[k]['lg']) for k in c)}, chances, books or multipliers change on {sum((o[k]['f'],o[k]['n'],o[k]['om'],o[k]['um'])!=(w[k]['f'],w[k]['n'],w[k]['om'],w[k]['um']) for k in c)}")
  key=lambda s:(s['sport'],s['date'],s['size'],s.get('k'),s.get('ov'),s.get('g'));lg=lambda s:[(l['pid'],l['mk'],l['l'],l['s']) for l in s['legs']]
  a,b=[{key(s):lg(s) for s in G[t]['s'] if s['sport']==sp and not s.get('res')} for t in('old','new')];print(f"ZB {sp} SLIPS not graded yet: {len(a)} and {len(b)}, the same {sum(a.get(k)==v for k,v in b.items())}")
  for x in('swing','swc','hot','mix','fits','story','star'):print(f"ZB {sp}   {x}: {'same' if B['old']['sports'][sp].get(x)==B['new']['sports'][sp].get(x) else 'DIFFERENT'}",end='')
  print();a,b=B['old']['lv'][sp],B['new']['lv'][sp];print(f"ZB {sp} LIVE NOW notes {len(a)} and {len(b)}, differ {sum(a.get(k)!=v for k,v in b.items())}, below 0 after halftime on a stat that can't be: old {sum(z<0 for k,x in a.items() for z in x['v'] if 'yds' not in k)} new {sum(z<0 for k,x in b.items() for z in x['v'] if 'yds' not in k)}")
g=lambda t:{(r['date'],r['sport'],r['pid'],r['market']):r['res'] for r in G[t]['l'] if r['res']!=''};a,b=g('old'),g('new');old_=[{json.dumps(s,sort_keys=True) for s in G[t]['s'] if s.get('res')} for t in('old','new')]
hist=[r for x in H.namelist() if x.startswith(LG_+'lines-') for r in csv.DictReader(io.StringIO(H.read(x).decode()))];z={(r['date'],r['sport'],r['pid'],r['market']):r['res'] for r in hist if r['res']!=''};hs=[s for s in json.loads(H.read(LG_+'slips.json')) if s.get('res')]
print(f"ZB HISTORICAL GRADING lines graded before {len(z)}, old engine now {len(a)}, new {len(b)}, differ between engines {sum(a.get(k)!=b.get(k) for k in a.keys()|b.keys())}, changed from what was saved {sum(b.get(k)!=v for k,v in z.items())}")
ks=lambda s:(s['sport'],s['date'],s['size'],s.get('k'),s.get('ov'),s.get('g'),tuple((l['pid'],l['mk'],l['l'],l['s']) for l in s['legs']));nw={ks(s):s['res'] for s in G['new']['s']};print(f"ZB slips graded before {len(hs)}, result changed {sum(nw.get(ks(s))!=s['res'] for s in hs)}, graded slips differ between engines {len(old_[0]^old_[1])}")
print('ZB RECORD tables', {sp:'same' if B['old']['sports'][sp]['rec']==B['new']['sports'][sp]['rec'] else 'DIFFERENT' for sp in('nfl','nba')})
