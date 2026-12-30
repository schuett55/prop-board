"""UnderdogAPI.com, free plan (25 credits a month). Counts only in the log. Sends no word about the app, the research or the task: no user_request, no X-User-Request, no rating. If they refuse without one it stops and says so.
check: what the free key may open, 2 credits at most. sample: 4 players a sport with every number, then the same numbers once more, 18 credits at most."""
import os,sys,json,time,urllib.request,urllib.parse,urllib.error
from datetime import datetime,timezone,timedelta
KEY=(os.environ.get('UDAPI_KEY') or '').strip();MODE=os.environ.get('MODE') or 'udcheck';BASE=os.environ.get('UDBASE') or 'https://underdogapi.com/api/v1';OUT=os.environ.get('ALTOUT') or '/tmp/out';GAP=int(os.environ.get('GAP') or 150)
CAP={'udcheck':2,'udsample':18}[MODE];SPENT=0;SAVE=[];now=lambda:datetime.now(timezone.utc);iso=lambda t:t.strftime('%Y-%m-%dT%H:%M:%SZ')
def get(path,cost,**q):
  global SPENT
  if SPENT+cost>CAP:print('stopping, credit cap',CAP);return None
  try:
    with urllib.request.urlopen(urllib.request.Request(BASE+path+('?'+urllib.parse.urlencode(q) if q else ''),headers={'Authorization':'Bearer '+KEY,'User-Agent':'python','Accept':'application/json'}),timeout=40) as r:
      SPENT+=cost;h={k.lower():v for k,v in r.headers.items()};d=json.loads(r.read());print('ok',path.split('/')[1],'rows',len(d.get('data') or []),{k:v for k,v in h.items() if 'credit' in k or 'ratelimit' in k});SAVE.append(dict(path=path,asked=iso(now()),body=d));return d
  except urllib.error.HTTPError as e:
    c=''
    try:
      j=json.loads(e.read());x=j.get('error',j);c=x.get('code') or x.get('type') if isinstance(x,dict) else x
    except Exception:pass
    print('REFUSED',path.split('/')[1],'/'.join(path.split('/')[3:]),e.code,str(c)[:60]);return None
  except Exception as e:print('FAILED',type(e).__name__);return None
def fields(x,p=''):
  return sorted({k for a,v in x.items() for k in ([p+a]+(fields(v,p+a+'.') if isinstance(v,dict) else fields(v[0],p+a+'[].') if isinstance(v,list) and v and isinstance(v[0],dict) else []))})
def alts(i):
  d=get(f'/projections/{i}/alternates',1,limit=100)
  return d and (d.get('data') or [])
def board(s):
  a,b=(now()+timedelta(minutes=5),now()+timedelta(days=3 if s=='NFL' else 1));d=get('/projections',1,sport=s,view='compact',limit=100,start_after=iso(a),start_before=iso(b))
  if not d:return []
  R=d.get('data') or []
  if R:print(s,'fields on a line:',fields(R[0]));print(s,'lines',len(R),'marked as having alternates',sum(bool(r.get('has_alternates')) for r in R))
  return R
def main():
  if not KEY:print('NO KEY SAVED YET. Nothing was asked for.');sys.exit(3)
  os.makedirs(OUT,exist_ok=True)
  if MODE=='udcheck':
    R=board('NBA');c=[r for r in R if r.get('has_alternates')] or R
    if c:
      A=alts(c[0].get('market_id') or c[0].get('id'))
      if A:print('ALTERNATES OPEN on this key. fields:',fields(A[0]));print('numbers on that one bet',len({x.get('line') for x in A}))
      elif A is not None:print('alternates answered but empty')
  else:
    P=[]
    for s in('NFL','NBA'):
      seen=set()
      for r in board(s):
        p=r.get('player');p=p if isinstance(p,str) else (p or {}).get('name') or r.get('player_name')
        if r.get('has_alternates') and p not in seen and len(seen)<4:seen.add(p);P.append(r.get('market_id') or r.get('id'))
    for i in P:alts(i)
    if P:
      time.sleep(GAP)
      for i in P:alts(i)
  json.dump(SAVE,open(f"{OUT}/ud_{now():%m%d_%H%M%S}.json",'w'));print('credits used, by their price list',SPENT)
if __name__=='__main__':main()
