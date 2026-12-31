"""NBA box scores from PropLine, in place of the ESPN based files. STAGING, December 31, 2026. Not on the live app.
One small record a game, kept locked in the saved history. A game gets in only when everything below adds up. If not, it stays out, is counted and is asked for again: a missing game is never a game with zeros.
  update(store, events, api, now): asks for games that should be over. Two requests a game: soon after the end, and once more the next day for corrections. One request a day for the player list.
  frames(store): the two tables engine.py reads.
PropLine lists only men who played. So 'he sat out' is proved, not guessed: the minutes must come to exactly five men for the whole game. With a man missing they do not."""
import collections,math,unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo
ET=ZoneInfo('America/New_York');V=1
AB=dict(GSW='GS',NYK='NY',SAS='SA',NOP='NO',UTA='UTAH',WAS='WSH')  # the app's own team letters
TEAMS=set('ATL BKN BOS CHA CHI CLE DAL DEN DET GS HOU IND LAC LAL MEM MIA MIL MIN NO NY OKC ORL PHI PHX POR SA SAC TOR UTAH WSH'.split())
NAMES=dict(hawks='ATL',nets='BKN',celtics='BOS',hornets='CHA',bulls='CHI',cavaliers='CLE',mavericks='DAL',nuggets='DEN',pistons='DET',warriors='GS',rockets='HOU',pacers='IND',clippers='LAC',lakers='LAL',grizzlies='MEM',heat='MIA',bucks='MIL',timberwolves='MIN',pelicans='NO',knicks='NY',thunder='OKC',magic='ORL',sixers='PHI',suns='PHX',blazers='POR',spurs='SA',kings='SAC',raptors='TOR',jazz='UTAH',wizards='WSH');NAMES['76ers']='PHI'
FULL=dict(ATL='Atlanta Hawks',BKN='Brooklyn Nets',BOS='Boston Celtics',CHA='Charlotte Hornets',CHI='Chicago Bulls',CLE='Cleveland Cavaliers',DAL='Dallas Mavericks',DEN='Denver Nuggets',DET='Detroit Pistons',GS='Golden State Warriors',HOU='Houston Rockets',IND='Indiana Pacers',LAC='LA Clippers',LAL='Los Angeles Lakers',MEM='Memphis Grizzlies',MIA='Miami Heat',MIL='Milwaukee Bucks',MIN='Minnesota Timberwolves',NO='New Orleans Pelicans',NY='New York Knicks',OKC='Oklahoma City Thunder',ORL='Orlando Magic',PHI='Philadelphia 76ers',PHX='Phoenix Suns',POR='Portland Trail Blazers',SA='San Antonio Spurs',SAC='Sacramento Kings',TOR='Toronto Raptors',UTAH='Utah Jazz',WSH='Washington Wizards')
COL=dict(points='points',rebounds='rebounds',assists='assists',threes='three_point_field_goals_made',steals='steals',blocks='blocks',turnovers='turnovers',field_goals_attempted='field_goals_attempted',threes_attempted='three_point_field_goals_attempted',free_throws_attempted='free_throws_attempted',offensive_rebounds='offensive_rebounds')
ST=list(COL);PQ=[f'{q}:{s}' for q in('q1','h1') for s in('points','rebounds','assists')]
SUMS=dict(points_assists=('points','assists'),points_rebounds=('points','rebounds'),points_rebounds_assists=('points','rebounds','assists'),rebounds_assists=('rebounds','assists'),blocks_steals=('blocks','steals'))
class No(Exception):pass
def need(ok,why):
  if not ok:raise No(why)
def cnt(x):  # a whole number of something, or not usable
  return int(x) if isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and x==int(x) and x>=0 else None
