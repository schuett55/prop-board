"""Missing is not zero (Dec 30, 2026). Small made-up seasons, no network, no saved data. python tests/test_zeros.py [engine.py]   OLD=1 shows what an older engine does instead of failing"""
import sys,os,collections,tempfile,io,contextlib
F=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'engine.py');SRC=open(F).read();OLD=os.environ.get('OLD');bad=n=0
def ck(name,f):
  global bad,n
  try:ok=bool(f())
  except Exception as e:ok=False;name+=' ('+type(e).__name__+')'
  n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name)
def cut(a,b):i=SRC.index(a);return SRC[i:SRC.index(b,i)]
nan=float('nan')
def world():
  sys.argv=['engine.py',tempfile.mkdtemp()];W={'__name__':'x','__file__':F}
  with contextlib.redirect_stdout(io.StringIO()):exec(SRC.split('# --- what is needed')[0]+'\nSEEN=set()\n'+'H2={}\n'+cut('def h2h(','def glist(')+(cut('def satout(pid','\n# --- grade') if 'def satout(pid' in SRC else cut('def gaps(','\n# --- grade'))+'\n'+cut('BW={','# --- weather.'),W)
  W.setdefault('known',lambda sp,m,pid,D:sorted(D))  # an older engine uses every game
  return W
T_=[f'2026-11-{i:02d}' for i in range(1,21)]
def put(W,sp,pid,tm,days,mins=30,pos='G',**st):
  W['WHO'][(sp,pid) if sp=='nba' else (sp,pid,tm)]=(pid,pos,tm)
  for d in days:W['PLAY'][sp,pid][d]=('OP',True,mins if sp=='nba' else (mins,0),tm);W['DONE'].add((sp,tm,d));W['SEEN'].add((sp,tm,d));W['FINAL'].add((sp,tm,d));W['DID'][(sp,pid) if sp=='nba' else (sp,pid,0)].add(d);sp=='nba' and W.setdefault('WHERE',{}).update({(pid,d):tm})
  for m,v in st.items():
    for d,x in zip(days,v if isinstance(v,list) else [v]*len(days)):
      if x is not None:
        W['STAT'][sp,'player_'+m,pid][d]=x
        if sp=='nba' and x==x:W['GSTAT'][sp,'player_'+m,pid,d]=x
def blank(W,m,pid,days):
  for d in days:
    W['STAT']['nba','player_'+m,pid].pop(d,None);W['GSTAT'].pop(('nba','player_'+m,pid,d),None)
    if 'BLANK' in W:W['BLANK'].add(('nba','player_'+m,pid,d))
A4=dict(points=20,rebounds=6,assists=4,threes=2)
def club(sick=(),sure=True):  # star misses the last 6. mate plays all 20. sick: mate's points are blank on these days
  W=world();put(W,'nba','star','AA',T_[:14],34,**dict(A4,points=25));put(W,'nba','mate','AA',T_,30,**dict(A4,points=[16]*14+[22]*6))
  for i in range(4):put(W,'nba',f'm{i}','AA',T_,25,**dict(A4,points=10))
  if sure:W['SAT']['nba','star']|=set(T_[14:]);W['WHERE'].update({('star',d):'AA' for d in T_[14:]})
  blank(W,'points','mate',sick);return W
