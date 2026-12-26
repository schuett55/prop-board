"""Behind the scenes test for sports we do not show yet. Saves hockey, college basketball and esports lines a few times a day, grades hockey, college basketball and Dota, and prints totals only (never names, picks or odds: the log is public).
Everything is locked with the passcode in the "research" branch. Nothing here reaches the app."""
import os,re,sys,json,time,collections,statistics as st,unicodedata,io,urllib.request
from datetime import datetime,timezone,timedelta
from zoneinfo import ZoneInfo
from common import lock,unlock,api,LEFT,BOOKS
import pandas as pd
F=os.environ.get('SCOUT_STATE','research/research.json');ET=ZoneInfo('America/New_York');NOW=datetime.now(timezone.utc);BE=.5373
MK={'player_shots_on_goal':'shots_on_goal','player_points':'points','player_assists':'assists','player_blocked_shots':'blocked_shots','player_hits':'hits'}
ESP='player_kills_maps_1_2,player_headshots_maps_1_2,player_kills_maps_1_3,player_headshots_maps_1_3,player_kills,player_headshots'
CB=dict(player_points=['points'],player_rebounds=['rebounds'],player_assists=['assists'],player_threes=['three_point_field_goals_made'],player_points_rebounds_assists=['points','rebounds','assists'],player_points_rebounds=['points','rebounds'],player_points_assists=['points','assists'],player_rebounds_assists=['rebounds','assists'])
CBF='https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_mens_college_basketball_player_boxscores/player_box_%d.parquet'
full=lambda n:norm(re.sub(r'\(.*?\)','',n)).replace(' jr','').replace(' iii','').replace(' ii','')
SD='https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nhl_player_boxscores/player_box_%d.parquet'
norm=lambda s:re.sub('[^a-z ]','',unicodedata.normalize('NFD',s.lower())).strip()
def short(n):  # the stats file writes B. Tkachuk
  w=[x for x in norm(n).split() if x not in('jr','sr','ii','iii')];return f'{w[0][0]} {w[-1]}' if w else ''
imp=lambda a:100/(a+100) if a>0 else -a/(-a+100)
def games(sport,**q):  # one request brings every game
  R=api(f'/sports/{sport}/odds',**q) or [];return [(g,datetime.fromisoformat(g['commence_time'].replace('Z','+00:00'))) for g in R if NOW<datetime.fromisoformat(g['commence_time'].replace('Z','+00:00'))<NOW+timedelta(hours=36)]
def player_lines(S,sport,MK,short,least=3):  # least: how many sportsbooks must price it both ways
  n=0
  for g,t in games(sport,markets=','.join(MK),bookmakers=BOOKS):
    P=collections.defaultdict(dict);U={}
    for b in g['bookmakers']:
      for m in b['markets']:
        q=collections.defaultdict(dict)
        for o in m['outcomes']:
          if m['key'] in MK and o.get('point') is not None and o.get('description') and not m.get('suspended_at'):q[o['description'],o['point']][o['name']]=o
        for (p,pt),z in q.items():
          if b['key']=='underdog':
            if 'Over' in z:U[p,m['key'],pt]=[(z.get(s) or {}).get('payout_multiplier') for s in('Over','Under')]
          elif 'Over' in z and 'Under' in z:
            a,c=imp(z['Over']['price']),imp(z['Under']['price'])
            if a+c<1.25:P[short(p),m['key'],pt][b['key']]=a/(a+c)
    d=str(t.astimezone(ET).date());keep={(short(p),mk,pt):x for (p,mk,pt),x in U.items()}
    for k in set(P)|set(keep):
      v=P.get(k,{})
      if len(v)<least or k[2]%1==0:continue
      f=round(st.median(v.values()),4);i='|'.join([d,g['id'],k[0],k[1],str(k[2])]);r=S.setdefault(i,dict(f0=f,at=NOW.isoformat()[:16],res=None));om,um=keep.get(k,(None,None));r.update(f=f,n=len(v),om=om,um=um);n+=1
  return n
def esports(S):
  n=0
  for g,t in games('esports',markets=ESP,bookmakers='underdog,sleeper,prizepicks,courtside'):
    for b in g['bookmakers']:
      for m in b['markets']:
        for o in m['outcomes']:
          if o.get('point') is None or not o.get('description') or o['name']!='Over':continue
          i='|'.join([g['commence_time'][:16],g['id'],b['key'],m['key']+(('@'+m['period']) if m.get('period') else ''),re.sub('^None ','',o['description']),str(o['point'])]);r=S.setdefault(i,dict(game=g.get('tour'),event=g.get('tournament'),a=g['away_team'],h=g['home_team'],at=NOW.isoformat()[:16],res=None));r.update(x=o.get('payout_multiplier'),price=o.get('price'));n+=1
  return n
