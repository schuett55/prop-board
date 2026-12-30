"""Missing or a real 0? Old engine (live, 93003bd) against the test copy. Real box scores, some cells blanked on purpose. python zerotest.py"""
import sys,io,os,contextlib,collections,shutil,time,random
import pandas as pd
def load(f,W,sp,edit=None):
  sys.argv=['engine.py',W];s=open(f).read();h=s.split('# --- what is needed')[0];g={'__name__':'x','__file__':os.path.abspath(f)}
  p=s[s.index("def gaps(sp,pid,tm,D,date):"):s.index("\n# --- grade")];o=io.StringIO()
  with contextlib.redirect_stdout(o):
    exec(compile(h+'\nSEEN=set()\n'+p,f,'exec'),g)
    if edit:real=g['get'];g['get']=lambda u,n,c=None:edit(n,real(u,n,c))
    g['load_'+sp]()
  g['SEEN'].update({(sp,v[3],d) for (x,_),P in g['PLAY'].items() for d,v in P.items() if v[3]});g['OUT']=o.getvalue();return g
def hist(g,sp,m,pid):  # what the last 10 chart and hit rate are built from
  P=g['played'](sp,pid,m);D=g['known'](sp,m,pid,P) if 'known' in g else sorted(P);S=g['STAT'].get((sp,m,pid),{});return [(d,S.get(d,0)) for d in D]
T=[];W='/tmp/zh/w'
def ok(n,x):T.append(bool(x));print('PASS' if x else 'FAIL',n)
A,B=load('engine.py',W,'nba'),load('engine_new.py',W,'nba')
# --- NBA, the real season
ps=[k for s,k in A['PLAY'] if s=='nba'];ms=sorted({m for s,m,k in A['STAT']});df=collections.Counter();l10=collections.Counter()
for m in ms:
  for k in ps:
    a,b=hist(A,'nba',m,k),hist(B,'nba',m,k);df['cells']+=len(a);df['left out']+=len(a)-len(b);l10['charts']+=len(a)>=6;l10['charts changed']+=len(a)>=6 and a[-10:]!=b[-10:]
print('NBA season as it is:',dict(df),dict(l10));gp_=[(k,A['gaps']('nba',k,t,D,'2026-12-31'),B['gaps']('nba',k,t,D,'2026-12-31')) for k in ps for D in [sorted(A['PLAY']['nba',k])] for t in [A['PLAY']['nba',k][D[-1]][3]]];print('   missed game counts that change:',sum(a!=b for _,a,b in gp_),'of',len(gp_),'players');ok('NBA ranks identical',A['RK']==B['RK'] and A['TRK']==B['TRK']);full=[m for m in ms if '@' not in m]
ok('NBA grading identical, every player, stat and game',all(A['actual']('nba',k,m,v[3],d)==B['actual']('nba',k,m,v[3],d) for m in ms for k in ps for d,v in A['PLAY']['nba',k].items()))
# --- a blank cell
b0=A['get'];r=random.Random(3);reg=[k for k in ps if len(A['PLAY']['nba',k])>=25];pick=r.sample(reg,40);hit={}
def blank(n,df):
  if not n.startswith('nba2'):return df
  df=df.copy();df['rebounds']=df.rebounds.astype(float);ks=df.athlete_display_name.map(A['key']);ds=df.game_date.astype(str).str[:10]
  for k in pick:
    d=sorted(A['PLAY']['nba',k])[-3];hit[k]=d;df.loc[(ks==k)&(ds==d),'rebounds']=float('nan')
  return df
