"""Old engine and new engine on the same boards, same clock. Compares every row, slip, chance and payout, then grades the next day."""
import os,sys,json,subprocess,shutil,glob,hashlib
O='/home/claude/fx/';NEW=open('/tmp/fixdir').read().strip()+'/engine.py';OLD='/home/claude/prop-board/engine.py'
def eng(src,tag):
  t=open(src).read();a="NOW=pd.Timestamp.now(tz='UTC')";assert t.count(a)==1;t=t.replace(a,"NOW=pd.Timestamp(os.environ['TNOW'])");d=O+'e_'+tag;os.makedirs(d,exist_ok=True);open(d+'/engine.py','w').write(t)
  if not os.path.exists(d+'/h2h.json.gz'):shutil.copy('/home/claude/prop-board/h2h.json.gz',d)
  return d+'/engine.py'
C=O+'cache';os.makedirs(C,exist_ok=True)
for a,b in(('player_box_2027','nba2027'),('play_by_play_2027','nbapbp2027'),('play_by_play_2026','pbp2026'),('snap_counts_2026','snap2026'),('roster_2026','ros2026'),('stats_player_week_2026','off2026')):
  shutil.copy(f'/tmp/bx/{a}.parquet',f'{C}/{b}.parquet')
def go(e,w,now,files,app=''):
  r=subprocess.run([sys.executable,e,w]+files,capture_output=True,text=True,env={**os.environ,'TNOW':now,'CACHE':C,'APP':app})
  if r.returncode:print(r.stderr[-1500:]);sys.exit(1)
  W=[l for l in r.stdout.split('\n') if 'WARN' in l];[print('   ',l[:200]) for l in W];return json.loads(open(w+'/data.js').read()[13:-1].replace('<\\/','</'))
NEWK={'wh'};SK={'shown','how','basis','at','ev','nv','gv'}
strip=lambda s:{k:([{a:b for a,b in l.items() if a!='g'} for l in v] if k=='legs' else v) for k,v in s.items() if k not in SK}
if __name__=='__main__':
  E={'old':eng(OLD,'old'),'new':eng(NEW,'new')};steps=[('2026-12-20T15:00:00Z','d20'),('2026-12-20T19:30:00Z','d20'),('2026-12-21T15:00:00Z',''),('2026-12-27T15:00:00Z','d27'),('2026-12-27T19:30:00Z','d27'),('2026-12-28T15:00:00Z','d28'),('2026-12-29T15:00:00Z','')];tot={'rows':0,'rowdiff':0,'slips':0,'slipdiff':0,'res':0,'resdiff':0}
  for app in('','pp'):
    W={k:f'{O}w_{k}{app}' for k in E}
    for w in W.values():shutil.rmtree(w,ignore_errors=True);os.makedirs(w+'/log')
    for now,d in steps:
      B={}
      for k in E:json.dump({'games':{}},open(W[k]+'/notes.json','w'));B[k]=go(E[k],W[k],now,sorted(glob.glob(O+d+'/odds-*.json')) if d else [],app)
      a,b=B['old'],B['new'];S={k:json.load(open(W[k]+'/log/slips.json')) for k in E}
      for sp in('nfl','nba'):
        x,y=a['sports'][sp],b['sports'][sp];rd=sum({k:v for k,v in q.items() if k not in NEWK}!=p for p,q in zip(x['rows'],y['rows']))+abs(len(x['rows'])-len(y['rows']));PA=lambda G:[{a:b for a,b in g.items() if a!='pa'} for g in G];od=[k for k in x if k not in('rows','rec') and (PA(x[k])!=PA(y[k]) if k=='games' else x[k]!=y[k])];s0,s1=[[strip(s) for s in S[k] if s['sport']==sp] for k in E];sd=sum(p!=q for p,q in zip(s0,s1))+abs(len(s0)-len(s1))
        g=[s for s in s1 if s['res']];tot['rows']+=len(x['rows']);tot['rowdiff']+=rd;tot['slips']+=len(s0);tot['slipdiff']+=sd
        print(app or 'ud',now[:16],sp,'rows',len(x['rows']),'different',rd,'| slips',len(s0),'different',sd,'| graded',len(g),'won',sum(s['res']=='won' for s in g),'| other parts different',od,'| whole-number rows',sum(bool(r.get('wh')) for r in y['rows']))
  print('TOTAL',tot)
