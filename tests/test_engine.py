"""Grading, Record money and Prop of the day, on small made-up data. No network, no saved data. python tests/test_engine.py [engine.py]"""
import sys,os,re,collections,statistics as st,unicodedata
import pandas as pd
SRC=open(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'engine.py')).read();bad=0;n=0
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else x)
def cut(a,b):i=SRC.index(a);return SRC[i:SRC.index(b,i)]
def world():
  W=dict(pd=pd,re=re,collections=collections,st=st,unicodedata=unicodedata,SD='',NF='',NBAY=2027,NFLY=2026,STAT=collections.defaultdict(dict),GS={},PER=set(),FULL={},PLAY=collections.defaultdict(dict),TEAM={'h2h','spreads','totals'},SEEN=set(),DONE=set(),NSRC={})
  exec('import math',W);exec(cut('def key(x)','\nnm='),W);exec(re.search(r'^DEFM=.*$',SRC,re.M)[0],W);exec(cut('FINAL=set()','TRK={}'),W);exec(cut('NBAC=dict(','def load_nba():'),W);exec(cut('def tres(','def actual('),W);exec(cut('def actual(','# --- grade'),W);return W
D='2026-12-28'
def nba():  # what nbabox.frames() hands over: only men who played, only games that add up (tests/test_nbabox.py)
  R=[]
  for j,(t,o,s_) in enumerate((('AA','BB',10),('BB','AA',5))):
    for q in range(5):R.append(dict(game_id='1',season_type=2,game_date=D,athlete_id=f'nba:{10*j+q}',athlete_display_name=f'{t} Man'+'abcde'[q],team_abbreviation=t,opponent_team_abbreviation=o,minutes=48. if q else 0.,did_not_play=False,team_score=s_,points=2. if j==0 else 1.,rebounds=1. if q==0 else 0.,assists=0.,three_point_field_goals_made=0.,steals=0.,blocks=0.,turnovers=0.))
  return pd.DataFrame(R),[dict(game_id='1',d=D,h='AA',a='BB',s=[10,5],per=[[4,2],[6,3]],q={**{f'nba:{i}':[0]*6 for i in(1,2,3,4,10,11,12,13,14)},'nba:0':[2,1,0,2,1,0]},sat={'nba:50':['AA Bench','AA']})]
A=lambda W,n_,m,t='AA':W['actual']('nba',W['key'](n_),m,t,D)
def run(W,b,p):
  W['NBAB']=lambda:(b,p)
  try:W['final_nba']();return ''
  except Exception as e:return type(e).__name__
