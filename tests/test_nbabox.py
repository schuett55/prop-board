"""NBA box scores from PropLine: what gets in, what stays out, and when it is asked for. Made-up games, nothing asked for or sent. python tests/test_nbabox.py"""
import os,sys,copy,json,random,time,collections
sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__)))];import nbabox as N
bad=n=0
def ck(name,ok,x=''):
  global bad,n;n+=1;bad+=not ok;print('ok  ' if ok else 'FAIL',name,'' if ok else str(x)[:400])
rnd=random.Random(3);NOW=1798700000.0;iso=lambda t:time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(t))
def game(ot=0,quarters=True,i=1,ago=5*3600,league=None):  # a truth, then the answers PropLine would give
  nq=4+ot;A=[];P=[];pid=0;T={'home':[],'away':[]};who={'home':('Los Angeles Lakers','LAL'),'away':('New York Knicks','NYK')};C=collections.Counter()
  for s in T:T[s]=[f"nba:{(100 if s=='home' else 200)+j}" for j in range(9)]
  sc={s:[0]*(nq+1) for s in T};run={'home':0,'away':0}
  for q in range(1,nq+1):
    for _ in range(70 if q<5 else 14):
      s=rnd.choice(('home','away'));p,o=rnd.sample(T[s],2);k=rnd.random();pid+=1;x=dict(id=pid,period=q,type='turnover',player_id=p)
      if k<.4:
        v=rnd.choice((1,2,2,3));x.update(type={1:'freethrow',2:'2pt',3:'3pt'}[v],shot_result='made',points=v);C[p,'points',q]+=v;C[p,'threes',0]+=v==3;sc[s][q]+=v;run[s]+=v
        if v>1 and rnd.random()<.6:x['assist_player_id']=o;C[o,'assists',q]+=1
      elif k<.6:x.update(type='2pt',shot_result='missed',points=0)
      elif k<.9:
        x['type']='rebound'
        if rnd.random()<.9:C[p,'rebounds',q]+=1
        else:x['player_id']=None
      P.append(dict(x,score_home=run['home'],score_away=run['away']))
  if run['home']==run['away']:return game(ot,quarters,i,ago,league)
  for s in T:
    m=[(240+25*ot)/9]*9;m[0]+=3.01;m[1]-=3.01
    for j,p in enumerate(T[s]):
      nm=f'{s.title()} Man{"abcdefghi"[j]}';tot=lambda st,Q=range(1,nq+1):sum(C[p,st,q] for q in Q);b={st:tot(st) for st in('points','rebounds','assists')};b.update(threes=C[p,'threes',0],steals=rnd.randint(0,3),blocks=rnd.randint(0,2),turnovers=1,field_goals_attempted=40,threes_attempted=30,free_throws_attempted=2,offensive_rebounds=0,minutes=round(m[j],2))
      for k,c in N.SUMS.items():b[k]=sum(b[z] for z in c)
      if quarters:
        for st in('points','rebounds','assists'):
          for q in range(1,nq+1):b[f'period_q{q}:{st}' if q<5 else f'period_ot{q-4}:{st}']=C[p,st,q]
          b['period_h1:'+st]=C[p,st,1]+C[p,st,2]
      A+=[dict(player_name=nm,player_id=p,team_abbr=who[s][1],stat_type=k,stat_value=v) for k,v in b.items()]
  g=dict(nba_game_id=league or 22600000+i,overtime_periods=ot)
  for s in T:
    for q in range(1,5):g[f'period_q{q}_{s}']=sc[s][q]
    g[f'period_h1_{s}']=sc[s][1]+sc[s][2]
  A+=[dict(player_name='',player_id=None,team_abbr='',stat_type=k,stat_value=v) for k,v in g.items()]+[dict(player_name='',player_id=None,team_abbr='LAL',stat_type='race_to_20',stat_value=1)]
  return dict(id=str(i),status='final',home_team=who['home'][0],away_team=who['away'][0],home_score=run['home'],away_score=run['away'],commence_time=iso(NOW-ago),stats=A),dict(final=True,nba_game_id=f"00{g['nba_game_id']}",plays=P),C
