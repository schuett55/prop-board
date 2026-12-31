"""Saves made-up looks through GitHub's real door, to the throwaway branch quotes-test. No PropLine, nothing real."""
import os,json,time
os.environ.update(INJ_LOG='on',QUOTE_LOG='on',QUOTE_BRANCH='quotes-test',INJ_PUB='LOhBvJISjfOWuC/z+akOzaR7lbH7fg1KpchwKdJCelk=');import quotelog as Q
from datetime import datetime,timezone
t=time.time();z=lambda x:datetime.fromtimestamp(x,timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
O=[dict(id=1,commence_time=z(t+3000),away_team='A',home_team='B',bookmakers=[dict(key='bookone',markets=[dict(key='player_receptions',line_type='main',last_update=z(t-9),outcomes=[dict(name=s,price=-110,point=4.5,description='Made Up',player_id='nfl:1',player_team='AAA',last_seen_at=z(t-9),last_change_at=z(t-99)) for s in('Over','Under')])])])]
for _ in range(3):Q.saw(O,t);Q.T['job'].join(60)
n=dict(Q.N);Q.done();ok=n['saved']==3 and Q.N['errors']==0 and not Q.WAIT
o=dict(file=f'again-{Q.injlog.RUN}.json',kind='t');x=dict(o=o,b=Q.injlog.shut(o),no=0)
for what,q,want in(('a new file',x,True),('the same file again',x,True),('another file under that name',dict(o=o,b=Q.injlog.shut(o),no=0),False)):
  try:Q.put(q);r=True
  except Exception:r=False
  ok&=r==want;print(what,'| counted as saved',r,'| should be',want)
print('REAL SAVE CHECK','PASS' if ok else 'FAIL',Q.N)