def box():
  y=NOW.year+(NOW.month>8);d=pd.read_parquet(io.BytesIO(urllib.request.urlopen(SD%y,timeout=90).read()));d['d']=d.game_date.astype(str).str[:10];d=d[(d.position!='G')&(d.toi.astype(str)!='00:00')].copy();d['k']=d.player_name.map(short);d['P']=['D' if p=='D' else 'F' for p in d.position]
  g=d[['game_id','team_abbrev']].drop_duplicates();o=g.merge(g,on='game_id');o=o[o.team_abbrev_x!=o.team_abbrev_y].set_axis(['game_id','team_abbrev','op'],axis=1);return d.merge(o,on=['game_id','team_abbrev']).sort_values('d')
def grade_college(S):
  W=[i for i,r in S.items() if r['res'] is None and i[:10]<str(NOW.astimezone(ET).date())]
  if not W:return 0
  y=NOW.year+(NOW.month>8);D=pd.read_parquet(io.BytesIO(urllib.request.urlopen(CBF%y,timeout=90).read()));D['d']=D.game_date.astype(str).str[:10];D['mi']=pd.to_numeric(D.minutes,errors='coerce').fillna(0);D=D[D.mi>0].copy();D['k']=D.athlete_display_name.map(full);D=D.sort_values('d');last=D.d.max();by={k:z for k,z in D.groupby('k')};n=0
  for i in W:
    d,_,k,mk,pt=i.split('|');z=by.get(k)
    if d>last:continue
    q=z[z.d==d] if z is not None else []
    if len(q)!=1:S[i]['res']='void';continue
    v=lambda x:x[CB[mk]].astype(float).sum(axis=1);h=v(z[(z.d<d)&(z.athlete_id==q.iloc[0].athlete_id)]).tail(10);S[i].update(res=int(float(v(q).iloc[0])>float(pt)),h=round(float((h>float(pt)).mean()),2) if len(h)>=8 else None);n+=1
  return n
team=lambda s:re.sub('(team|esports|gaming|club|esport)','',re.sub('[^a-z0-9]','',s.lower())) or re.sub('[^a-z0-9]','',s.lower())
nick=lambda s:re.sub('[^a-z0-9]','',s.lower())
def dota(path):
  time.sleep(1.1);return json.loads(urllib.request.urlopen(urllib.request.Request('https://api.opendota.com/api'+path,headers={'User-Agent':'prop-board/1.0'}),timeout=60).read())
def dota_maps(since):  # finished pro maps since a moment, newest first, a hundred at a time
  M=[];last=''
  for _ in range(12):
    R=dota('/proMatches'+last);M+=R
    if not R or min(x['start_time'] for x in R)<since:break
    last=f"?less_than_match_id={min(x['match_id'] for x in R)}"
  return M
def series(M,a,h,t):  # the maps two teams played around a start time, in order
  a,h=team(a),team(h);return sorted((x for x in M if {team(x.get('radiant_name') or ''),team(x.get('dire_name') or '')}=={a,h} and t-3600<x['start_time']<t+6*3600),key=lambda x:x['start_time'])
def grade_dota(S):
  ts=lambda i:datetime.fromisoformat(i[:16]+'+00:00').timestamp();W=[i for i,r in S.items() if r['res'] is None and r['game']=='Dota 2' and ts(i)<NOW.timestamp()-6*3600 and re.search(r'player_kills_maps_1_[23]$',i.split('|')[3])]
  if not W:return 0
  M=dota_maps(min(map(ts,W)));K={};n=0
  for i in W:
    _,ev,_,mk,p,pt=i.split('|');r=S[i];need=int(mk[-1])
    if ev not in K:K[ev]=[{nick(q.get('name') or q.get('personaname') or ''):q['kills'] for q in dota(f"/matches/{x['match_id']}")['players']} for x in series(M,r['a'],r['h'],ts(i))[:3]]
    maps=K[ev]
    if not maps:
      if NOW.timestamp()-ts(i)>4*86400:r['res']='none'  # that match never showed up there
      continue
    if len(maps)<need:r['res']='void';continue
    if any(nick(p) not in m for m in maps[:need]):r['res']='name';continue  # he plays there under another name
    r.update(res=int(sum(m[nick(p)] for m in maps[:need])>float(pt)));n+=1
  return n