def no(f,*a):
  try:f(*a);return ''
  except N.No as e:return str(e)
right=0;made=0;WT=dict(tip=iso(NOW-5*3600),h='LAL',a='NY')
for z in range(300):
  ot=rnd.choice((0,0,1,2));d,p,C=game(ot);r=N.box(d,1);r2=r;made+=1
  T={q:[C[q,st,1] if h==0 else C[q,st,1]+C[q,st,2] for h in(0,1) for st in('points','rebounds','assists')] for q in r['p']};right+=r['q']==T==r2['q'] and all(v[3]==sum(C[q,'points',k] for k in range(1,5+ot)) for q,v in r['p'].items())
ck('300 games, half with overtime: every total, quarter and half right',right==made,(right,made))
d,p,C=game();stat=lambda d,k,who=None:next(x for x in d['stats'] if x['stat_type']==k and (who is None or x['player_id']==who))
def tw(f,d0=None):x=copy.deepcopy(d0 or d);f(x);return no(N.box,x,1)
def rm(x,who):x['stats']=[s for s in x['stats'] if s['player_id']!=who]
ck('not over yet',tw(lambda x:x.update(status='live'))=='not final');ck('another game than asked',tw(lambda x:x.update(id='2'))=='another game')
ck('a man missing is seen, also one without points',tw(lambda x:rm(x,'nba:103'))!='' and tw(lambda x:(x.update(home_score=x['home_score']-stat(x,'points','nba:103')['stat_value']),rm(x,'nba:103')))=='minutes do not make five men')
ck('points that do not make the score',tw(lambda x:x.update(home_score=x['home_score']+1))=='points do not make the score')
for v in(None,float('nan'),float('inf'),-1,2.5,'7',True):ck('a blank or strange number is never a 0: '+repr(v),tw(lambda x:stat(x,'steals','nba:101').update(stat_value=v))=='a blank number')
ck('a stat missing for one man',tw(lambda x:x['stats'].remove(stat(x,'turnovers','nba:101')))=='a blank number')
ck('one id, two men',tw(lambda x:stat(x,'steals','nba:101').update(player_name='Someone Else'))=='one id, two men');ck('a man on both teams',tw(lambda x:stat(x,'steals','nba:101').update(team_abbr='NYK'))=='one id, two men')
ck('a man without an id',tw(lambda x:stat(x,'steals','nba:101').update(player_id=None))=='a player without an id');ck('a number twice',tw(lambda x:x['stats'].append(dict(stat(x,'steals','nba:101'))))=='a number twice')
ck('no league id',tw(lambda x:x['stats'].remove(stat(x,'nba_game_id')))=='no league game id')
ck('preseason, All-Star and play-in are left out, cup final and playoffs are in',[bool(no(N.box,game(league=k)[0],1)) for k in(12600001,32600001,52600101,62600001,42600101)]==[True,True,True,False,False])
def wrongq(x):  # a basket in the wrong quarter: his own total still adds up
  q=next(s for s in x['stats'] if s['stat_type']=='period_q1:points' and s['stat_value']>=2 and s['player_id']);q['stat_value']-=2;stat(x,'period_q2:points',q['player_id'])['stat_value']+=2