b=lambda W,m='player_points',p='mate':W['bumps']('nba','AA','2026-12-01',['star'])[0].get((p,m))
full=b(club())
inf_=lambda W:[x for x in W['bumps']('nba','AA','2026-12-01',['star'])[1]][0][1:3]
ck('the star proved out for 6: 6 missed of 15. Nobody can say: 0 missed of 9',lambda:inf_(club())==(6,15) and inf_(club(sure=False))==(0,9))
ck('bump, nothing missing: his average of 15 games and a gain',lambda:abs(full[0]-(16*9+22*6)/15)<1e-9 and full[1]>0)
gone=club(T_[14:]);w=b(gone);base=b(club(),'player_rebounds')
ck('bump, all 6 comparison games blank: no comparison part, never below his normal (was -2.86 in ChatGPT\'s test)',lambda:w is not None and abs(w[0]-16)<1e-9 and w[1]>=0)
print('     bump with no valid comparison game:',None if w is None else round(w[1],2),'on an average of',None if w is None else round(w[0],2))
ck('bump, 3 of 6 comparison games blank: only the 3 real ones count',lambda:(lambda z:z[1]>b(gone)[1] and abs(z[0]-(16*9+22*3)/12)<1e-9)(b(club(T_[14:17]))))
ck('bump, his points blank in all but 3 games: no points bump for the team, rebounds still there',lambda:(lambda W:b(W) is None and b(W,p='m0') is None and b(W,'player_rebounds') is not None)(club(T_[:17])))
def starblank():W=club();blank(W,'points','star',T_[:14]);return W
ck("bump, the missing star's own points are blank: no points bump, and his average is not shown as 0",lambda:(lambda W:b(W) is None and W['bumps']('nba','AA','2026-12-01',['star'])[1][0][3] is None)(starblank()))
z=club();[z['STAT']['nba','player_points','mate'].__setitem__(d,0) or z['GSTAT'].__setitem__(('nba','player_points','mate',d),0.) for d in T_[14:]]
ck('bump, 6 REAL zeros without the star still pull it down',lambda:b(z)[1]<b(gone)[1])
# history
def one(**k):W=world();put(W,'nba','p','AA',T_,31,points=20,rebounds=5,assists=0,**k);return W
W=one();blank(W,'rebounds','p',[T_[17]]);P=lambda W,m:W['played']('nba','p','player_'+m);kn=lambda W,m:W['known']('nba','player_'+m,'p',P(W,m))
ck('a blank rebound leaves the rebound history only',lambda:T_[17] not in kn(W,'rebounds') and len(kn(W,'rebounds'))==19 and len(kn(W,'points'))==20)
ck('he still appeared that night: minutes and missed games do not change',lambda:len(P(W,'rebounds'))==20 and W['gaps']('nba','p','AA',sorted(P(W,'rebounds')),'2026-12-01')==one()['gaps']('nba','p','AA',T_,'2026-12-01'))
for d in T_:W['USE']['nba','sh','p'][d]=15.
ck('shots that night still count',lambda:W['usage']('nba','player_points','p',T_)==['sh',15.0,15.0]);del W['USE']['nba','sh','p'][T_[19]]
ck('a blank shot count is left out of the shot average',lambda:W['usage']('nba','player_points','p',T_)==['sh',15.0,15.0])
ck('20 real zeros in assists all stay',lambda:kn(W,'assists')==T_)
W=one();W['STAT']['nba','player_points','p'][T_[3]]=nan;ck('a number that is NaN is left out',lambda:T_[3] not in kn(W,'points') and len(kn(W,'points'))==19)
W=one();W['DID']['nba','p'].discard(T_[5]);W['STAT']['nba','player_threes','p']={d:1 for d in T_ if d!=T_[5]}
ck('not in the box score: waits, and a void only when the lineup has him inactive. Never a 0',lambda:W['actual']('nba','p','player_threes','AA',T_[5])=='' and (W['SAT']['nba','p'].add(T_[5]) or W['WHERE'].update({('p',T_[5]):'AA'}) or W['actual']('nba','p','player_threes','AA',T_[5])=='void') and T_[5] not in kn(W,'threes'))
W=one();W['SEEN'].update({('nba','AA','2026-11-25'),('nba','AA','2026-11-27')});W['MAYBE']['nba','p'].add('2026-11-25');W['SAT']['nba','p'].add('2026-11-27');W['WHERE'][('p','2026-11-27')]='AA'
ck('a night nobody can say if he played is not a missed game, a night he sat is',lambda:W['gaps']('nba','p','AA',T_,'2026-12-01')[0]==1)
W=one();W['PER'].update({('nba','AA',d) for d in T_});W['STAT']['nba','player_points@q1','p']={d:6 for d in T_ if d!=T_[8]};W['NOSTAT'].add(('nba','player_points@','p',T_[2]))
ck('quarter: a real 0 stays, a night whose plays do not add up is left out',lambda:T_[8] in kn(W,'points@q1') and T_[2] not in kn(W,'points@q1') and T_[2] in kn(W,'points'))
W=one();W['FINAL'].clear();W['STAT']['nba','player_steals','p']={T_[0]:1};ck('nothing could be checked this run: history is not emptied',lambda:len(kn(W,'steals'))==20)
# infinity and explicit empty entries (ChatGPT's second review, Dec 30, 2026)
inf=float('inf')
def full_row(W,m='points'):  # the same steps a line on the board goes through
  D=kn(W,m);S=W['STAT']['nba','player_'+m,'p'];return [W['num'](S.get(z,0)) for z in D]
