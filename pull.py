"""One game from The Odds API, Underdog and nine books, main and alternate numbers. Prints counts only, never names, prices or the key."""
import os,sys,json,time,urllib.request,urllib.parse,urllib.error,collections
from compare import kinds,flat
from datetime import datetime,timezone,timedelta
KEY=(os.environ.get('ODDSAPI_KEY') or '').strip();MODE=os.environ.get('MODE') or 'check';TIMES=int(os.environ.get('TIMES') or 1);GAP=int(os.environ.get('GAP') or 150);BASE=os.environ.get('ALTBASE') or 'https://api.the-odds-api.com/v4';OUT=os.environ.get('ALTOUT') or '/tmp/out'
SP={'nfl':('americanfootball_nfl',['pass_yds','rush_yds','reception_yds','receptions']),'nba':('basketball_nba',['points','rebounds','assists','threes','points_rebounds_assists'])}
BK='underdog,fanduel,draftkings,betmgm,williamhill_us,fanatics,betrivers,betonlineag,bovada,pinnacle'  # ten names cost the same as one
FLOOR=100;now=lambda:datetime.now(timezone.utc);LEFT=[None]
def get(path,**q):
  q['apiKey']=KEY
  try:
    with urllib.request.urlopen(urllib.request.Request(BASE+path+'?'+urllib.parse.urlencode(q),headers={'User-Agent':'research'}),timeout=40) as r:
      h=r.headers;LEFT[0]=int(float(h.get('x-requests-remaining') or 0));print('credits: this call',h.get('x-requests-last'),'left',LEFT[0]);return json.loads(r.read())
  except urllib.error.HTTPError as e:
    c=''
    try:c=json.loads(e.read()).get('error_code','')
    except Exception:pass
    print('ANSWER',e.code,str(c)[:40]);sys.exit(1)
  except Exception as e:print('FAILED',type(e).__name__);sys.exit(1)
def main():
  if not KEY:print('NO KEY SAVED YET. Nothing was asked for.');sys.exit(3)
  os.makedirs(OUT,exist_ok=True);todo=[MODE] if MODE in SP else list(SP) if MODE in('both','check') else sys.exit('mode?')
  E1={}
  for s in todo:
    k,M=SP[s];E=sorted((e for e in get(f'/sports/{k}/events') if datetime.fromisoformat(e['commence_time'].replace('Z','+00:00'))>now()+timedelta(minutes=5)),key=lambda e:e['commence_time']);print(s,'games ahead',len(E))
    if MODE=='check' or not E:continue
    E1[s]=E[0]
  for i in range(TIMES if MODE!='check' else 0):
    if i:time.sleep(GAP)
    for s,e in E1.items():one(s,e)
def one(s,e):
    if LEFT[0] is not None and LEFT[0]<FLOOR:print('stopping, under',FLOOR,'credits');return
    k,M=SP[s]
    t=now();d=get(f"/sports/{k}/events/{e['id']}/odds",bookmakers=BK,markets=','.join(f'player_{m}{a}' for m in M for a in('','_alternate')),oddsFormat='decimal',includeMultipliers='true',includeSids='true')
    json.dump(dict(asked=t.isoformat(),got=now().isoformat(),sport=s,data=d),open(f"{OUT}/{s}_{t:%m%d_%H%M%S}.json",'w'))
    n=collections.Counter();mu=0;L=collections.defaultdict(set);age=[]
    for b in d.get('bookmakers',[]):
      for m in b['markets']:
        n[b['key'],m['key'].endswith('_alternate')]+=len(m['outcomes'])
        if b['key']=='underdog':
          if m.get('last_update'):age.append((t-datetime.fromisoformat(m['last_update'].replace('Z','+00:00'))).total_seconds())
          for o in m['outcomes']:mu+=o.get('multiplier') is not None;L[o.get('description'),m['key'].replace('_alternate','')].add(o.get('point'))
    print(s,'books',len(d.get('bookmakers',[])),'| Underdog main',n['underdog',False],'alternate',n['underdog',True],'with a multiplier',mu,'| player bets',len(L),'with 3+ numbers',sum(len(v)>2 for v in L.values()),'| oldest stamp, seconds',round(max(age)) if age else 'none')
    c=collections.Counter(kinds([r[:6] for r in flat(d)]).values());print('   numbers by what they really are:',dict(c))
if __name__=='__main__':main()