x=copy.deepcopy(d);wrongq(x);r=N.box(x,1);tm_=next(r['p'][p_][1] for p_ in r['p'] if x['stats'] and r['qr'][p_][0]!=N.box(d,1)['qr'][p_][0]);ck('a basket in the wrong quarter: nobody on that team keeps quarter points, everything else stays',all((r['q'][p_][0] is None and r['q'][p_][3] is None)==(v[1]==tm_) and r['q'][p_][1] is not None for p_,v in r['p'].items()) and r['qno']==9 and len(r['p'])==18)
x=copy.deepcopy(d);z_=next(e for e in x['stats'] if e['stat_type']=='period_q1:rebounds');z_['stat_value']+=1;r=N.box(x,1);ck('one man whose rebounds do not add up: only his rebounds are unknown',r['qno']==1 and r['q'][z_['player_id']][1] is None and r['q'][z_['player_id']][0] is not None and r['q'][z_['player_id']][2] is not None)
x=copy.deepcopy(d);q1=next(e for e in x['stats'] if e['stat_type']=='period_q1:rebounds' and e['stat_value']);stat(x,'period_h1:rebounds',q1['player_id'])['stat_value']-=1;stat(x,'period_q3:rebounds',q1['player_id'])['stat_value']+=1;q1['stat_value']-=1;print('known limit: a rebound moved to another quarter everywhere at once is not seen:',N.box(x,1)['qno']==0)
x=copy.deepcopy(d);x['stats']=[s for s in x['stats'] if not str(s['stat_type']).startswith('period_h1:')];ck('no half numbers: no quarters',N.box(x,1)['q'] is None)
b0=N.box(d,1)
# the outside review, Dec 31, 2026
def sm(x,who,v):stat(x,'minutes',who)['stat_value']=v
def f(x):v=stat(x,'minutes','nba:101')['stat_value'];stat(x,'minutes','nba:100')['stat_value']+=v-1;sm(x,'nba:101',True)
ck('True is not a minute, also when the sum fits',tw(f)=='minutes not known');ck('nobody plays more than the whole game',tw(lambda x:(sm(x,'nba:100',stat(x,'minutes','nba:100')['stat_value']+24),sm(x,'nba:101',stat(x,'minutes','nba:101')['stat_value']-24)))=='minutes not known')
want=lambda **k:no(N.box,d,1,dict(WT,**k))
ck('the game the schedule says: in',want()=='');ck('other teams, home and away swapped, another day: out',[want(a='BOS'),want(h='NY',a='LAL'),want(tip=iso(NOW-86400*30))]==['other teams than the schedule','home and away differ from the schedule','another day than the schedule'])
x=copy.deepcopy(d);sm(x,'nba:100',round(stat(x,'minutes','nba:100')['stat_value']-.25,2));r=N.box(x,1);ck('15 seconds missing: the box score stays, and it is not marked exact',r['tight'] is False and N.box(d,1)['tight'] is True)
def lu(r,out=2,bench=1,**k):
  T=[]
  for t,ab in((r['h'],'LAL'),(r['a'],'NYK')):T.append(dict(team_abbr=ab,status='confirmed',players=[dict(player_name=v[0],player_id=p,role='bench') for p,v in r['p'].items() if v[1]==t]+[dict(player_name=f'{t} Out{"ab"[j]}',player_id=f'nba:{ab=="NYK" and 9 or 8}{j}',role='inactive') for j in range(out)]+[dict(player_name=f'{t} Sat{"ab"[j]}',player_id=f'nba:{ab=="NYK" and 7 or 6}{j}',role='bench') for j in range(bench)]))
  return dict(games=[dict(dict(event_id=int(r['id']),source_game_id=r['nba'],teams=T),**k)])
