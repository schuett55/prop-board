"""Builds today's board twice from the same lines, with main's engine and with this branch's, and compares the slips. Publishes nothing. Prints totals only."""
import os,sys,json,subprocess,shutil,glob,collections
HERE=os.path.dirname(os.path.abspath(__file__));W=HERE+'/work'
if 'pull' in sys.argv:subprocess.run([sys.executable,HERE+'/run.py'],check=True)
shutil.rmtree(HERE+'/work0',ignore_errors=True);shutil.copytree(W,HERE+'/work0')
for w in(W,HERE+'/work0'):  # start both from the same saved slips
  p=w+'/log/slips.json'
  if os.path.exists(p):SL=json.load(open(p));json.dump([s for s in SL if s.get('res')],open(p,'w'))
B={}
for n,w,e in(('old',HERE+'/work0','engine_old.py'),('new',W,'engine.py')):
  r=subprocess.run([sys.executable,HERE+'/'+e,w]+sorted(glob.glob(w+'/odds-*.json')),capture_output=True,text=True)
  if r.returncode:sys.exit(n+' engine failed: '+r.stderr.strip().split('\n')[-1])
  B[n]=(json.loads(open(w+'/data.js').read()[len('window.BOARD='):-1].replace('<\\/','</')),[s for s in json.load(open(w+'/log/slips.json')) if not s.get('res')])
for sp in('nfl','nba'):
  o,n=[B[k][0]['sports'][sp]['rows'] for k in('old','new')];lc=[r for r in n if r.get('lc')]
  print(f"TRIAL {sp} lines {len(o)} and {len(n)}, marked long and poorly paid {len(lc)}, of them early {sum('@' in r['id'] if 'id' in r else bool(r.get('pd')) for r in lc)}, slip x lowest {min((1.87*r['om'] for r in lc if r['om']),default=0):.2f} middle {sorted(1.87*(r['om'] or 0) for r in lc)[len(lc)//2] if lc else 0:.2f}, with 3+ books {sum(r['n']>=3 for r in lc)}")
  L={(r['p'],r['m'],r['l']) for r in lc}
  print(f"TRIAL {sp} marked hardly runs it {sum(r.get('tp')==2 for r in n)}, overs only tax on {sum(bool(r.get('tx')) for r in n)}")
  for k in('old','new'):
    S=[s for s in B[k][1] if s['sport']==sp];C=collections.defaultdict(list)
    for s in S:C[s['size']].append(s)
    print(f'TRIAL {sp} {k}',' | '.join(f"size {z}: {len(q)} slips, marked legs {sum((l['p'],l['m'],l['l']) in L and l['s']=='o' for s in q for l in s['legs'])} of {sum(len(s['legs']) for s in q)}, 1 in {1/max(1e-9,sum(s['prob'] for s in q)/len(q)):.0f}, pays {sum(s.get('up',s['pay']) for s in q)/len(q):.1f}x" for z,q in sorted(C.items())))
  a,b=[{(s['size'],s.get('k'),s.get('ov')):[(l['p'],l['mk'],l['l'],l['s']) for l in s['legs']] for s in B[k][1] if s['sport']==sp} for k in('old','new')];print(f'TRIAL {sp} slips the same {sum(a.get(k)==v for k,v in b.items())} of {len(b)}, legs changed {sum(len(set(v)-set(a.get(k) or [])) for k,v in b.items())}, sizes missing {sorted(k for k in a if k not in b)[:9]}')
  for ov in(0,1,None):
    q=[k for k in b if k[2]==ov];print(f'TRIAL {sp} box {ov}: slips {len(q)}, same as before {sum(a.get(k)==b[k] for k in q)}, before {sum(k[2]==ov for k in a)}')

strip=lambda D:json.dumps({k:([{a:b for a,b in r.items() if a!='us'} for r in v] if k=='rows' else v) for k,v in D.items()},sort_keys=True)
o_,n_=[B[k][0]['sports']['nba'] for k in('old','new')];R=n_['rows'];print('CARD the rest of the board the same',strip(o_)==strip(n_),'lines',len(R),'with shots or threes',sum('us' in r for r in R),{k:sum(r.get('us',[0])[0]==k for r in R) for k in('sh','th')},'should have',sum(r['m'] in('Points','Threes made','Pts + reb + ast','Pts + reb','Pts + ast') and not r.get('pd') for r in R))
import re as re_;src=open(HERE+'/engine.py').read()