for nm,x in(('infinity',inf),('minus infinity',-inf),('NaN',nan),('an explicit empty entry',None),('text','x')):
  for chk in(True,False):
    def go(x=x,chk=chk):
      W=one();W['STAT']['nba','player_points','p'][T_[3]]=x;W['STAT']['nba','player_points','p'][T_[4]]=0
      if not chk:W['FINAL'].clear()
      V=full_row(W);return V==[20,20,20,0]+[20]*15 and T_[3] not in kn(W,'points') and len(kn(W,'rebounds'))==20
    ck(f"{nm}, {'results checked' if chk else 'nothing could be checked'}: left out, the real 0 next to it stays, the chart is built",go)
def infuse(x):W=one();W['USE']['nba','sh','p'].update({d:15. for d in T_});W['USE']['nba','sh','p'][T_[6]]=x;return W['usage']('nba','player_points','p',T_)
ck('infinite or empty shot count: left out of the shot average',lambda:infuse(inf)==infuse(None)==['sh',15.0,15.0])
def bz(x):W=club();[W['STAT']['nba','player_points','mate'].__setitem__(d,x) for d in T_[14:]];W['FINAL'].clear();return b(W)
ck('bump with infinite or empty comparison games: the same as blank ones',lambda:abs(bz(inf)[0]-16)<1e-9 and abs(bz(None)[0]-16)<1e-9 and bz(inf)==bz(None) and bz(inf)[1]>=0)
def gr(x,sp='nba',k='player_points'):
  W=world();put(W,sp,'p','AA',T_[:3],30,'RB');W['STAT'][sp,k,'p'][T_[0]]=x
  if sp=='nba':W['GSTAT'][sp,k,'p',T_[0]]=x
  return W['actual'](sp,'p',k,'AA',T_[0])
ck('grading: infinite, NaN or empty is never a result, a real 0 is',lambda:all(gr(x)=='' and gr(x,'nfl','player_rush_yds')=='' for x in(inf,nan,None)) and gr(0.)=='0.0' and gr(0.,'nfl','player_rush_yds')=='0.0')
def hh(x):W=world();W['H2']={'nba':{'m':['player_points'],'p':{'p':{'OP':[['2025-01-02','AA',30,30,[[0,x]]],['2025-01-03','AA',30,30,[[0,0]]]]}}}};return W['h2h']('nba','p','player_points','OP','AA',[],[])
ck('head to head: infinite or empty is left out, a real 0 stays',lambda:'def h2h' in SRC and all([z[3] for z in hh(x)]==[0] for x in(inf,None)))
# the loader itself, on a made up box score file
def load(cell,col='points'):
  import pandas as pd
  W=world();R=[]
  for d in T_:
    for t,o,h in(('AA','BB','home'),('BB','AA','away')):
      for i in range(5):R.append(dict(game_id=int(d[-2:]),season_type=2,did_not_play=False,minutes=48.,game_date=d,athlete_display_name=f'Player {t}{"vwxyz"[i]}',athlete_id=i+10*(t=='BB'),athlete_position_abbreviation='PG',team_abbreviation=t,opponent_team_abbreviation=o,home_away=h,team_score=50 if t=='AA' else 45,opponent_team_score=45 if t=='AA' else 50,team_winner=t=='AA',team_display_name=t,points=10. if t=='AA' else 9.,rebounds=0.,assists=2.,three_point_field_goals_made=1.,steals=0.,blocks=0.,turnovers=1.,field_goals_attempted=8.,three_point_field_goals_attempted=3.,free_throws_attempted=2.,offensive_rebounds=1.))
  x=pd.DataFrame(R);x.loc[0,col]=cell
  pb=pd.DataFrame([dict(game_id=int(d[-2:]),type_text='End Game',scoring_play=False,score_value=0,athlete_id_1=None,athlete_id_2=None,period_number=4) for d in T_])
  W['NBAB']=lambda:(x.copy(),[dict(game_id=int(d[-2:]),d=d,h='AA',a='BB',s=[50,45],per=None,q=None,sat={}) for d in T_])
  with contextlib.redirect_stdout(io.StringIO()):W['load_nba']()
  return W
