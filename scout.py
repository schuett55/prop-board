"""Behind the scenes test for sports we do not show yet. Saves hockey and esports lines a few times a day, grades the hockey ones, and prints totals only (never names, picks or odds: the log is public).
Everything is locked with the passcode in the "research" branch. Nothing here reaches the app."""
import os,re,sys,json,collections,statistics as st,unicodedata,io,urllib.request
from datetime import datetime,timezone,timedelta
from zoneinfo import ZoneInfo
from common import lock,unlock,api,LEFT,BOOKS
import pandas as pd
F=os.environ.get('SCOUT_STATE','research/research.json');ET=ZoneInfo('America/New_York');NOW=datetime.now(timezone.utc);BE=.5373
MK={'player_shots_on_goal':'shots_on_goal','player_points':'points','player_assists':'assists','player_blocked_shots':'blocked_shots','player_hits':'hits'}
ESP='player_kills_maps_1_2,player_headshots_maps_1_2,player_kills_maps_1_3,player_headshots_maps_1_3,player_kills,player_headshots'
SD='https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nhl_player_boxscores/player_box_%d.parquet'
norm=lambda s:re.sub('[^a-z ]','',unicodedata.normalize('NFD',s.lower())).strip()
def short(n):  # the stats file writes B. Tkachuk
  w=[x for x in norm(n).split() if x not in('jr','sr','ii','iii')];return f'{w[0][0]} {w[-1]}' if w else ''
imp=lambda a:100/(a+100) if a>0 else -a/(-a+100)
def games(sport,**q):  # one request brings every game
  R=api(f'/sports/{sport}/odds',**q) or [];return [(g,datetime.fromisoformat(g['commence_time'].replace('Z','+00:00'))) for g in R if NOW<datetime.fromisoformat(g['commence_time'].replace('Z','+00:00'))<NOW+timedelta(hours=36)]
def hockey(S):
  n=0
  for g,t in games('hockey_nhl',markets=','.join(MK),bookmakers=BOOKS):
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
      if len(v)<3 or k[2]%1==0:continue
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
def report(S):
  G=[(i,r) for i,r in S.items() if r['res'] in(0,1)]
  def show(n,Q):
    if len(Q)>=20:print(f"  {n:34}{len(Q):6} lines  books said {100*st.mean(r['f'] for _,r in Q):.1f}  hit {100*st.mean(r['res'] for _,r in Q):.1f}")
  print('Hockey graded:',len(G),'lines,',len({i.split('|')[1] for i,_ in G}),'games');show('All overs',G)
  for mk in MK:show(mk[7:].replace('_',' '),[x for x in G if x[0].split('|')[3]==mk])
  T=[x for x in G if x[1].get('rk') and .3<=x[1]['f']<=.7];show('Good matchup (softest 8)',[x for x in T if x[1]['rk']<=8]);show('Tough matchup (toughest 8)',[x for x in T if x[1]['rk']>=25]);show('Over in 6+ of last 10',[x for x in T if (x[1].get('h') or 0)>=.6]);show('Over in 3 or fewer of 10',[x for x in T if x[1].get('h') is not None and x[1]['h']<=.3])
  show('Best price over (.93+)',[x for x in G if x[1]['om'] and x[1]['f']*x[1]['om']/BE>=.93]);Q=[r for _,r in G if r['um'] and (1-r['f'])*r['um']/BE>=.96]
  if len(Q)>=20:print(f"  {'Best price under (.96+)':34}{len(Q):6} lines  books said {100*st.mean(1-r['f'] for r in Q):.1f}  hit {100*st.mean(1-r['res'] for r in Q):.1f}")
def main():
  S=json.loads(unlock(json.load(open(F)))) if os.path.exists(F) else dict(nhl={},esports={})
  a=hockey(S['nhl']);left=LEFT[0];e=esports(S['esports'])
  print('Hockey lines now:',a,'| esports lines now:',e,'| esports saved so far:',len(S['esports']),dict(collections.Counter(r['game'] for r in S['esports'].values())));print('Requests left after hockey:',left,', after esports:',LEFT[0])
  try:print('Hockey newly graded:',grade(S['nhl']))
  except Exception as x:print('Grading waits, stats file problem:',type(x).__name__)
  report(S['nhl']);os.makedirs(os.path.dirname(F) or '.',exist_ok=True);json.dump(lock(json.dumps(S,separators=(',',':'),default=float).encode()),open(F,'w'))
if __name__=='__main__':main()
