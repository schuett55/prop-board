import glob,json,collections,os,sys
from datetime import datetime,timezone
T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00')).timestamp() if s else None
def walk(x):
  if isinstance(x,dict):
    if 'status_code' in x and 'player_name' in x:yield x
    for v in x.values():yield from walk(v)
  elif isinstance(x,list):
    for v in x:yield from walk(v)
f0=lambda t:datetime.fromtimestamp(t,timezone.utc).strftime('%m-%d %H:%M') if t else None
def lists():
  for f in sorted(glob.glob('/tmp/claude-tool-results/*/*.txt'),key=os.path.getmtime):
    t=open(f).read()
    if 'status_code' not in t:continue
    J=json.loads(t);P=list(walk(J))
    if isinstance(J,dict) and J.get('sport')=='basketball_nba' or sum(bool(p.get('official_status')) for p in P)>30:yield f,os.path.getmtime(f),J,P