S=N.new();N.take(S,'1',d,WT,NOW,True);c=N.lineup(S,lu(S['g']['1']));g1=S['g']['1'];ck('the lineup says who was inactive, and who was dressed but is not in the box score',c['lineups in']==1 and len(g1['sat'])==4 and len(g1['dressed'])==2)
def bl(f):S=N.new();N.take(S,'1',d,WT,NOW,True);L=lu(S['g']['1']);f(L['games'][0]);N.lineup(S,L);return S['g']['1']['sat']
ck('a lineup that is not confirmed, of another game, or that has a man who played as inactive says nothing',[bl(lambda g:g['teams'][0].update(status='expected')),bl(lambda g:g.update(source_game_id='0022600777')),bl(lambda g:g['teams'][0]['players'][0].update(role='inactive')),bl(lambda g:g['teams'][0]['players'].pop(0))]==[{}]*4)
def swap(g):a,b=g['teams'];a['players'],b['players']=b['players'],a['players']
def one_(g):a,b=g['teams'];a['players'][0],b['players'][0]=b['players'][0],a['players'][0]
ck('players under the wrong team, all of them or two: the whole lineup says nothing',[bl(swap),bl(one_)]==[{}]*2);ck('home and away the wrong way round: not used',bl(lambda g:(g['teams'][0].update(home=False),g['teams'][1].update(home=True)))=={} and bl(lambda g:(g['teams'][0].update(home=True),g['teams'][1].update(home=False)))!={})
g_=game(i=1)[0];S=N.new();N.take(S,'1',g_,WT,NOW,True);S['who']={'nba:100':['G','1','Home Mana Jr.']};S['g']['9']=copy.deepcopy(S['g']['1']);S['g']['9']['p']['nba:101'][0]='H. Manb';S['g']['8']=S['g']['1'];B,_=N.frames(S);ck('one man has one name in every game: the list\'s, else his most common one',set(B[B.athlete_id=='nba:100'].athlete_display_name)=={'Home Mana Jr.'} and set(B[B.athlete_id=='nba:101'].athlete_display_name)=={'Home Manb'})
# when it asks
class Api:
  def __init__(s):s.G={};s.n=collections.Counter();s.who=[dict(player_id=f'nba:{i}',position='G-F',jersey='5') for i in range(400)];s.sc=[]
  def __call__(s,path,ok404=False,**k):
    q=path.split('/');s.n[q[-1]]+=1
    if q[-1]=='ids':return dict(players=s.who)
    if q[-1]=='scores':return s.sc
    if q[-1]=='lineups':return None
    g=s.G.get(q[-2]);return copy.deepcopy(g[0 if q[-1]=='stats' else 1]) if g else None
