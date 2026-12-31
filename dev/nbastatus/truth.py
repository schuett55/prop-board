import sys,json,collections,glob;sys.path.insert(0,'/tmp');from inj import T,f0
import pandas as pd,unicodedata,re
from zoneinfo import ZoneInfo
from datetime import datetime
ET=ZoneInfo('America/New_York')
f=glob.glob('/tmp/claude-tool-results/*/toolu_019hR1LN*')[0];C=json.load(open(f))['changes'];print(collections.Counter((c['change_type'],c['source'],bool(c['official_report_at'])) for c in C))
b=pd.read_parquet('/tmp/zh/w/cache/nba2027.parquet');print([c for c in b.columns if 'date' in c or 'time' in c or 'play' in c or c=='active' or 'reason' in c]);print(b.game_date.astype(str).max())
if 'game_date_time' in b:print(b.game_date_time.head(2).tolist())
P=collections.defaultdict(list)
for c in C:P[c['player_name']].append(c)
n=0
for k,L in P.items():
  if len({c['change_type'] for c in L})>1 and len(L)>8:
    print(k);[print('   ',f0(T(c['changed_at'])),c['change_type'],c['source'],c['old_status'],'>',c['new_status'],'report',f0(T(c['official_report_at'])) if c['official_report_at'] else None,'espn',f0(T(c['source_updated_at'])) if c['source_updated_at'] else None) for c in sorted(L,key=lambda c:c['changed_at'])];n+=1
    if n>3:break
print('=========')
nk=lambda s:re.sub(r'(jr|sr|ii|iii|iv)$','',re.sub('[^a-z]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()))
b=b[b.season_type.isin([2,3])];b['k']=b.athlete_display_name.map(nk);b['tip']=b.game_date_time.map(lambda t:t.timestamp());b['mn']=pd.to_numeric(b.minutes,errors='coerce').fillna(0)
tips=collections.defaultdict(set);play=set();team_of={}
for r in b.itertuples():
  tips[r.team_display_name].add(r.tip)
  if r.mn>0 and r.did_not_play!=True:play.add((r.k,r.tip))
lo=min(T(c['changed_at']) for c in C)+2*86400
def at(L,t):  # what was on the list at time t: ESPN status and when it changed, league status, publication of the last report seen. "cleared" = he left the list
  e=o=None;et=ot=rp=None
  for c in L:
    x=T(c['changed_at'])
    if x>t:break
    if c['new_status_code']=='cleared':
      if any(z is not c and z['new_status_code'] not in('cleared','available') and abs(T(z['changed_at'])-x)<5 for z in L):continue  # his entry only moved from the league row to the ESPN row
      e=o=None;et=ot=rp=None;continue
    if c['new_status']=='Available' and (c['source']=='nba_official' or any(z['new_status_code']=='cleared' and abs(T(z['changed_at'])-x)<5 for z in L)):e=o=None;et=ot=rp=None;continue  # the feed takes available players off the list
    if c['change_type']=='espn':e=c['new_status'];et=min(x,T(c['source_updated_at']) or x)
    else:o=c['new_status'];ot=x
    if c['official_report_at']:rp=max(rp or 0,T(c['official_report_at']))
  return e,et,o,ot,rp
R=collections.defaultdict(list)
for k,L in P.items():
  L=sorted(L,key=lambda c:c['changed_at']);tm=L[-1]['team'];TT=sorted(tips.get(tm,()))
  for i,t in enumerate(TT):
    if t<lo or i==0:continue
    pv=TT[i-1];done=(nk(k),t) in play
    e,et,o,ot,rp=at(L,t);cur=bool(rp and rp>pv+4.6*3600)
    if cur and o:R['at tip, league (this game) '+o].append(done)
    elif e:R['at tip, no league report seen for this game, ESPN '+e].append(done)
    if cur and o in('Questionable','Probable','Available','Doubtful') and e=='Out':R[f'at tip they disagree: league {o}, ESPN Out, ESPN change '+('AFTER' if et>rp else 'before')+' the report'].append(done)
    for c in L:  # ESPN turns Out before the tip while the league does not say Out
      x=T(c['changed_at'])
      if c['change_type']=='espn' and c['new_status']=='Out' and pv+4.6*3600<x<t:
        e1,et1,o1,ot1,rp1=at(L,x);c1=bool(rp1 and rp1>pv+4.6*3600)
        if o1=='Out' and c1:continue
        later=[T(z['changed_at']) for z in L if z['change_type']=='official' and z['new_status']=='Out' and x<=T(z['changed_at'])<t];R['ESPN turned Out before tip, league said '+(o1 or 'nothing')+(' for this game' if c1 else ' (older game or nothing)')].append((done,round((later[0]-x)/60) if later else None,round((t-x)/60)))
    x=t-7*3600  # the morning: only last game's league report is there
    e,et,o,ot,rp=at(L,x)
    if o=='Out' and rp and rp<=pv+4.6*3600:R[f'7 hours before tip: league Out is from the LAST game, ESPN {e}'].append(done)
for k,v in sorted(R.items()):
  if v and isinstance(v[0],tuple):print(k,'| n',len(v),'played',sum(x[0] for x in v),'| league said Out later',[x[1] for x in v if x[1] is not None][:20],'| min before tip',[x[2] for x in v][:20])
  else:print(k,'| n',len(v),'played',sum(v))
# how the league publishes
rp=sorted({T(c['official_report_at']) for c in C if c['official_report_at']});print('publication minutes past the hour',collections.Counter(int(x%3600/60) for x in rp));d=[round((T(c['changed_at'])-T(c['official_report_at']))/60,1) for c in C if c['change_type']=='official' and c['official_report_at']];s=pd.Series(d);print('league change: published to seen by the feed, min',s.quantile([0,.05,.5,.95,1]).round(1).tolist(),len(s));d=pd.Series([(T(c['changed_at'])-T(c['source_updated_at']))/60 for c in C if c['change_type']=='espn' and c['source_updated_at']]);print('ESPN: changed to seen, min',d.quantile([0,.05,.5,.95,1]).round(1).tolist(),len(d))