b,p=nba();W=world();run(W,b,p)
ck('NBA finished game: number, real zero, sat out',(A(W,'AA Mana','player_points'),A(W,'AA Manb','player_rebounds'),A(W,'AA Bench','player_points'))==('2.0','0.0','void'))
ck('NBA dressed, or on nobody\'s list, and not in the box score: waits, not void',A(W,'AA Nobody','player_points')=='')
ck('NBA a few seconds on the floor (0 minutes) is not void',A(W,'AA Mana','player_rebounds')=='1.0')
ck('NBA game that is not on file: waits',A(W,'CC Mana','player_points','CC')=='')
W=world();e=run(W,b.drop(columns=['assists']),p);ck('NBA assists column missing: nobody is void, all wait',{A(W,f'AA {q}','player_points') for q in('Mana','Manb','Bench')}=={''} and not W['FINAL'],e)
W=world();run(W,b,[dict(p[0],q=None)]);W['PER'].add(('nba','AA',D));ck('NBA quarters that did not add up: they wait, the whole game counts',(A(W,'AA Mana','player_points@q1'),A(W,'AA Mana','player_points'))==('','2.0'))
W=world();run(W,b,p);W['PER'].add(('nba','AA',D));W['STAT'][('nba','player_points@q1',W['key']('AA Mana'))][D]=2.;ck('NBA quarters on file: number, real zero, sat out',(A(W,'AA Mana','player_points@q1'),A(W,'AA Manb','player_points@q1'),A(W,'AA Bench','player_points@q1'))==('2.0','0.0','void'))
x=pd.concat([b,b.iloc[[0]].assign(athlete_id='nba:99')]);W=world();run(W,x,p);ck('NBA two men with one name: waits',A(W,'AA Mana','player_points')=='')
x=[dict(p[0],sat={'nba:50':['AA Mana','AA']})];W=world();run(W,b,x);ck('NBA an inactive man with the name of one who played: both wait',A(W,'AA Mana','player_points')=='')
W=world();run(W,b,p+[dict(p[0],game_id='2')]);ck('NBA a team twice on one day: waits',A(W,'AA Mana','player_points')=='')
# a man who played 15 seconds and scored: his quarter is his quarter, also when his minutes show as 0 (outside review, Dec 31, 2026)
W=world();exec(re.search(r"^PMK=.*$",SRC,re.M)[0],W) if re.search(r"^PMK=.*$",SRC,re.M) else None;W['OPP']={};exec(cut('def nba_periods(','def load_nfl('),W);run(W,b,p);W['nba_periods'](b[b.minutes>0].assign(k=lambda x:x.athlete_display_name.map(W['key'])))
ck('NBA 15 seconds and a basket: his 1st quarter is 2, never 0',(A(W,'AA Mana','player_points@q1'),A(W,'AA Mana','player_points_rebounds_assists@h1'),A(W,'AA Manb','player_points@q1'))==('2.0','3.0','0.0'),(A(W,'AA Mana','player_points@q1'),A(W,'AA Manb','player_points@q1')))
W=world();q_=dict(p[0]['q']);q_['nba:1']=[0,None,0,0,None,0];run(W,b,[dict(p[0],q=q_)]);W['PER'].add(('nba','AA',D));ck('NBA one stat without a usable quarter: it waits, and so does the sum. His points do not',(A(W,'AA Manb','player_rebounds@q1'),A(W,'AA Manb','player_points_rebounds_assists@h1'),A(W,'AA Manb','player_points@q1'))==('','','0.0'))
# third outside review, Dec 31, 2026
W=world();run(W,b,p);ck('NBA a bet on a man under the other team is never graded, also when that team played that day',(A(W,'AA Mana','player_points','BB'),A(W,'AA Bench','player_points','BB'),A(W,'BB Mana','player_points'),A(W,'BB Mana','player_points','BB'))==('','','','1.0'),(A(W,'AA Mana','player_points','BB'),A(W,'AA Bench','player_points','BB')))
W=world();run(W,b,[dict(p[0],q=None,per=None)]);ck('NBA inactive, and the quarters are not in: still a void at once, for the quarter and the game',(A(W,'AA Bench','player_points@q1'),A(W,'AA Bench','player_points'),A(W,'AA Mana','player_points@q1'),A(W,'AA Mana','player_points'))==('void','void','','2.0'))
exec(cut('def fits(','SRC='),W);W['OPP']={('nba','AA',D):('BB',1)};ck('NBA the bet\'s own game: another opponent does not fit',[W['fits']('nba',D,'AA',g) for g in('BB@AA','AA@BB','CC@AA',None,'')]==[True,True,False,False,False] and not W['fits']('nba',D,'CC','CC@AA') and W['fits']('nfl',D,'AA','X@Y') and W['fits']('nfl',D,'AA',None))
# where a new grade came from, and numbers nobody has settled (Dec 31, 2026)
def legs(W,L,g='BB@AA',res=''):
  W.update(LOG=[dict(sport='nba',date=D,game='BB@AA')],SL=[],QL=[],stale=lambda d:False,BASE={2:3,3:6},SRC=None);exec(cut('SRC=lambda','new=0;'),W);S_=dict(sport='nba',date=D,res=res,legs=[dict(pid=W['key'](n_),mk=m,t=t,l=l,s='o',x=1,**({'g':g} if g else {}),**k) for n_,m,t,l,k in L]);W['SL']=[S_];exec(cut('GKEY0=','FLEX={3:'),W);return S_