A2,B2=load('engine.py',W,'nba',blank),load('engine_new.py',W,'nba',blank)
rb='player_rebounds';tm_={k:A['PLAY']['nba',k][hit[k]] for k in pick};bd={(tm_[k][0],hit[k]) for k in pick}
T0=collections.defaultdict(list)
bx=b0(f"{A['SD']}espn_nba_player_boxscores/player_box_{A['NBAY']}.parquet",f"nba{A['NBAY']}.parquet");bx=bx[bx.season_type.isin([2,3])&(pd.to_numeric(bx.minutes,errors='coerce')>0)];g_=bx.assign(d=bx.game_date.astype(str).str[:10]).groupby(['opponent_team_abbreviation','d']).rebounds.sum()
g_=g_[[z not in bd for z in g_.index]].groupby(level=0).mean().sort_values(ascending=False);want={t:i+1 for i,t in enumerate(g_.index)};got={t:v for (s_,m_,t),v in B2['TRK'].items() if m_=='reb'}
ok('rebounds allowed: the blank nights are left out, worked out apart',sum(want[t]!=got[t] for t in want)<=2 and len(got)==30);print('   teams whose rebounds allowed rank differs from the live engine with blanks:',sum(A2['TRK']['nba','reb',t]!=B2['TRK']['nba','reb',t] for t in got),'of 30')
ok('other stats ranks do not move',all(A2['RK'][q]==B2['RK'][q] for q in A2['RK'] if 'rebounds' not in q[1]))
ok('the problem is real: the live engine turns 40 of 40 blank rebounds into 0',all(dict(hist(A2,'nba',rb,k)).get(hit[k])==0 for k in pick))
ok('test copy leaves all 40 out',all(hit[k] not in dict(hist(B2,'nba',rb,k)) for k in pick))
ok('and the 40 combined lines with rebounds in them',all(hit[k] not in dict(hist(B2,'nba','player_points_rebounds_assists',k)) for k in pick))
ok('points that night are kept',all(dict(hist(B2,'nba','player_points',k)).get(hit[k])==dict(hist(A,'nba','player_points',k)).get(hit[k]) for k in pick))
ok('a blank does not change minutes, appearances or missed games',all(A['PLAY']['nba',k]==B2['PLAY']['nba',k] and B2['gaps']('nba',k,A['PLAY']['nba',k][hit[k]][3],sorted(B2['played']('nba',k,rb)),'2026-12-31')==B['gaps']('nba',k,A['PLAY']['nba',k][hit[k]][3],sorted(B['played']('nba',k,rb)),'2026-12-31') for k in pick))
z=[(k,m,d) for m in full for k in reg for d,v in hist(A,'nba',m,k) if v==0 and A['actual']('nba',k,m,A['PLAY']['nba',k][d][3],d)=='0.0'];ok(f'every real 0 is kept ({len(z)})',all((d,0) in hist(B,'nba',m,k) for k,m,d in z))
ok('a blank is never graded, in both',all(e['actual']('nba',k,rb,A['PLAY']['nba',k][hit[k]][3],hit[k])=='' for e in(A2,B2) for k in pick))
sw=sum(sum(v>4.5 for _,v in hist(A2,'nba',rb,k)[-10:])!=sum(v>4.5 for _,v in hist(B2,'nba',rb,k)[-10:]) for k in pick);print('   40 blanks: hits in the last 10 over 4.5 rebounds differ for',sw,'of 40')
# --- NBA results that can't be checked at all: nothing may be dropped
A3,B3=[load(f,W,'nba',lambda n,df:df[df.type_text!='End Game'] if 'pbp' in n and 'type_text' in df else df) for f in('engine.py','engine_new.py')]
ok('no checked results at all: history as before, not emptied',all(hist(A3,'nba',m,k)==hist(B3,'nba',m,k) for m in full for k in reg))
# --- football
A,B=load('engine.py',W,'nfl'),load('engine_new.py',W,'nfl');ms=sorted({m for s,m,k in A['STAT']});df=collections.Counter();l10=collections.Counter();why=collections.Counter()
for m in ms:
  for k in sorted({k for s,x,k in A['STAT'] if x==m}):
    a,b=hist(A,'nfl',m,k),hist(B,'nfl',m,k);df['cells']+=len(a);df['left out']+=len(a)-len(b);l10['charts']+=len(a)>=6;l10['charts changed']+=len(a)>=6 and a[-10:]!=b[-10:];why[m]+=len(a)-len(b)
print('NFL season as it is:',dict(df),dict(l10),{k:v for k,v in why.items() if v});ok('NFL ranks identical',A['RK']==B['RK'] and A['TRK']==B['TRK'])
ok('NFL grading identical, every player, stat and game',all(A['actual']('nfl',k,m,v[3],d)==B['actual']('nfl',k,m,v[3],d) for m in ms for k in {k for s,x,k in A['STAT'] if x==m} for d,v in A['PLAY']['nfl',k].items()));print('   kinds of 0 with nothing listed:',dict(collections.Counter(v for k,v in B['KN'].items())))
z=[(k,m,d) for s,m,k in A['STAT'] for d,v in hist(A,'nfl',m,k) if v==0 and m not in A['KICK'] and A['actual']('nfl',k,m,A['PLAY']['nfl',k][d][3],d)=='0.0'];Q={(m,k):dict(hist(B,'nfl',m,k)) for k,m,d in z};ok(f'every real 0 is kept ({len(z)})',all(Q[m,k].get(d)==0 for k,m,d in z))
# a catch missing from the plays while the official file has it
rc='player_receptions';C=[];
for (s,m,k),S in sorted(A['STAT'].items()):
  if m==rc and k in {x for _,x in A['PLAY']} and sum(v>0 for v in S.values())>=8:Q_=[d for d,v in sorted(S.items()) if v>0 and d in A['PLAY']['nfl',k]];C+=[(k,Q_[-2])] if len(Q_)>=8 else []  # a game he really caught one
C=r.sample(C,30);cs=dict(C)
def lost(n,df):
  if not n.startswith('pbp'):return df
  d=df.game_date.astype(str).str[:10];return df[~(df.receiver_player_id.map(cs)==d)]
A4,B4=load('engine.py',W,'nfl',lost),load('engine_new.py',W,'nfl',lost)
ok('live engine turns 30 lost catch games into 0',all(dict(hist(A4,'nfl',rc,k)).get(d)==0 for k,d in C));n=sum(d not in dict(hist(B4,'nfl',rc,k)) for k,d in C);ok(f'test copy leaves them out ({n} of 30)',n==30)
# official file missing
def nof(n,df):
  if n.startswith('off'):raise OSError('pretend')
  return df
B5=load('engine_new.py',W,'nfl',nof);ok('official football file missing: no real 0 is thrown away',all(hist(B5,'nfl',m,k)==hist(A,'nfl',m,k) for s,m,k in A['STAT'] if m in(rc,'player_reception_yds','player_rush_yds','player_rush_attempts')))
print('ALL',sum(T),'of',len(T),'passed');sys.exit(not all(T))
