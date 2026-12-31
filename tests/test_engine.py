"""Grading, Record money and Prop of the day, on small made-up data. No network, no saved data. python tests/test_engine.py [engine.py]"""
import sys,os,re,collections,statistics as st,unicodedata
import pandas as pd
SRC=open(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'engine.py')).read();bad=0;n=0
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else x)
def cut(a,b):i=SRC.index(a);return SRC[i:SRC.index(b,i)]
def world():
  W=dict(pd=pd,re=re,collections=collections,st=st,unicodedata=unicodedata,SD='',NF='',NBAY=2027,NFLY=2026,STAT=collections.defaultdict(dict),GS={},PER=set(),FULL={},PLAY=collections.defaultdict(dict),TEAM={'h2h','spreads','totals'},SEEN=set(),DONE=set())
  exec('import math',W);exec(cut('def key(x)','\nnm='),W);exec(re.search(r'^DEFM=.*$',SRC,re.M)[0],W);exec(cut('FINAL=set()','TRK={}'),W);exec(cut('NBAC=dict(','def load_nba():'),W);exec(cut('def tres(','def actual('),W);exec(cut('def actual(','# --- grade'),W);return W
D='2026-12-28'
def nba():
  R=[]
  def p(i,name,t,o,pts,reb,ast,mins=48,dnp=False,ts=None):R.append(dict(game_id=1,season_type=2,game_date=D,athlete_id=i,athlete_display_name=name,team_abbreviation=t,opponent_team_abbreviation=o,minutes=mins,did_not_play=dnp,team_winner=t=='AA',team_score=ts,points=pts,rebounds=reb,assists=ast,three_point_field_goals_made=0,steals=0,blocks=0,turnovers=0))
  for j,(t,o,s) in enumerate((('AA','BB',10),('BB','AA',5))):
    for q in range(5):p(10*j+q,f'{t} Man'+'abcde'[q],t,o,2 if j==0 else 1,1 if q==0 else 0,0,ts=s)
    p(10*j+9,f'{t} Bench',t,o,0,0,0,mins=None,dnp=True,ts=s)
  b=pd.DataFrame(R);P=[dict(game_id=1,type_text='Shot',scoring_play=True,score_value=2 if i<10 else 1,athlete_id_1=i,athlete_id_2=None) for i in (0,1,2,3,4,10,11,12,13,14)]+[dict(game_id=1,type_text='Defensive Rebound',scoring_play=False,score_value=0,athlete_id_1=i,athlete_id_2=None) for i in(0,10)]+[dict(game_id=1,type_text='End Game',scoring_play=False,score_value=0,athlete_id_1=None,athlete_id_2=None)]
  return b,pd.DataFrame(P)
A=lambda W,n_,m,t='AA':W['actual']('nba',W['key'](n_),m,t,D)
def run(W,b,p):
  try:W['final_nba'](b,p);return ''
  except Exception as e:return type(e).__name__
b,p=nba();W=world();run(W,b,p)
ck('NBA finished game: number, real zero, sat out',(A(W,'AA Mana','player_points'),A(W,'AA Manb','player_rebounds'),A(W,'AA Bench','player_points'))==('2.0','0.0','void'),(A(W,'AA Mana','player_points'),A(W,'AA Manb','player_rebounds'),A(W,'AA Bench','player_points')))
W=world();e=run(W,b.drop(columns=['assists']),p);ck('NBA assists column missing: nobody is void, all wait',{A(W,f'AA {q}','player_points') for q in('Mana','Manb','Bench')}=={''} and not W['FINAL'],(e,A(W,'AA Mana','player_points')))
for c in('athlete_id_1','score_value','athlete_id_2'):
  W=world();e=run(W,b,p.drop(columns=[c]));ck(f'NBA play by play loses {c}: a man who played is never void',A(W,'AA Mana','player_points')!='void',(e,A(W,'AA Mana','player_points')))
