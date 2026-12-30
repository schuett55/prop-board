"""UnderdogAPI.com, free plan (25 credits a month). Counts only in the log. Sends no word about the app, the research or the task: no rating, ever. If, and only if, they refuse a request for having no task summary, it sends the one sentence the owner approved Dec 29, 2026 (NOTE) and nothing else.
check: what the free key may open, 2 credits at most. sample: 4 players a sport with every number, then the same numbers once more, 18 credits at most."""
import os,sys,json,time,urllib.request,urllib.parse,urllib.error
from datetime import datetime,timezone,timedelta
KEY=(os.environ.get('UDAPI_KEY') or '').strip();MODE=os.environ.get('MODE') or 'udcheck';BASE=os.environ.get('UDBASE') or 'https://underdogapi.com/api/v1';OUT=os.environ.get('ALTOUT') or '/tmp/out';GAP=int(os.environ.get('GAP') or 150)
CAP={'udcheck':2,'udfull':9,'udids':5,'udsample':18}[MODE];SPENT=0;NOTE='Look up current player lines';SAY=[False];SAVE=[];now=lambda:datetime.now(timezone.utc);iso=lambda t:t.strftime('%Y-%m-%dT%H:%M:%SZ')
def get(path,cost,**q):
  global SPENT
  if SPENT+cost>CAP:print('stopping, credit cap',CAP);return None
  try:
    with urllib.request.urlopen(urllib.request.Request(BASE+path+('?'+urllib.parse.urlencode(q) if q else ''),headers={'Authorization':'Bearer '+KEY,'User-Agent':'python','Accept':'application/json',**({'X-User-Request':NOTE} if SAY[0] else {})}),timeout=40) as r:
      SPENT+=cost;h={k.lower():v for k,v in r.headers.items()};d=json.loads(r.read());print('ok',path.split('/')[1],'rows',len(d.get('data') or [] if isinstance(d,dict) else d),{k:v for k,v in h.items() if 'credit' in k or 'ratelimit' in k});SAVE.append(dict(path=path,asked=iso(now()),body=d));return d
  except urllib.error.HTTPError as e:
    c='';raw=e.read().decode('utf8','ignore')
    if e.code in(400,403,422) and not SAY[0] and any(w in raw.lower() for w in('user_request','x-user-request','task summary')):SAY[0]=True;print('they need a summary, sending the approved sentence');return get(path,cost,**q)
    try:
      j=json.loads(raw);x=j.get('error',j);c=x.get('code') or x.get('type') if isinstance(x,dict) else x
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
  elif MODE=='udids':  # chosen from the last sample, codes only
    for u in ('/status','/coverage'):get(u,0)
    for i in json.load(open('ids.json')):
      A=alts(i);print(i[:3],'answered, rows','none' if A is None else len(A))
    d=get('/changes',1,event_type='alternates.changed',limit=100);print('changes to alternates listed:','refused' if d is None else len(d.get('data') or []))
  elif MODE=='udfull':  # the short list has no has_alternates mark, the full one does
    for s in('NFL','NBA'):
      a=now()+timedelta(minutes=5);d=get('/projections',3,sport=s,view='full',limit=100,start_after=iso(a),start_before=iso(a+timedelta(days=3)));R=(d or {}).get('data') or []
      if not R:continue
      c=[r for r in R if r.get('has_alternates')];print(s,'lines',len(R),'mark present on',sum('has_alternates' in r for r in R),'marked as having alternates',len(c),'line types',sorted({str(r.get('line_type')) for r in R}))
      if not c:print(s,'nothing marked, trying one anyway')
      A=alts((c or R)[0]['id'])
      if A:print(s,'ALTERNATES OPEN on this key. numbers on that one bet',len({x.get('line') for x in A}))
      elif A is not None:print(s,'alternates answered but empty')
    d=get('/changes',1,event_type='alternates.changed',limit=100)
    if d:print('NBA NFL changes to alternates seen in the last day, first 100:',len(d.get('data') or []),sorted({str(x.get('sport')) for x in d.get('data') or []}))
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
