"""Made up players, locked with the key news.yml really hands over, on the test branch. Only the private project can open them."""
import os,sys,re,time,datetime as dt
os.environ['INJ_PUB']=re.findall(r'^ +INJ_PUB: (\S+)',open('.github/workflows/news.yml').read(),8)[0];sys.path.insert(0,os.getcwd());os.environ['GITHUB_RUN_ATTEMPT']='9'
import injlog as J
assert J.ON and J.BRANCH=='injuries-test';now=time.time();iso=lambda t:dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
B=dict(at=iso(now-60),sports={s:dict(games=[dict(k='UTA@PHX',n='Jazz at Suns',t=iso(now+7200))]) for s in('nba','nfl')})
J.saw('nba',dict(players=[dict(player_name='Test Person',team='Utah Jazz',status='Out',status_source='espn',status_since=iso(now-9000),source_updated_at=iso(now-9000))]),now);J.keep(dict(rel={}),B,now);J.T['job'].join();J.done(time.time());print('WIRED run',J.RUN)
