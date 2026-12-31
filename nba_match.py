"""PropLine's NBA box scores against what the app already graded, 10 finished games. Read only, counts only, nothing saved. His yes, Dec 31, 2026: about 20 requests in all.
Two were used to learn the layout, so this may use 18: 10 box scores and 8 games of plays. The cap counts every try, also failed ones."""
import collections,csv,io,json,re,subprocess,unicodedata,urllib.request,zipfile
from datetime import datetime
from zoneinfo import ZoneInfo
import common
from common import api,unlock,LEFT
real_=urllib.request.urlopen;USED=[0];CAP=18
def capped(*a,**k):
  if USED[0]>=CAP:raise SystemExit('STOPPED at the request cap')
  USED[0]+=1;return real_(*a,**k)
common.urllib.request.urlopen=capped
def key(x):
  x=re.sub(r' \([A-Z]+\)$','',x or '');x=unicodedata.normalize('NFKD',x).encode('ascii','ignore').decode().lower()
  return re.sub('[^a-z]','',re.sub(r' (jr|sr|ii|iii|iv|v)\.?$','',x))
SAME={'GSW':'GS','NYK':'NY','SAS':'SA','NOP':'NO','UTA':'UTAH','WAS':'WSH'};ab=lambda t:SAME.get(t,t)
z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(subprocess.run(['git','show','FETCH_HEAD:history.json'],check=True,capture_output=True).stdout))))
G=collections.defaultdict(dict);clash=0
for n in z.namelist():
  if not re.fullmatch(r'log/lines-.*\.csv',n):continue
  for r in csv.DictReader(io.StringIO(z.read(n).decode())):
    if r['sport']!='nba' or r['res']=='' or not r['market'].startswith('player_'):continue
    k=(r['pid'],r['market']);clash+=k in G[r['date']] and G[r['date']][k][0]!=r['res'];G[r['date']][k]=(r['res'],r['team'],r.get('gv',''))
I=json.load(open('nbaids.json'));ET=ZoneInfo('America/New_York');W=[]
for i,t in I:
  d=str(datetime.fromisoformat(t.replace('Z','+00:00')).astimezone(ET).date())
  if d in G:W.append((d,i))
W.sort();W=[W[round(j*(len(W)-1)/9)] for j in range(10)] if len(W)>=10 else W
print('graded NBA days',len(G),'| same bet graded two ways',clash,'| games picked',len(W),'on',len({d for d,_ in W}),'days')
C=collections.Counter();M=collections.defaultdict(collections.Counter);OT=0;P=collections.Counter()
for j,(d,i) in enumerate(W):
  s=api(f'/sports/basketball_nba/events/{i}/stats',ok404=True)
  if not s or s.get('status')!='final':C['games with no final box score']+=1;continue
  S=collections.defaultdict(dict);T=set();ID={}
  for x in s['stats']:
    if not x.get('player_id') or not x.get('team_abbr'):continue
    S[key(x['player_name'])][x['stat_type']]=x['stat_value'];T.add(ab(x['team_abbr']));ID[x['player_id']]=key(x['player_name'])
  C['games']+=1;C['players']+=len(ID);C['two players, one name']+=len(ID)-len(S);OT+=any(x['stat_type']=='overtime_periods' and x['stat_value'] for x in s['stats'])
  for t,h in(('home','home_score'),('away','away_score')):pass
  C['games where player points add up to the score']+=sum(v.get('points') or 0 for v in S.values())==s['home_score']+s['away_score']
  hit=0
  for (p,m),(res,tm,gv) in G[d].items():
    if ab(tm) not in T:continue
    hit+=1;b,_,q=m.partition('@');st=b[7:];st=f'period_{q}:{st}' if q else st;v=S.get(p);kind=('quarter or half ' if q else 'full game ')+b[7:]
    on=bool(v) and (v.get('minutes') or 0)>0
    if res=='void':M[kind]['void both' if not on else 'VOID HERE, PLAYED THERE']+=1;continue
    if not v:M[kind]['PLAYER NOT THERE']+=1;continue
    if st not in v:M[kind]['ZERO HERE, NO ROW THERE' if float(res)==0 else 'NUMBER MISSING THERE']+=1;continue
    M[kind]['same' if float(v[st])==float(res) else 'DIFFERENT']+=1
  C['graded bets looked at']+=hit;C['games with no graded bets']+=not hit
  if j>=8:continue
  p=api(f'/sports/basketball_nba/events/{i}/plays',ok404=True)
  if not p or not p.get('final'):P['games without final plays']+=1;continue
  P['games']+=1;V=collections.Counter();F=collections.Counter()
  for x in p['plays']:
    a=x.get('player_id');q=x['period'];add=lambda who,st,n:[V.update({(ID.get(who),w,st):n}) for w in ['']+(['q1'] if q==1 else [])+(['h1'] if q<=2 else [])]
    if x['type'] in('2pt','3pt','freethrow') and x.get('shot_result')=='made':
      add(a,'points',x['points']);x.get('assist_player_id') and add(x['assist_player_id'],'assists',1)
    if x['type']=='rebound' and a:add(a,'rebounds',1)
    if x['type']=='foul' and a:F[ID.get(a)]+=x.get('sub_type')!='technical'
  for n,v in S.items():
    if not (v.get('minutes') or 0)>0:continue
    P['players']+=1;P['fouls same']+=F[n]==(v.get('personal_fouls') or 0)
    for st in('points','rebounds','assists'):
      for w in('','q1','h1'):
        y=v.get(f'period_{w}:{st}' if w else st);P[('period ' if w else 'full ')+('no row' if y is None else 'same' if y==V[n,w,st] else 'DIFFERENT')]+=1
  e=[x for x in p['plays'] if x['type']=='game' and x.get('sub_type')=='end'];P['games with an end time']+=bool(e and e[-1].get('wall_time'))
print('BOX',dict(C),'| overtime games',OT)
A=collections.Counter()
for k in sorted(M):print('BETS',k,dict(M[k]));A.update({('Q ' if k[0]=='q' else 'F ')+a:n for a,n in M[k].items()})
print('ALL BETS',dict(A));print('PLAYS',dict(P));print('requests this run',USED[0],'| left today',LEFT[0])