W=world();run(W,b,[dict(p[0],src='propline/1 abc')]);W['OPP']={('nba','AA',D):('BB',1),('nba','BB',D):('AA',0)};exec(cut('def fits(','SRC='),W)
z=legs(W,[('AA Mana','player_points','AA',1.5,{}),('AA Bench','player_points','AA',1.5,{}),('AA Nobody','player_points','AA',1.5,{}),('BB Mana','player_points','BB',1.5,{'r':'won'})]);L_=z['legs'];ck('NBA slip legs: won and void say which copy they came from, a waiting one and one graded before do not',[(l.get('r'),l.get('src')) for l in L_]==[('won','propline/1 abc'),('void','propline/1 abc'),('',None),('won',None)] and z['res']=='',L_)
z=legs(W,[('AA Mana','player_points','AA',1.5,{})],g='CC@AA')['legs'][0];ck('NBA a leg from another game than the one on file waits, without a source',z['r']=='' and 'src' not in z,z)
z=legs(W,[('AA Mana','player_points','AA',2.5,{}),('AA Manb','player_points','AA',1.5,{'r':'won'})],res='lost');ck('NBA a slip graded before keeps its result, a leg that finishes later has its source',z['res']=='lost' and z['legs'][0]['r']=='lost' and z['legs'][0]['src']=='propline/1 abc' and z['legs'][1]['r']=='won' and 'src' not in z['legs'][1],z)
W=world();run(W,b,[dict(p[0],dis=dict(full={'nba:0':['rebounds']},part={'nba:1':['rebounds']}))]);W['PER'].add(('nba','AA',D))
ck('NBA a number two sources disagree on is not used for a new grade, nor any sum with it in',[A(W,'AA Mana','player_'+m) for m in('rebounds','points_rebounds','points_rebounds_assists','rebounds_assists','points','assists','points_assists')]==['','','','','2.0','0.0','2.0'])
ck('NBA the same for a quarter number: only that one waits',[A(W,'AA Manb','player_'+m) for m in('rebounds@q1','points_rebounds_assists@h1','points@q1','rebounds')]==['','','0.0','0.0'],[A(W,'AA Manb','player_'+m) for m in('rebounds@q1','points_rebounds_assists@h1','points@q1','rebounds')])
W=world();run(W,b,[dict(p[0],dis=dict(full={'nba:0':['threes']}))]);ck('NBA threes and the like go by the same name on both sides',A(W,'AA Mana','player_threes')=='' and A(W,'AA Mana','player_points')=='2.0')
W=world();run(W,b,[dict(p[0],dis=dict(team=True))]);W['GS'].update({('nba','AA',D,''):(10,5),('nba','CC',D,''):(9,5)});W['FINAL'].add(('nba','CC',D));ck('NBA a team score two sources disagree on: team bets on it wait, others do not, players do not',W['actual']('nba','','totals','AA',D)=='' and W['actual']('nba','','totals','CC',D)!='' and A(W,'AA Mana','player_points')=='2.0')
G_=[f'2026-12-{i:02d}' for i in range(1,11)]
def at(states):  # P played, I inactive, U dressed or on no list, S seconds
  W=world();exec(cut('def satout(pid','\ndef played('),W);W['SEEN']={('nba','AA',d) for d in G_};P_=[]
  for d,x in zip(G_,states):
    if x=='P':W['PLAY']['nba','m'][d]=('BB',1,30,'AA');W['DID']['nba','m'].add(d);W['WHERE']['m',d]='AA';P_.append(d)
    if x=='I':W['SAT']['nba','m'].add(d);W['WHERE']['m',d]='AA'
    if x=='S':W['DID']['nba','m'].add(d);W['WHERE']['m',d]='AA'
  return W['gaps']('nba','m','AA',P_,'2026-12-11')
ck('NBA missed games: only the ones the lineup proves',(at('PPPPPPPIII')[:2],at('PPPPPPPUUU')[:2],at('PPPPPPPUIS')[:2],at('IIUUPPPPPP')[:2])==([3,3],[0,0],[1,1],[0,2]),(at('PPPPPPPIII'),at('PPPPPPPUUU'),at('PPPPPPPUIS'),at('IIUUPPPPPP')))
ck('NBA the count says out of how many: unknown games are in neither number',at('IIUUPPPPPP')[3]==8 and at('PPPPPPPUUU')[3]==7)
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
