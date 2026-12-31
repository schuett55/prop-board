"""NBA box scores from PropLine, in place of the ESPN based files. STAGING, December 31, 2026. Not on the live app.
One small record a game, kept locked. A game gets in only when everything below adds up and it is the game the schedule says: same number, teams and day. If not, it is held back with the reason, never dropped and never read as zeros.
Box scores and lineups only. Play by play is not asked for and not read: PropLine's terms don't name it. Quarters come from the box score or stay unknown.
PropLine's box score lists only men who played. Not being in it proves nothing by itself: 'sat out' needs the lineup to list him as inactive. A man who was dressed and isn't in the box score is unknown.
  update(store, events, api, now): asks for games that should be over. Once soon after the end, once the next day for corrections, and one lineup list a day.
  frames(store): the two tables engine.py reads."""
import collections,hashlib,json,math,unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo
ET=ZoneInfo('America/New_York');V=2
AB=dict(GSW='GS',NYK='NY',SAS='SA',NOP='NO',UTA='UTAH',WAS='WSH')  # the app's own team letters
TEAMS=set('ATL BKN BOS CHA CHI CLE DAL DEN DET GS HOU IND LAC LAL MEM MIA MIL MIN NO NY OKC ORL PHI PHX POR SA SAC TOR UTAH WSH'.split())
NAMES=dict(hawks='ATL',nets='BKN',celtics='BOS',hornets='CHA',bulls='CHI',cavaliers='CLE',mavericks='DAL',nuggets='DEN',pistons='DET',warriors='GS',rockets='HOU',pacers='IND',clippers='LAC',lakers='LAL',grizzlies='MEM',heat='MIA',bucks='MIL',timberwolves='MIN',pelicans='NO',knicks='NY',thunder='OKC',magic='ORL',sixers='PHI',suns='PHX',blazers='POR',spurs='SA',kings='SAC',raptors='TOR',jazz='UTAH',wizards='WSH');NAMES['76ers']='PHI'
FULL=dict(ATL='Atlanta Hawks',BKN='Brooklyn Nets',BOS='Boston Celtics',CHA='Charlotte Hornets',CHI='Chicago Bulls',CLE='Cleveland Cavaliers',DAL='Dallas Mavericks',DEN='Denver Nuggets',DET='Detroit Pistons',GS='Golden State Warriors',HOU='Houston Rockets',IND='Indiana Pacers',LAC='LA Clippers',LAL='Los Angeles Lakers',MEM='Memphis Grizzlies',MIA='Miami Heat',MIL='Milwaukee Bucks',MIN='Minnesota Timberwolves',NO='New Orleans Pelicans',NY='New York Knicks',OKC='Oklahoma City Thunder',ORL='Orlando Magic',PHI='Philadelphia 76ers',PHX='Phoenix Suns',POR='Portland Trail Blazers',SA='San Antonio Spurs',SAC='Sacramento Kings',TOR='Toronto Raptors',UTAH='Utah Jazz',WSH='Washington Wizards')
COL=dict(points='points',rebounds='rebounds',assists='assists',threes='three_point_field_goals_made',steals='steals',blocks='blocks',turnovers='turnovers',field_goals_attempted='field_goals_attempted',threes_attempted='three_point_field_goals_attempted',free_throws_attempted='free_throws_attempted',offensive_rebounds='offensive_rebounds')
ST=list(COL)
SUMS=dict(points_assists=('points','assists'),points_rebounds=('points','rebounds'),points_rebounds_assists=('points','rebounds','assists'),rebounds_assists=('rebounds','assists'),blocks_steals=('blocks','steals'))
class No(Exception):pass
def need(ok,why):
  if not ok:raise No(why)
def cnt(x):  # a whole number of something, or not usable
  return int(x) if isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and x==int(x) and x>=0 else None