ev=lambda i,t:dict(id=i,home_team='Los Angeles Lakers',away_team='New York Knicks',commence_time=iso(t))
a=Api();S=N.new();N.update(S,[ev(1,NOW-3600)],a,NOW);ck('a game that just started is not asked for',a.n['stats']==0 and S['open'])
g=game(i=1,ago=3600);live=(dict(g[0],status='live'),g[1]);a.G['1']=live;N.update(S,[],a,NOW+2*3600);ck('not over: asked once, not taken in',a.n['stats']==1 and not S['g']);N.update(S,[],a,NOW+2*3600+60);ck('and not again a minute later',a.n['stats']==1)
a.G['1']=g;N.update(S,[],a,NOW+3*3600);ck('over: in, with one more request',a.n['stats']==2 and list(S['g'])==['1'] and set(a.n)<={'stats','ids','scores','lineups'});N.update(S,[],a,NOW+5*3600);ck('then left alone until the next day',a.n['stats']==2)
L1=lu(S['g']['1']);h=copy.deepcopy(g);stat(h[0],'steals','nba:101')['stat_value']+=1;stat(h[0],'blocks_steals','nba:101')['stat_value']+=1;a.G['1']=h;c=N.update(S,[],a,NOW+22*3600);ck('next day: one more look brings the correction, then it is closed',c.get('corrected')==1 and not S['open'] and a.n['stats']==3 and S['g']['1']['p']['nba:101'][3+N.ST.index('steals')]==stat(h[0],'steals','nba:101')['stat_value'])
r_=S['g']['1'];m_=N.stamp(r_);ck('the mark of a copy names PropLine and the game, and moves with anything a grade can rest on',m_.startswith('propline/1 ') and N.stamp(copy.deepcopy(r_))==m_ and len({N.stamp(dict(r_,**{k:v})) for k,v in (('p',{}),('q',{'x':1}),('per',[1]),('sat',{'x':['A','NY']}),('s',[1,2]),('d','x'),('nba','x'))}|{m_})==8,m_);S3=copy.deepcopy(S);S3['dis']={'1':{'team':True}};Q3=N.frames(S3)[1];ck('the numbers nobody has settled travel with their game, and a new look does not drop them',Q3[0]['dis']=={'team':True} and Q3[0]['src']==m_ and N.frames(S)[1][0]['dis']=={})
w9=S['was']['1'];ck('a correction keeps the old number next to the new one, with the mark of each copy',len(w9)==1 and w9[0]['old']!=w9[0]['new']==N.stamp(S['g']['1']) and [c_[1] for c_ in w9[0]['changed']]==['steals'] and w9[0]['changed'][0][3]==w9[0]['changed'][0][2]+1,w9);S2=copy.deepcopy(S);S2['open']['1']=dict(tip=iso(NOW-3600),h='LAL',a='NY');S2['g']['1']['n']=1;a.G['1']=(dict(h[0],status='live'),h[1]);N.update(S2,[],a,NOW+23*3600);ck('a bad second answer never takes a good game out',S2['g']['1']['p']==S['g']['1']['p'])
q=game(i=2,quarters=False,ago=3600);a=Api();a.G['2']=q;S=N.new();e2=dict(ev(2,NOW-3600));N.update(S,[e2],a,NOW+3*3600);ck('no quarters in the box score: unknown, listed, and no play by play is asked for',S['g']['2']['q'] is None and S['noq']['2']['why']=='not in the box score' and a.n['plays']==0)
N.update(S,[],a,NOW+22*3600);ck('still open the day after, though the box score is closed','2' in S['open'] and S['g']['2']['n']==2)
full=copy.deepcopy(q[0])
a.G['2']=(dict(full,stats=full['stats']+[dict(player_name=x['player_name'],player_id=x['player_id'],team_abbr=x['team_abbr'],stat_type=f'period_{z}:{st}',stat_value=0 if z in('q1','q2','h1','q3') else x['stat_value']) for x in full['stats'] if x['player_id'] and x['stat_type'] in('points','rebounds','assists') for st in [x['stat_type']] for z in('q1','q2','q3','q4','h1')]),None);c=N.update(S,[],a,NOW+44*3600);ck('quarter points that do not make the team quarters stay unknown',S['g']['2']['q'] is None or all(v[0] is None for v in S['g']['2']['q'].values()),S['noq'])
q=game(i=2,quarters=False,ago=3600);a=Api();a.G['2']=q;S=N.new();N.update(S,[e2],a,NOW+3*3600)
for k in range(1,3):N.update(S,[],a,NOW+(22*k)*3600)
for k in range(3,14):N.update(S,[],a,NOW+(22*k)*3600)
ck('after eight looks it is closed, and stays on the list','2' not in S['open'] and '2' in S['noq'] and a.n['stats']<=9,a.n)
g3=game(i=2,ago=3600);S=N.new();N.take(S,'2',g3[0],dict(WT,tip=g3[0]['commence_time']),NOW,False);good=S['g']['2']['q'];cut=dict(g3[0],stats=[x for x in g3[0]['stats'] if not x['stat_type'].startswith('period_')]);N.take(S,'2',cut,dict(WT,tip=cut['commence_time']),NOW,True);ck('same box score, quarters gone: the good quarters stay',good and S['g']['2']['q']==good and '2' not in S['noq'])
h3=copy.deepcopy(cut);stat(h3,'steals','nba:101')['stat_value']+=1;stat(h3,'blocks_steals','nba:101')['stat_value']+=1;N.take(S,'2',h3,dict(WT,tip=cut['commence_time']),NOW,True);ck('a corrected box score without quarters: the old quarters are not carried over',S['g']['2']['q'] is None and '2' in S['noq'])
S=N.new();N.take(S,'3',game(i=3)[0],WT,NOW,True);w_=N.take(S,'4',game(i=4)[0],WT,NOW,True);ck('a team twice on one day is held back',w_=='held: a team twice on one day' and '4' in S['held'])
a=Api();a.G={'3':game(i=3,ago=3600),'4':(None,None)};a.G['4']=(dict(a.G['3'][0],id='4'),a.G['3'][1]);S=N.new();c=N.update(S,[ev(3,NOW-3600),ev(4,NOW-3600)],a,NOW+3*3600);ck('one league game under two numbers counts once, the other is held with the reason',list(S['g'])==['3'] and '4' not in S['open'] and '4' in S['held'],c)
a=Api();a.G={'5':({'status':'final','stats':[7]},None),'6':game(i=6,ago=3600)};S=N.new();c=N.update(S,[ev(5,NOW-3600),ev(6,NOW-3600)],a,NOW+3*3600);ck('one strange answer does not hold up the other games',list(S['g'])==['6'] and '5' in S['open'],c)
a=Api();S=N.new();t=NOW-3600
for k in range(24*7):N.update(S,[ev(9,t)] if k<2 else [],a,NOW+k*3600)
ck('a game that never comes: asked for less and less, then closed but still listed',5<=a.n['stats']<=30 and not S['open'] and S['held']['9']['closed']==1,a.n);ck('one player list and one score list a day',a.n['ids']==a.n['scores']<=8,a.n)
a=Api();S=N.new();c=N.update(S,[ev(i,NOW-9000) for i in range(300)],a,NOW,most=40);ck('it stops at its limit, everything counted, and games it did not ask about are not marked',sum(a.n.values())==40==c['requests'] and len(S['held'])==38,(a.n,len(S['held'])))
for m in(1,2,3):
  a=Api();S=N.new();a.G['1']=game(i=1,quarters=False,ago=3600);N.update(S,[ev(1,NOW-3600)],a,NOW+3*3600,most=m);ck(f'a limit of {m} is {m}',sum(a.n.values())==m,a.n)