x=b.copy();x.loc[x.athlete_display_name=='AA Manb','rebounds']=float('nan');W=world();run(W,x,p);ck('NBA one blank stat waits, his other stats count',(A(W,'AA Manb','player_rebounds'),A(W,'AA Manb','player_points'))==('','2.0'))
W=world();run(W,b,p[p.type_text!='End Game']);ck('NBA no End Game: waits',A(W,'AA Mana','player_points')=='')
x=b.copy();x['team_score']=x.team_score+2;W=world();run(W,x,p);ck('NBA points do not add up: waits',A(W,'AA Mana','player_points')=='')
# --- the way back from Release 10: what it left open stays open, its marks stay, new grades say they are from the old source
import json,gzip,tempfile,os as os_
def way(file,date,mark=True,res='',legmark=True):
  w=tempfile.mkdtemp();os_.makedirs(w+'/log')
  if file=='ok':gzip.open(w+'/log/nbabox.json.gz','wt').write(json.dumps({'g':{'1':{'d':'2026-12-27'}}}))
  if file=='broken':open(w+'/log/nbabox.json.gz','w').write('x')
  R=[dict(sport='nba',date='2026-12-26',pid='a',market='m',team='AA',game='AA@BB',res='3.0',src='propline/1 abc' if mark else '',gv='2'),dict(sport='nba',date=date,pid='b',market='m',team='AA',game='AA@BB',res=res),dict(sport='nfl',date=date,pid='c',market='m',team='CC',game='CC@DD',res='')]
  S_=[dict(sport='nba',date=date,res='',legs=[dict(pid='b',mk='m',t='AA',l=1.5,s='o',x=1),dict(pid='a',mk='m',t='AA',l=1.5,s='o',x=1,r='won',**(dict(src='propline/1 abc') if legmark else {}))])]
  G=dict(W=w,os=os_,json=json,LOG=R,SL=S_,QL=[],TODAY='2026-12-29',pd=pd,BASE={2:3},actual=lambda *a_:'2.0',print=lambda *a_:None);exec(cut('def hold_():','FLEX={3:'),G);return R,S_[0]
r,z=way('ok','2026-12-27');ck('WAY BACK a bet left open is not settled, line or leg',r[1]['res']=='' and z['legs'][0]['r']=='' and z['res']=='',(r,z));ck('WAY BACK grades and marks from Release 10 stay',r[0]['res']=='3.0' and r[0]['src']=='propline/1 abc' and z['legs'][1]['src']=='propline/1 abc');ck('WAY BACK football is graded as always, without a mark',r[2]['res']=='2.0' and not r[2]['src'])
r,z=way('ok','2026-12-28');ck('WAY BACK a night Release 10 had started on is held too',r[1]['res']=='' and z['legs'][0]['r']=='' and z['res']=='')
r,z=way('ok','2026-12-28',legmark=False);ck('WAY BACK a later night is graded and says old source',r[1]['res']=='2.0' and r[1]['src'].startswith('old source') and z['legs'][0]['r']=='won' and z['legs'][0]['src'].startswith('old source') and z['res']=='won',(r,z))
for f_ in('lost','broken'):r,z=way(f_,'2026-12-28');ck('WAY BACK the season file is '+f_+': nothing NBA is settled',r[1]['res']=='' and z['legs'][0]['r']=='' and r[2]['res']=='2.0')
r,z=way('lost','2026-12-28',mark=False);z2=z;ck('WAY BACK the marks on slip legs alone are enough to hold',r[1]['res']=='')
# --- NFL
def nfl():
  P=[];base=dict(game_id='g',game_date=D,home_team='HH',away_team='VV',home_score=7,away_score=0,total_home_score=7,total_away_score=0,qtr=1,two_point_attempt=0,pass_attempt=0,rush_attempt=0,sack=0,complete_pass=0,pass_touchdown=0,interception=0,posteam='HH',defteam='VV',td_team=None,desc='')
  ids=('receiver_player_id','rusher_player_id','passer_player_id','td_player_id','sack_player_id','solo_tackle_1_player_id','assist_tackle_1_player_id','half_sack_1_player_id','tackle_with_assist_1_player_id')
  def pl(**k):P.append({**base,**{i:None for i in ids},'solo_tackle_1_team':None,'assist_tackle_1_team':None,'tackle_with_assist_1_team':None,**k})
  pl(pass_attempt=1,complete_pass=1,passer_player_id='QB',receiver_player_id='WR1',solo_tackle_1_player_id='LB',solo_tackle_1_team='VV');pl(pass_attempt=1,passer_player_id='QB',receiver_player_id='WR2');pl(rush_attempt=1,rusher_player_id='RB1',td_player_id='RB1',td_team='HH');pl(desc='END GAME')
  s=pd.DataFrame([dict(game_id='g',player=a,pfr_player_id=i,team=t,offense_snaps=o,defense_snaps=d,st_snaps=k) for a,i,t,o,d,k in(('Q Back','p0','HH',60,0,0),('Ken One','p1','HH',50,0,0),('Two Wide','p2','HH',40,0,0),('Run Back','p3','HH',30,0,0),('Sam Backer','p4','VV',0,60,0),('Kick Er','p5','HH',0,0,5),('Vis Itor','p7','VV',50,0,0))])
  ro=pd.DataFrame([dict(full_name=a,gsis_id=g,pfr_id=i) for a,g,i in(('Q Back','QB','p0'),('Kenneth One','WR1','p1'),('Two Wide','WR2','p2'),('Run Back','RB1','p3'),('Sam Backer','LB','p4'),('Kick Er','K','p5'),('Not Dressed','ND','p6'),('Vis Itor','VW','p7'))])
  z=dict(receptions=0,targets=0,carries=0,attempts=0,completions=0,passing_tds=0,passing_interceptions=0,rushing_tds=0,receiving_tds=0,special_teams_tds=0,def_tds=0,fumble_recovery_tds=0,def_tackles_solo=0,def_tackles_with_assist=0,def_tackle_assists=0,def_sacks=0)
  o=pd.DataFrame([dict(z,game_id='g',player_id=i,team=t,**k) if 0 else {**z,'game_id':'g','player_id':i,'team':t,**k} for i,t,k in(('QB','HH',dict(attempts=2,completions=1)),('WR1','HH',dict(receptions=1,targets=1)),('WR2','HH',dict(targets=1)),('RB1','HH',dict(carries=1,rushing_tds=1)),('LB','VV',dict(def_tackles_solo=1)),('VX','VV',{}))])
  return pd.DataFrame(P),s,ro,o