plain=lambda s:unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()  # names without accents, as the app has always shown them
def team(s):return NAMES.get((s or '').lower().split(' ')[-1])
def when(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def mins(x):return float(x) if isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and x>0 else None
day=lambda s:str(when(s).astimezone(ET).date())
def box(d,i=None,want=None):  # PropLine's answer for one game -> one record. want: what the schedule says, dict(tip,h,a). Raises No with the reason
  need(isinstance(d,dict) and isinstance(d.get('stats'),list),'no answer');need(d.get('status')=='final','not final');need(i is None or str(d.get('id'))==str(i),'another game')
  h,a=team(d.get('home_team')),team(d.get('away_team'));need(h and a and h!=a,'team not known');hs,as_=cnt(d.get('home_score')),cnt(d.get('away_score'));need(hs is not None and as_ is not None and hs!=as_ and hs+as_>100,'no score')
  try:tip=d['commence_time'];dd=day(tip)
  except Exception:raise No('no start time')
  if want:need({h,a}=={want['h'],want['a']},'other teams than the schedule');need(h==want['h'],'home and away differ from the schedule');need(dd==day(want['tip']),'another day than the schedule')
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
    need(mins(v.get('minutes')) is not None and v['minutes']<=48+5*ot+.02,'minutes not known')
  tight=True
  for t,z in((h,hs),(a,as_)):
    M=[p for p in P if tm[p]==t];need(5<=len(M)<=18,'too few or too many men');need(sum(cnt(P[p]['points']) for p in M)==z,'points do not make the score')
    off=abs(sum(P[p]['minutes'] for p in M)-(240+25*ot));need(off<=.35,'minutes do not make five men');tight&=off<=.005*len(M)+.011  # tight: no more off than rounding. Kept as a note. It is not proof that somebody sat out
  per={}
  for q in('q1','q2','q3','q4','h1'):
    x,y=cnt(G.get(f'period_{q}_home')),cnt(G.get(f'period_{q}_away'));per[q]=[x,y] if x is not None and y is not None else None
  if None not in per.values():need(all(per['h1'][j]==per['q1'][j]+per['q2'][j] for j in(0,1)) and all((sum(per[q][j] for q in('q1','q2','q3','q4'))<=z) if ot else (sum(per[q][j] for q in('q1','q2','q3','q4'))==z) for j,z in((0,hs),(1,as_))),'quarters do not make the score')
  want_q=['q1','q2','q3','q4']+[f'ot{n+1}' for n in range(ot)];raw={p:[[cnt(v.get(f'period_{q}:{s}')) for q in want_q+['h1']] for s in('points','rebounds','assists')] for p,v in P.items()}
  r=dict(v=V,id=str(d['id']),nba=g,tip=tip,d=dd,tight=tight,sat={},h=h,a=a,s=[hs,as_],ot=ot,per=[per['q1'],per['h1']] if per['q1'] and per['h1'] else None,p={p:[who[p],tm[p],round(v['minutes'],2),*[cnt(v[s]) for s in ST]] for p,v in sorted(P.items())},qr=raw)
  r['q'],r['noq'],r['qno']=split(r);return r
def split(r):  # which 1st quarter and 1st half numbers can be used, man by man and stat by stat -> (numbers or None, why not, how many are left out)
  Z=r['qr']
  if not r['per'] or all(x is None for v in Z.values() for e in v for x in e):return None,'not in the box score',0
  O={p:[None]*6 for p in Z};n=0
  for j in range(3):
    ok={p:None not in e and e[0]+e[1]==e[-1] and sum(e[:-1])==r['p'][p][3+j] for p,v in Z.items() for e in [v[j]]}  # all his quarters, and overtimes, make his whole game, and the first two make the half
    if j==0:
      for k,t in enumerate((r['h'],r['a'])):  # the men's points must also make the team's own quarter and half. One man wrong and nobody's quarter points on that team are used. Rebounds and assists have no team number to hold them to
        M=[p for p in Z if r['p'][p][1]==t]
        if not all(ok[p] for p in M) or sum(Z[p][0][0] for p in M)!=r['per'][0][k] or sum(Z[p][0][-1] for p in M)!=r['per'][1][k]:ok.update({p:False for p in M})
    for p in Z:
      if ok[p]:O[p][j],O[p][j+3]=Z[p][j][0],Z[p][j][-1]
      else:n+=1
  return (O,'',n) if n<3*len(Z) else (None,'quarters do not add up',n)
def lineup(S,L):  # one day's final lineups -> who was inactive. Only a confirmed list for the same league game counts
  C=collections.Counter()
  for g in (L or {}).get('games') or [] if isinstance(L,dict) else []:
    try:
      r=S['g'].get(str(g['event_id']));T=g['teams']
      if not r:continue
      if str(g['source_game_id'])!=r['nba'] or {AB.get(t['team_abbr'],t['team_abbr']) for t in T}!={r['h'],r['a']} or len(T)!=2 or any(bool(t.get('home'))!=(AB.get(t['team_abbr'],t['team_abbr'])==r['h']) for t in T if 'home' in t) or any(t['status']!='confirmed' for t in T):C['lineup not usable']+=1;continue
      O={};D={}
      for t in T:
        for p in t['players']:
          k=p['player_id'];need(isinstance(k,str) and k.startswith('nba:') and k not in O and k not in D,'lineup');(O if p['role']=='inactive' else D)[k]=[p['player_name'],AB.get(t['team_abbr'],t['team_abbr'])]
      if set(O)&set(r['p']) or not set(r['p'])<=set(D) or any(D[k][1]!=v[1] for k,v in r['p'].items()):C['lineup and box score disagree']+=1;r['sat']={};r['lu']='disagrees';continue  # then neither one says who sat out
      r['sat']=O;r['lu']='ok';r['dressed']={k:v for k,v in D.items() if k not in r['p']};C['lineups in']+=1
    except Exception:C['lineup not usable']+=1
  return C
def stamp(r):return f"propline/{r['id']} "+hashlib.sha256(json.dumps([r.get(k) for k in('nba','d','h','a','s','p','q','per','sat')],sort_keys=True).encode()).hexdigest()[:12]  # which copy a grade came from: PropLine, its number for the game, and a mark of everything a grade can rest on: score, box score, quarters and who was inactive
def same(r):return {k:v for k,v in r.items() if k not in('at','n','bad','again','q','qr','qno','per','noq','sat','lu','dressed')}  # the box score itself
# dis: numbers two sources disagree on, by game: {'full': {player: [stats]}, 'part': {player: [stats]}, 'team': True}. Nobody has settled them, so nothing new is graded from them. Taken out of the list by hand when there is proof
def new():return dict(v=V,g={},open={},held={},noq={},who={},pos={},lud={},day='')  # held: games kept out, with the reason. noq: games without usable quarters. pos: G, F or C as the app had it for every man when the source changed, so the matchup ranks do not move. New men get PropLine's first letter
def take(S,i,d,want,now,final):  # one answer into the store. Never raises. Returns what happened
  o=S['held'].get(i,{})
  try:
    z=box(d,i,want);r=S['g'].get(i);need(not [j for j,g in S['g'].items() if g['nba']==z['nba'] and j!=i],'the same league game under another number')
    need(not [j for j,g in S['g'].items() if j!=i and g['d']==z['d'] and {g['h'],g['a']}&{z['h'],z['a']}],'a team twice on one day')
    if r and same(dict(r,tip=0))==same(dict(z,tip=0)):  # nothing changed: keep what was good
      z['sat'],z['lu'],z['dressed']=r['sat'],r.get('lu',''),r.get('dressed',{})
      if not z['q'] and r['q']:z['q'],z['qr'],z['qno'],z['per'],z['noq']=r['q'],r['qr'],r['qno'],r['per'],''
    if r and r['p']!=z['p']:  # a correction: the old numbers are kept next to the new ones, with both marks
      W=[(p,k,(r['p'].get(p) or {}) and r['p'][p][3+j],(z['p'].get(p) or {}) and z['p'][p][3+j]) for p in sorted(set(r['p'])|set(z['p'])) for j,k in enumerate(ST) if (r['p'].get(p) or [None]*(3+len(ST)))[3+j]!=(z['p'].get(p) or [None]*(3+len(ST)))[3+j]]
      S.setdefault('was',{}).setdefault(i,[]).append(dict(at=int(now),old=stamp(r),new=stamp(z),got=r['at'],changed=[list(w) for w in W]))
    z['at']=int(now);z['n']=2 if final else 1;S['g'][i]=z;S['held'].pop(i,None)
    if z['q']:S['noq'].pop(i,None)
    else:S['noq'][i]=dict(n=S['noq'].get(i,{}).get('n',0)+1,at=int(now),why=z['noq'])
    return 'games in' if not r else 'corrected' if same(dict(r,tip=0))!=same(dict(z,tip=0)) else 'looked at again'
  except Exception as x:
    e=str(x) if isinstance(x,No) else 'not readable, '+type(x).__name__;S['held'][i]=dict(at=int(now),n=o.get('n',0)+1,why=e);return 'held: '+e
def update(S,events,api,now,most=80):  # events: what PropLine lists as coming up, remembered until each game is in. Returns counts for the log, never names
  C=collections.Counter();today=str(datetime.fromtimestamp(now,ET).date())
  def ask(*a,**k):  # never more than `most` in one go
    if C['requests']>=most:return ask
    C['requests']+=1;return api(*a,**k)
  for e in events:
    h,a=team(e.get('home_team')),team(e.get('away_team'))
    if e.get('is_outright') or not h or not a or h==a:continue
    S['open'][str(e['id'])]=dict(tip=e['commence_time'],h=h,a=a)  # also a moved tip, as long as PropLine still lists it as coming
  if S['day']!=today:
    d=ask('/sports/basketball_nba/players/ids',ok404=True)
    if isinstance(d,dict) and len(d.get('players') or [])>300:
      for p in d['players']:
        if p.get('player_id') and p.get('position'):S['who'][p['player_id']]=[p['position'],p.get('jersey') or '',p.get('name') or '']  # men who left the league stay on the list
      S['day']=today
    d=ask('/sports/basketball_nba/scores',ok404=True,days_from=4)
    for e in d if isinstance(d,list) else []:  # a game nobody saw coming
      i=str(e.get('id'));h,a=team(e.get('home_team')),team(e.get('away_team'))
      if e.get('status')=='final' and i not in S['g'] and h and a and h!=a:S['open'].setdefault(i,dict(tip=e['commence_time'],h=h,a=a))
  for i,w in sorted(S['open'].items(),key=lambda z:z[1]['tip']):
    age=now-when(w['tip']).timestamp();r=S['g'].get(i);o=S['held'].get(i);q=S['noq'].get(i)
    if age<2*3600+600:continue
    if r and r['n']>1 and (not q or q['n']>=8):S['open'].pop(i);continue  # in, and closed. Without quarters after eight looks it stays on the noq list
    if r and r['n']>1 and now-q['at']<20*3600:continue
    if r and r['n']==1 and (age<20*3600 or r.get('bad') and now-r['at']<6*3600):continue
    if o and now-o['at']<min(900*2**min(o['n'],6),6*3600):continue  # not in yet: wait a little longer each time
    d=ask(f'/sports/basketball_nba/events/{i}/stats',ok404=True)
    if d is ask:C['not asked, limit reached']+=1;break  # a game we did not ask about is not a game without an answer
    keep=S['held'].get(i);w_=take(S,i,d,w,now,age>=20*3600);C[w_]+=1
    if w_.startswith('held') and r:S['held'].pop(i,None);r['at']=int(now);r['bad']=1;r['n']=2 if age>5*86400 else r['n'];C['kept the good copy']+=1  # a bad second answer never takes a good game out
    elif w_.startswith('held') and (age>5*86400 or 'not a game that counts' in w_ or 'under another number' in w_):S['open'].pop(i);S['held'][i]['closed']=1  # stays on the held list
    elif i in S['g'] and S['g'][i]['n']>1 and i not in S['noq']:S['open'].pop(i)
  for d in sorted({r['d'] for r in S['g'].values() if not r.get('lu') and r['at']>now-3*86400}):
    if now-S['lud'].get(d,0)<6*3600:continue
    x=ask('/sports/basketball_nba/lineups',ok404=True,date=d)
    if x is ask:break
    S['lud'][d]=int(now);C.update(lineup(S,x))
  S['lud']={d:t for d,t in S['lud'].items() if now-t<5*86400}
  yr=max((r['nba'][3:5] for r in S['g'].values()),default='');S['g']={i:r for i,r in S['g'].items() if r['nba'][3:5]==yr};C['games on file']=len(S['g']);C['games held back']=len(S['held']);C['games without quarters']=len(S['noq']);return dict(C)
def frames(S):  # what engine.py reads: the box scores, and points, rebounds and assists by quarter
  import pandas as pd
  B=[];Q=[];g1=lambda x:x[:1] if x else '';N=collections.defaultdict(collections.Counter)
  for r in S['g'].values():
    for p,v in r['p'].items():N[p][v[0]]+=1
  def nm(p,x):  # one man, one name, whatever a single box score calls him: the name on the player list, else the one he had most often
    w=S['who'].get(p) or [];return plain(w[2] if len(w)>2 and w[2] else max(N[p].items(),key=lambda z:(z[1],z[0]))[0] if N[p] else x)
  yr=max((r['nba'][3:5] for r in S['g'].values()),default='')  # one season at a time, as before
  for i,r in sorted(((i,r) for i,r in S['g'].items() if r['nba'][3:5]==yr),key=lambda z:(z[1]['tip'],z[0])):
    for p,v in r['p'].items():
      t=v[1];hm=t==r['h'];w=S['who'].get(p) or ['',''];o=r['a'] if hm else r['h'];s=r['s'] if hm else r['s'][::-1]
      B.append(dict(game_id=i,season_type=3 if r['nba'][2]=='4' else 2,game_date=r['d'],athlete_id=p,athlete_display_name=nm(p,v[0]),minutes=float(math.floor(v[2]+.5)),minutes_real=v[2],did_not_play=False,played=True,team_abbreviation=t,opponent_team_abbreviation=o,home_away='home' if hm else 'away',team_display_name=FULL[t],team_score=s[0],opponent_team_score=s[1],team_winner=s[0]>s[1],athlete_position_abbreviation=S.get('pos',{}).get(p) or g1(w[0]),athlete_jersey=w[1],**{COL[c]:float(x) for c,x in zip(ST,v[3:])}))
    Q.append(dict(game_id=i,d=r['d'],h=r['h'],a=r['a'],s=r['s'],per=r['per'],q=r['q'],src=stamp(r),dis=S.get('dis',{}).get(i,{}),sat={p:[nm(p,v[0]),v[1]] for p,v in r['sat'].items()}))
  return pd.DataFrame(B),Q
