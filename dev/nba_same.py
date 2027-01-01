"""The old NBA source against the new one, game by game and man by man, with the app's REAL grader on both sides. Local, private, no requests, and it never fetches the old files: it needs the copy that is already here.
python dev/nba_same.py ENGINE_OLD.py ENGINE_NEW.py OLDDIR STORE.json PLAN.json IDS.json OUT.json   (OLDDIR holds cache/nba2027.parquet and nbapbp2027.parquet. IDS: PropLine's player list with both numbers)
Fails when a grader can't be loaded, when a game on the approved list is neither compared nor held back with a reason, or when two numbers differ."""
import sys,json,gzip,collections,os,tempfile,time
import pandas as pd
o,n,od,store,plan,ids,out=sys.argv[1:8]
def load(e,d):
  src=open(e).read();sys.argv=['engine.py',d];g={'__name__':'x','__file__':os.path.abspath(e)};exec(compile(src.split('# --- what is needed')[0],e,'exec'),g);t=time.time;g['time'].time=lambda:0;g['load_nba']();g['time'].time=t
  i=src.index('def tres(');exec(compile(src[i:src.index('# --- grade',i)],e,'exec'),g)
  if not callable(g.get('actual')) or 'def actual(' in src.split('# --- what is needed')[0]:sys.exit('NO REAL GRADER in '+e)
  return g
nd=tempfile.mkdtemp();os.makedirs(nd+'/cache');S=json.load(open(store));W=json.load(open(plan));gzip.open(nd+'/cache/nbabox.json.gz','wt').write(json.dumps(S));A,B=load(o,od),load(n,nd)
key=A['key'];F_=B['NBAB']();NM=dict(zip(F_[0].athlete_id,F_[0].athlete_display_name));[NM.setdefault(p,v[0]) for g_ in F_[1] for p,v in g_['sat'].items()]  # the one name the app itself uses for each man
E2N={int(p['espn_athlete_id']):p['player_id'] for p in json.load(open(ids))['players'] if p.get('espn_athlete_id')}
b=pd.read_parquet(od+'/cache/nba2027.parquet');b=b[b.season_type.isin([2,3])];b['d']=b.game_date.astype(str).str[:10];OLD=collections.defaultdict(dict)
for r in b.itertuples():
  if r.athlete_id==r.athlete_id:OLD[r.d,r.team_abbreviation][int(r.athlete_id)]=(r.athlete_display_name,bool(r.did_not_play),None if r.minutes!=r.minutes else r.minutes)
C=collections.Counter();X=collections.defaultdict(list);G=collections.Counter()
def note(k,*w):C[k]+=1;X[k].append(w)
M=['player_'+m for m in A['NBAC']];Q=[f'player_{m}@{q}' for m in('points','rebounds','assists','points_rebounds_assists') for q in('q1','h1')]
def out_(x):return 'number' if x not in('','void') else x or 'unknown'
for w in W:
  i=w['id'];r=S['g'].get(i);d=(r or {}).get('d') or str(pd.Timestamp(w['tip']).tz_convert('America/New_York').date());old=(d,w['h']) in OLD and (d,w['a']) in OLD
  if not r:G['held back: '+S['held'].get(i,{}).get('why','NO REASON')]+=1;continue
  if not old:G['only in the new source']+=1;continue
  G['compared']+=1
  for t in(w['h'],w['a']):
    for q in('','q1','h1'):
      x,y=A['GS'].get(('nba',t,d,q)),B['GS'].get(('nba',t,d,q))
      if y is None and q:C['team quarter score not known in the new']+=1
      elif x!=y:note('TEAM SCORE DIFFERS',t,d,q,x,y)
      else:C['team score same']+=1
    fx,fy=('nba',t,d) in A['FINAL'],('nba',t,d) in B['FINAL'];C[f'game may be graded: old {fx}, new {fy}']+=1
    if fx!=fy:X['final'].append((t,d,fx,fy))
    new={**{p:(NM[p],'played') for p,v in r['p'].items() if v[1]==t},**{p:(NM[p],'inactive') for p,v in r['sat'].items() if v[1]==t},**{p:(NM.get(p,v[0]),'dressed, not in the box') for p,v in r.get('dressed',{}).items() if v[1]==t}};men={}
    byk=collections.defaultdict(list)
    for p,v in new.items():byk[key(v[0])].append(p)
    for a,(nm,dnp,mi) in OLD[d,t].items():
      p=E2N.get(a)
      if p not in new:p=byk[key(nm)][0] if len(byk[key(nm)])==1 else p
      men[p or f'old:{a}']=(nm,'did not play' if dnp else 'played' if mi else 'no minutes, no mark')
    for p in set(men)|set(new):
      so,sn=men.get(p,('','not listed'))[1],new.get(p,('','not listed'))[1];C[f'man: old {so} | new {sn}']+=1;no_,nn=men.get(p,('',))[0],new.get(p,('',))[0]
      if no_ and nn and key(no_)!=key(nn):note('ONE MAN, TWO NAME KEYS',p,no_,nn)
      k1,k2=key(no_ or nn),key(nn or no_)
      for m in M+Q:
        x,y=A['actual']('nba',k1,m,t,d),B['actual']('nba',k2,m,t,d);g='quarter' if '@' in m else 'full game';a_,b_=out_(x),out_(y)
        if a_==b_=='number' and float(x)!=float(y):note(f'{g}: NUMBERS DIFFER',p,nn,t,d,m,x,y)
        else:C[f'{g}: old {a_}, new {b_}'+(' (same)' if a_==b_=='number' else '')]+=1
        if a_!=b_ and 'number' in(a_,b_) and 'void' in(a_,b_):X[f'{g}: old {a_}, new {b_}'].append((p,nn or no_,t,d,m,x,y,so,sn))
      if so==sn=='played':
        x,y=A['PLAY'][('nba',k1)].get(d),B['PLAY'][('nba',k2)].get(d)
        if x and y:
          if (x[0],x[1],x[3])!=(y[0],y[1],y[3]):note('OPPONENT, HOME OR TEAM DIFFERS',p,d,x,y)
          C['minutes same' if x[2]==y[2] else 'minutes differ by %d'%abs(x[2]-y[2])]+=1
          if x[2]!=y[2]:X['minutes'].append((nn,d,x[2],y[2],r['p'][p][2],men[p][1]))
        else:C[f'played, shown in the charts: old {bool(x)}, new {bool(y)}']+=1;X['charts'].append((nn,d,x,y,r['p'][p][2]))
plan_={(str(pd.Timestamp(w['tip']).tz_convert('America/New_York').date()),t) for w in W for t in(w['h'],w['a'])};extra=[k for k in OLD if k not in plan_];G['in the old source, not on the list']=len(extra)
bad=[k for k in C if k.isupper() or 'DIFFER' in k or 'TWO NAME' in k]+[k for k in G if 'NO REASON' in k]+(['OLD GAMES NOT ON THE LIST'] if extra else [])
print('GAMES',len(W),dict(G));[print(' ',k,v) for k,v in sorted(C.items())];print('RESULT','FAIL '+str(bad) if bad else 'PASS');json.dump(dict(games=G,counts=C,cases={k:v[:3000] for k,v in X.items()}),open(out,'w'),default=str);sys.exit(bool(bad))