P,S,R,O=nfl()
def N(p=P,s=S,ro=R,o=O):
  W=world()
  for m,v in((('player_receptions','WR1'),1.0),(('player_rush_attempts','RB1'),1.0)):W['STAT'][('nfl',*m)][D]=v
  W['FULL'].update({('nfl',r.gsis_id):r.full_name for r in ro.itertuples()})
  try:W['final_nfl'](p,s,ro,o)
  except TypeError as e:
    try:W['final_nfl'](p,s,ro)
    except Exception as e:pass
  except Exception as e:pass
  return lambda i,m,t='HH':W['actual']('nfl',i,m,t,D)
a=N();ck('NFL finished game: number, zero both sources agree on, not dressed',(a('WR1','player_receptions'),a('WR2','player_receptions'),a('ND','player_receptions'))==('1.0','0.0','void'),(a('WR1','player_receptions'),a('WR2','player_receptions'),a('ND','player_receptions')))
ck('NFL nickname: matched by id, not called out',a('WR1','player_rush_attempts')=='0.0',a('WR1','player_rush_attempts'))
ck('NFL zero for a man with no official row, when his team adds up',N()('VW','player_receptions','VV')=='0.0')
ck('NFL no official file: a snap alone is not a zero',N(o=None)('WR2','player_receptions')=='',N(o=None)('WR2','player_receptions'))
W0=world();W0['STAT'][('nfl','player_receptions','WR1')][D]=1.0;W0['STAT'][('nfl','player_anytime_td','RB1')][D]=1.0;W0['PER'].add(('nfl','HH',D));W0['final_nfl'](P,S,R,O);v=lambda i,m:W0['actual']('nfl',i,m,'HH',D)
ck('NFL a catch later in the game: his 1st quarter is a real 0, and so is not scoring first',(v('WR1','player_receptions@q1'),v('RB1','player_1st_td'))==('0.0','0.0'),(v('WR1','player_receptions@q1'),v('RB1','player_1st_td')))
W0['STAT'][('nfl','player_receptions','WR1')].clear();ck('NFL the same when we do not hold his whole game: waits',v('WR1','player_receptions@q1')=='',v('WR1','player_receptions@q1'))
x=O.copy();x.loc[x.player_id=='WR2','receptions']=1;ck('NFL official file says he had one: waits',N(o=x)('WR2','player_receptions')=='',N(o=x)('WR2','player_receptions'))
x=P.copy();x.loc[x.receiver_player_id=='WR1','receiver_player_id']=None;ck('NFL a catch with no name on it: his team mate gets no zero',N(p=x)('WR2','player_receptions')=='',N(p=x)('WR2','player_receptions'))
x=O.copy();x['receptions']=x.receptions.astype(float);x.loc[x.player_id=='WR2','receptions']=float('nan');ck('NFL blank in the official file: waits',N(o=x)('WR2','player_receptions')=='')
ck('NFL official file loses a column: nothing is graded',N(o=O.drop(columns=['carries']))('WR2','player_receptions')=='' and N(o=O.drop(columns=['carries']))('ND','player_receptions')=='')
ck('NFL kicker on the field with no kick listed: waits, not void',a('K','player_kicking_points')=='',a('K','player_kicking_points'))
ck('NFL no END GAME: waits',N(p=P[P.desc!='END GAME'])('WR1','player_receptions')=='')
# --- Record money and expected wins
def money():
  W=dict(LOG=[],TEAM={'spreads'},collections=collections,BASE={2:3.5,3:6.5,4:12,5:20},pd=pd);exec(cut('FLEX={3:(3,1)','def flexes(').replace('if PP','if 0'),W);exec(cut('def flexes(','# --- injury bump'),W);return W