def lt(cell):
  W=load(cell);k=W['key']('Player AAv');D=W['known']('nba','player_points',k,W['PLAY']['nba',k]);S=W['STAT']['nba','player_points',k]
  return T_[0] not in D and len(D)==19 and all(math.isfinite(v) for v in S.values()) and len(W['known']('nba','player_rebounds',k,W['PLAY']['nba',k]))==20 and W['RK']==load(None)['RK'] and W['TRK']==load(None)['TRK']
import math
for nm,x in(('infinity',inf),('minus infinity',-inf),('empty',None)):ck(f'the loader, {nm} in a points cell: that game leaves points only, zeros in rebounds stay, ranks as if blank',lambda x=x:lt(x))
ck('the loader, infinite minutes: no crash',lambda:load(inf,'minutes') is not None)
# football
W=world();put(W,'nfl','r','AA',T_[:10],70,'WR',receptions=[4]*8);k=lambda:W['known']('nfl','player_receptions','r',W['PLAY']['nfl','r'])
W['ZERO'].add(('AA',T_[8],'rec'));W['MORE'].add(('r',T_[9],'rec'))
ck('football: a checked 0 catch game stays, a catch only the official file has is not a 0',lambda:k()==T_[:9])
W=world();put(W,'nfl','r','AA',T_[:10],70,'WR',receptions=[4]*8);ck('football: a 0 nobody checked stays, dropping it would hide bad games',lambda:k()==T_[:10])
W=world();put(W,'nfl','q','AA',T_[:6],99,'QB',rush_attempts=[5,5,5,5,1,1]);ck('hardly runs it: 4 real games',lambda:W['fewrun']('player_rush_yds','q')==0)
W['MORE'].add(('q',T_[5],'car'));del W['STAT']['nfl','player_rush_attempts','q'][T_[5]];ck('hardly runs it: a game with lost carries is not 0 carries',lambda:W['fewrun']('player_rush_yds','q')==0 and sum([5,5,5,1])>=12)
# Live now
def live(full,half,yds=False):
  m='player_rush_yds' if yds else 'player_points';sp='nfl' if yds else 'nba';W=world();put(W,sp,'p','AA',T_[:6],30,'RB');W['PER'].update({(sp,'AA',d) for d in T_})
  W['STAT'][sp,m,'p']={d:v for d,v in zip(T_,full) if v is not None};W['STAT'][sp,m+'@h1','p']={d:v for d,v in zip(T_,half) if v is not None}
  for d,v in zip(T_,full):
    if v is not None and not yds:W['GSTAT'][sp,m,'p',d]=v
    elif 'BLANK' in W:W['BLANK'].add((sp,m,'p',d))
  W.update(TODAY='2026-12-30',LOG=[dict(sport=sp,market=m,date='2026-12-30',team='AA',game='BB@AA',pid='p',opp='BB',player='P Man',rank='',pos='G',line='20.5',cu='')],LVG={'nfl':{},'nba':{}},LIVE={'nfl':{},'nba':{}},RUNS=())
  with contextlib.redirect_stdout(io.StringIO()):exec(cut("LVM={'nfl'","LIVE={'nfl'")+cut('for r in LOG:\n  sp,m=r','DATA=dict('),W)
  return W['LIVE'][sp].popitem()[1]
ck('Live now: after halftime is whole game less first half',lambda:live([20,22,18,25,30,21],[10,12,8,15,20,11])['v']==[10]*6)
ck('Live now: a blank whole game is left out, not minus 12',lambda:(lambda x:x['v']==[10]*5 and x['g']==[20,18,25,30,21])(live([20,None,18,25,30,21],[10,12,8,15,20,11])))
ck('Live now: a first half above the whole game is left out',lambda:live([20,22,18,25,30,21],[10,30,8,15,20,11])['v']==[10]*5)
ck('Live now: yards lost after halftime stay',lambda:live([20,22,18,25,30,21],[10,25,8,15,20,11],True)['v']==[10,-3,10,10,10,10])
print(f'ZEROS {n-bad} of {n} passed');sys.exit(0 if OLD else bad>0)