plain=lambda s:unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()  # names without accents, as the app has always shown them
def team(s):return NAMES.get((s or '').lower().split(' ')[-1])
def when(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def box(d,i=None):  # PropLine's answer for one game -> one record. Raises No with the reason
  need(isinstance(d,dict) and isinstance(d.get('stats'),list),'no answer');need(d.get('status')=='final','not final');need(i is None or str(d.get('id'))==str(i),'another game')
  h,a=team(d.get('home_team')),team(d.get('away_team'));need(h and a and h!=a,'team not known');hs,as_=cnt(d.get('home_score')),cnt(d.get('away_score'));need(hs is not None and as_ is not None and hs!=as_ and hs+as_>100,'no score')
  P=collections.defaultdict(dict);G={};who={};tm={}
  for x in d['stats']:
    k,v,p=x.get('stat_type'),x.get('stat_value'),x.get('player_id')
    if not x.get('player_name'):
      if not x.get('team_abbr'):need(k not in G or G[k]==v,'a game number twice');G[k]=v
      continue
    need(isinstance(p,str) and p.startswith('nba:') and p[4:].isdigit(),'a player without an id');t=AB.get(x.get('team_abbr'),x.get('team_abbr'));need(t in(h,a),'a player on neither team')
    need(who.setdefault(p,x['player_name'])==x['player_name'] and tm.setdefault(p,t)==t,'one id, two men');need(k not in P[p],'a number twice');P[p][k]=v
  g=cnt(G.get('nba_game_id'));need(g is not None,'no league game id');g=f'{g:010d}';need(g[2] in '246','not a game that counts')  # 2 regular season, 4 playoffs, 6 the cup final. Preseason, All-Star and play-in are not used, as before
  ot=cnt(G.get('overtime_periods'));need(ot is not None and ot<9,'overtime not known')
  for p,v in P.items():
    for s in ST:need(cnt(v.get(s)) is not None and cnt(v[s])<=150,'a blank number')
    need(cnt(v['offensive_rebounds'])<=cnt(v['rebounds']) and 3*cnt(v['threes'])<=cnt(v['points']) and cnt(v['threes'])<=cnt(v['threes_attempted'])<=cnt(v['field_goals_attempted']),'numbers that can not be')
    for s,c in SUMS.items():need(s not in v or cnt(v[s])==sum(cnt(v[q]) for q in c),'a sum that does not add up')
    need(isinstance(v.get('minutes'),(int,float)) and math.isfinite(v['minutes']) and v['minutes']>0,'minutes not known')
  for t,z in((h,hs),(a,as_)):
    M=[p for p in P if tm[p]==t];need(5<=len(M)<=18,'too few or too many men');need(sum(cnt(P[p]['points']) for p in M)==z,'points do not make the score')
    need(abs(sum(P[p]['minutes'] for p in M)-(240+25*ot))<=.35,'minutes do not make five men')  # 20 rounded numbers can be .1 off. A man left out for 21 seconds or more is seen
  per={}
  for q in('q1','q2','q3','q4','h1'):
    x,y=cnt(G.get(f'period_{q}_home')),cnt(G.get(f'period_{q}_away'));per[q]=[x,y] if x is not None and y is not None else None
  if None not in per.values():need(all(per['h1'][j]==per['q1'][j]+per['q2'][j] for j in(0,1)) and all((sum(per[q][j] for q in('q1','q2','q3','q4'))<=z) if ot else (sum(per[q][j] for q in('q1','q2','q3','q4'))==z) for j,z in((0,hs),(1,as_))),'quarters do not make the score')
  Q={p:[cnt(v.get('period_'+k)) for k in PQ] for p,v in P.items()}
  r=dict(v=V,id=str(d['id']),nba=g,tip=d['commence_time'],d=str(when(d['commence_time']).astimezone(ET).date()),h=h,a=a,s=[hs,as_],ot=ot,per=[per['q1'],per['h1']] if per['q1'] and per['h1'] else None,p={p:[who[p],tm[p],round(v['minutes'],2),*[cnt(v[s]) for s in ST]] for p,v in sorted(P.items())},q=None)
  if r['per'] and split(r,Q,{p:[[cnt(v.get(f'period_{q}:{s}')) for q in('q1','q2','q3','q4')] for s in('points','rebounds','assists')] for p,v in P.items()}):r['q']=Q
  return r
def split(r,Q,every=None):  # do these quarter and half numbers fit the box score and the team's own quarters?
  if any(None in v for v in Q.values()) or set(Q)!=set(r['p']):return False
  for p,v in Q.items():
    b=r['p'][p][3:6]
    if any(not v[j]<=v[j+3]<=b[j] for j in range(3)):return False
    if every:
      for j,e in enumerate(every[p]):
        if None in e or e[0]!=v[j] or e[0]+e[1]!=v[j+3] or (sum(e)>b[j] if r['ot'] else sum(e)!=b[j]):return False
  return all(sum(v[3*n] for p,v in Q.items() if r['p'][p][1]==t)==r['per'][n][j] for j,t in enumerate((r['h'],r['a'])) for n in(0,1))  # every basket in its right quarter: the players' points must make the team's
def plays(r,d):  # early games have no player quarters in the box score. Count them from the plays, and keep them only when the plays also make his whole box score
  need(isinstance(d,dict) and d.get('final') is True and str(d.get('nba_game_id'))==r['nba'] and isinstance(d.get('plays'),list),'no final plays');C=collections.Counter();S=collections.defaultdict(lambda:[0,0]);seen=set()
  for x in d['plays']:
    need(x.get('id') not in seen,'a play twice');seen.add(x.get('id'));n=cnt(x.get('period'));need(n and n<=4+r['ot'],'a play in no quarter');S[n]=[max(S[n][0],cnt(x.get('score_home')) or 0),max(S[n][1],cnt(x.get('score_away')) or 0)]
    if x.get('type') in('2pt','3pt','freethrow') and x.get('shot_result')=='made':
      C[x.get('player_id'),0,n]+=cnt(x.get('points')) or 0
      if x.get('assist_player_id'):C[x['assist_player_id'],2,n]+=1
    if x.get('type')=='rebound' and x.get('player_id'):C[x['player_id'],1,n]+=1
  need(not {k[0] for k in C}-set(r['p']),'a play by a man not in the box score')
  for p,b in r['p'].items():need(all(sum(C[p,j,n] for n in range(1,5+r['ot']))==b[3+j] for j in range(3)),'plays do not make the box score')
  Q={p:[sum(C[p,j,m] for m in range(1,hi+1)) for hi in(1,2) for j in range(3)] for p in r['p']};per=[S[1],S[2]]
  need(r['per'] is None or r['per']==per,'plays and quarters differ');z=dict(r,per=per);need(split(z,Q),'quarters do not add up');return dict(z,q=Q)
def same(r):return {k:v for k,v in r.items() if k not in('at','n')}
def new():return dict(v=V,g={},open={},no={},who={},pos={},day='')  # pos: G, F or C as the app had it for every man when the source changed, so the matchup ranks do not move. New men get PropLine's first letter
def update(S,events,api,now,most=80):  # events: what PropLine lists as coming up, remembered until each game is in. Returns counts for the log, never names
  C=collections.Counter();spent=lambda:C['requests']
  for e in events:
    if e.get('is_outright') or not(team(e.get('home_team')) and team(e.get('away_team'))):continue
    S['open'][str(e['id'])]=e['commence_time']  # also a moved tip
  today=str(datetime.fromtimestamp(now,ET).date())
  if S['day']!=today:
    C['requests']+=1;d=api('/sports/basketball_nba/players/ids',ok404=True)
    if isinstance(d,dict) and len(d.get('players') or [])>300:
      for p in d['players']:
        if p.get('player_id') and p.get('position'):S['who'][p['player_id']]=[p['position'],p.get('jersey') or '']  # men who left the league stay on the list
      S['day']=today
    C['requests']+=1
    for e in api('/sports/basketball_nba/scores',ok404=True,days_from=4) or []:  # a game nobody saw coming
      i=str(e.get('id'))
      if e.get('status')=='final' and i not in S['g'] and team(e.get('home_team')):S['open'].setdefault(i,e['commence_time'])
  for i,t in sorted(S['open'].items(),key=lambda z:z[1]):
    age=now-when(t).timestamp();o=S['no'].get(i,{});r=S['g'].get(i)
    if age<2*3600+600 or spent()>=most:continue
    if r and r.get('n',1)>1:S['open'].pop(i);continue
    if r and age<20*3600:continue
    if o and now-o['at']<min(900*2**min(o['n'],6),6*3600):continue  # not in yet: wait a little longer each time
    C['requests']+=1;d=api(f'/sports/basketball_nba/events/{i}/stats',ok404=True)
    try:
      z=box(d,i)
      if not z['q']:
        if r and r['q'] and same(dict(z,q=0,per=0))==same(dict(r,q=0,per=0)):z=dict(z,q=r['q'],per=r['per'])
        else:
          C['requests']+=1
          try:z=plays(z,api(f'/sports/basketball_nba/events/{i}/plays',ok404=True))
          except Exception as e:C['no quarters: '+(str(e) if isinstance(e,No) else type(e).__name__)]+=1
      twin=[j for j,g in S['g'].items() if g['nba']==z['nba'] and j!=i];need(not twin,'the same league game under another number')
      z['at']=int(now);z['n']=2 if age>=20*3600 else 1;C['corrected']+=bool(r) and same(r)!=same(z);S['g'][i]=z;S['no'].pop(i,None);C['games in']+=not r
      if z['n']>1:S['open'].pop(i)
    except Exception as x:
      e=x if isinstance(x,No) else 'not readable, '+type(x).__name__  # one strange answer never holds up the other games
      C['waiting: '+str(e)]+=1;S['no'][i]=dict(at=int(now),n=o.get('n',0)+1,why=str(e))
      if age>5*86400 or str(e) in('not a game that counts','the same league game under another number'):S['open'].pop(i);S['no'].pop(i)
      if age>5*86400 and str(e)!='not final':C['GAVE UP ON A GAME']+=1
  yr=max((r['nba'][3:5] for r in S['g'].values()),default='');S['g']={i:r for i,r in S['g'].items() if r['nba'][3:5]==yr};C['games on file']=len(S['g']);return dict(C)
def frames(S):  # what engine.py reads: the box scores, and points, rebounds and assists by quarter
  import pandas as pd
  B=[];Q=[];g1=lambda x:x[:1] if x else ''
  yr=max((r['nba'][3:5] for r in S['g'].values()),default='')  # one season at a time, as before
  for i,r in sorted(((i,r) for i,r in S['g'].items() if r['nba'][3:5]==yr),key=lambda z:(z[1]['tip'],z[0])):
    for p,v in r['p'].items():
      t=v[1];hm=t==r['h'];w=S['who'].get(p) or ['',''];o=r['a'] if hm else r['h'];s=r['s'] if hm else r['s'][::-1]
      B.append(dict(game_id=i,season_type=3 if r['nba'][2]=='4' else 2,game_date=r['d'],athlete_id=p,athlete_display_name=plain(v[0]),minutes=float(math.floor(v[2]+.5)),did_not_play=False,played=True,team_abbreviation=t,opponent_team_abbreviation=o,home_away='home' if hm else 'away',team_display_name=FULL[t],team_score=s[0],opponent_team_score=s[1],team_winner=s[0]>s[1],athlete_position_abbreviation=S.get('pos',{}).get(p) or g1(w[0]),athlete_jersey=w[1],**{COL[c]:float(x) for c,x in zip(ST,v[3:])}))
    Q.append(dict(game_id=i,d=r['d'],h=r['h'],a=r['a'],s=r['s'],per=r['per'],q=r['q']))
  return pd.DataFrame(B),Q