a=Api();a.G['7']=game(i=7,ago=3600);S=N.new();N.update(S,[dict(ev(8,NOW),home_team='Duke Blue Devils')],a,NOW);a.sc=[dict(a.G['7'][0],home_team='Los Angeles Lakers')];S['day']='';N.update(S,[],a,NOW+3*3600);ck('a game nobody saw coming is found by the scores',list(S['g'])==['7'] and '8' not in S['open'])
def poke(o,dp=0):
  if isinstance(o,(dict,list)) and o and rnd.random()<.93:k=rnd.choice(list(o)) if isinstance(o,dict) else rnd.randrange(len(o));o[k]=poke(o[k],dp+1);return o
  return rnd.choice([None,[],{},'x',5,float('nan'),-1,True,'nba:101',10**30])
err=0;got=0
for z in range(3000):
  a=Api();a.G={'1':(poke(copy.deepcopy(d)),None)};S=N.new()
  try:N.update(S,[ev(1,NOW-3600)],a,NOW+3*3600);json.dumps(S,allow_nan=False)
  except Exception as e:err+=1;le=repr(e)
  if S['g'] and N.same(dict(S['g']['1'],q=0,per=0,tip=0,tight=0))!=N.same(dict(b0,q=0,per=0,tip=0,tight=0)):got+=1;lg=[(k,S['g']['1'][k],b0[k]) for k in b0 if k in S['g']['1'] and S['g']['1'][k]!=b0[k] and k!='p']+[(S['g']['1']['p'][k],b0['p'][k]) for k in b0['p'] if S['g']['1']['p'].get(k)!=b0['p'][k]]
ck('3,000 broken answers: never an error',err==0,err and le);print('broken answers that got in with a changed number:',got,'of 3000',lg if got else '')
print(f'NBA BOX TESTS {n} failed {bad}');sys.exit(bool(bad))