L=lambda *r:[dict(g=g,t=g[0],mk='player_points',r=q,x=1,f=.5) for g,q in r]
W=money();sl=lambda res,ret,legs,**k:dict(sport='nba',date=D,size=3,res=res,ret=ret,legs=legs,prob=.125,**k);row=lambda *q:W['srow'](list(q),3)
r=row(sl('refund',2,L(('A@B','won'),('A@B','void'),('C@D','void'))));ck('Refund on a slip that shares a game is $2 both ways',(r[5],r[7])==(2,2),r)
r=row(sl('won',13,L(('A@B','won'),('A@B','won'),('C@D','won'))));ck('A shared win is a range',r[5]==13 and r[7]<13)
r=row(sl('won',13,L(('A@B','won'),('E@F','won'),('C@D','won'))));ck('A win from three games is one number',(r[5],r[7])==(13,13))
r=row(sl('lost',0,L(('A@B','won'),('A@B','lost'),('C@D','won')),shown=0.0,how='linked'));ck('A saved chance of 0 counts as 0',r[3]==0,r)
f=W['flexes']([sl('refund',2,L(('A@B','won'),('A@B','void'),('C@D','void')))]);ck('Flex refund is not cut either',f[0][3]==f[0][5]==2 and f[0][4]==f[0][6],f)
# --- Prop of the day
def prop():
  W=dict(pd=pd,PP=0,st=st,BE=.5373,ET='America/New_York',TODAY=D,notes={},NUM={},STR=[],games=dict(nba=[dict(k='A@B',t='2026-12-29T01:00:00Z')]),rows={},leg=lambda e,s:'',actual=lambda *a:'',mu=lambda r,s:r['om'],f=lambda r,s:r['f'],key=lambda x:x);exec(cut('def starpick(','if not PP:'),W);return W
def rw(p,f):return dict(p=p,pid=p,g='A@B',t='A',o='B',hm=0,m='Points',mk='player_points',l=9.5,f=f,n=6,om=.88,um=1,lg=[],d=D)
for late in(0,1):
  W=prop();T=[]
  for h,a_,b_ in(('19:30',.70,.66),('20:20',.63,.72),('21:20',.63,.72)):W['NOW']=pd.Timestamp(f'2026-12-28T{h}:00Z');W['rows']['nba']=[rw('One',a_),rw('Two',b_)];W['stars']('nba');T.append(W['STR'][0]['p'])
  if late:W['notes']={'out':['One']};W['rows']['nba']=[rw('Two',.72)];W['NOW']=pd.Timestamp('2026-12-28T22:20:00Z');W['stars']('nba');ck('Prop of the day: ruled out after the cutoff swaps him',W['STR'][0]['p']=='Two')
  else:ck('Prop of the day: the first board after the cutoff keeps the pick',T==['One']*3,T)
print('ENGINE TESTS',n,'failed',bad);sys.exit(bool(bad))