def grade(S):
  W=[i for i,r in S.items() if r['res'] is None and i[:10]<str(NOW.astimezone(ET).date())]
  if not W:return 0
  D=box();last=D.d.max();by={k:z for k,z in D.groupby('k')};A={};n=0
  def rank(P,s,d,op):  # what defenses had given up before that day, 1 = most
    if (P,s,d) not in A:
      z=D[(D.d<d)&(D.P==P)];t=z.groupby(['op','d'])[s].sum().groupby('op').agg(['mean','size']);t=t[t['size']>=10]['mean'];A[P,s,d]=t.rank(ascending=False,method='first').to_dict() if len(t)>=28 else {}
    return A[P,s,d].get(op)
  for i in W:
    d,_,k,mk,pt=i.split('|');r=S[i];z=by.get(k)
    if d>last:continue
    q=z[z.d==d] if z is not None else []
    if len(q)!=1:r['res']='void';continue  # did not play, or two men share the name
    q=q.iloc[0];s=MK[mk];h=z[(z.d<d)&(z.player_id==q.player_id)][s].tail(10);r.update(res=int(q[s]>float(pt)),P=q.P,rk=rank(q.P,s,d,q.op),h=round(float((h>float(pt)).mean()),2) if len(h)>=8 else None);n+=1
  return n
def report(S,name,MK):
  G=[(i,r) for i,r in S.items() if r['res'] in(0,1)]
  def show(n,Q):
    if len(Q)>=20:print(f"  {n:34}{len(Q):6} lines  books said {100*st.mean(r['f'] for _,r in Q):.1f}  hit {100*st.mean(r['res'] for _,r in Q):.1f}")
  print(name,'graded:',len(G),'lines,',len({i.split('|')[1] for i,_ in G}),'games');P=[(r['f']*r['om']/BE,(1-r['f'])*(r['um'] or 0)/BE) for r in S.values() if r['om']]
  if len(P)>=20:print(f"  Underdog price, {len(P)} lines: overs worth {st.mean(a for a,_ in P):.3f}, unders {st.mean(b for _,b in P if b):.3f}, .96+ either side {sum(max(x)>=.96 for x in P)}")
  show('All overs',G)
  for mk in MK:show(mk[7:].replace('_',' '),[x for x in G if x[0].split('|')[3]==mk])
  T=[x for x in G if x[1].get('rk') and .3<=x[1]['f']<=.7];show('Good matchup (softest 8)',[x for x in T if x[1]['rk']<=8]);show('Tough matchup (toughest 8)',[x for x in T if x[1]['rk']>=25]);T=[x for x in G if .3<=x[1]['f']<=.7];show('Over in 6+ of last 10',[x for x in T if (x[1].get('h') or 0)>=.6]);show('Over in 3 or fewer of 10',[x for x in T if x[1].get('h') is not None and x[1]['h']<=.3])
  show('Best price over (.93+)',[x for x in G if x[1]['om'] and x[1]['f']*x[1]['om']/BE>=.93]);Q=[r for _,r in G if r['um'] and (1-r['f'])*r['um']/BE>=.96]
  if len(Q)>=20:print(f"  {'Best price under (.96+)':34}{len(Q):6} lines  books said {100*st.mean(1-r['f'] for r in Q):.1f}  hit {100*st.mean(1-r['res'] for r in Q):.1f}")
def step(name,f,*a):  # one sport's trouble must not lose the others
  try:print(name,f(*a))
  except Exception as x:print(name,'waits, problem:',type(x).__name__)
def main():
  S=json.loads(unlock(json.load(open(F)))) if os.path.exists(F) else {}
  for k in('nhl','cbb','esports'):S.setdefault(k,{})
  step('Hockey lines now:',player_lines,S['nhl'],'hockey_nhl',MK,short);step('College basketball lines now:',player_lines,S['cbb'],'basketball_ncaab',CB,full,2);step('Esports lines now:',esports,S['esports']);print('Requests left:',LEFT[0])
  step('Hockey newly graded:',grade,S['nhl']);step('College newly graded:',grade_college,S['cbb']);step('Dota newly graded:',grade_dota,S['esports'])
  report(S['nhl'],'Hockey',MK);report(S['cbb'],'College basketball',CB);E=[r for r in S['esports'].values()];print('Esports saved:',len(E),dict(collections.Counter(r['game'] for r in E)),'| Dota results',dict(collections.Counter(str(r['res']) for r in E if r['game']=='Dota 2')))
  os.makedirs(os.path.dirname(F) or '.',exist_ok=True);json.dump(lock(json.dumps(S,separators=(',',':'),default=float).encode()),open(F,'w'))
if __name__=='__main__':main()
