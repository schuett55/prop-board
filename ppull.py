"""Prop Professor, free credits (5,000 once). Documented API only, no word about the app. Counts only in the log.
ppcheck: free lists and the price of a board, 0 credits. ppsample: both Underdog boards (standard and Alt), NFL and NBA apart, twice 2.5 minutes apart, 200 credits at most."""
import os,sys,json,time,urllib.request,urllib.error,collections
from datetime import datetime,timezone
KEY=(os.environ.get('PPROF_KEY') or '').strip();MODE=os.environ.get('MODE') or 'ppcheck';BASE=os.environ.get('PPBASE') or 'https://enterprise.propprofessor.com/v1';OUT=os.environ.get('ALTOUT') or '/tmp/out';GAP=int(os.environ.get('GAP') or 150);CAP={'ppcheck':0,'ppsample':200,'ppladder':40}[MODE];USED=[0];SAVE=[];now=lambda:datetime.now(timezone.utc).isoformat()
def call(path,body=None):
  try:
    with urllib.request.urlopen(urllib.request.Request(BASE+path,data=json.dumps(body).encode() if body else None,headers={'Authorization':'Bearer '+KEY,'Content-Type':'application/json','User-Agent':'python'}),timeout=60) as r:
      d=json.loads(r.read());h={k.lower():v for k,v in r.headers.items()};n=float(h.get('x-credits-last') or 0);USED[0]+=n;print('ok',path,'credits: this call',n,'left',h.get('x-credits-remaining'));SAVE.append(dict(path=path,body=body,asked=now(),data=d));return d
  except urllib.error.HTTPError as e:print('REFUSED',path,e.code);SAVE.append(dict(path=path,refused=e.code,text=e.read().decode('utf8','ignore')[:600]));return None
  except Exception as e:print('FAILED',type(e).__name__);return None
def board(lg,est=False):
  # their usual filters hide low value and big or small prices, so every one is opened wide
  b=dict(fantasyApps=['Underdog','Underdog (Alt)'],leagues=[lg],timing='prematch',minHoursAway=0,maxHoursAway=72,minValue=0,maxValue=999,minComparisons=0,minEV=-100,maxEV=999,minOdds=-100000,maxOdds=100000,userState='tx')
  if est:b['estimate']=True
  return call('/fantasy',b)
def look(lg,d):
  P,A=d.get('picks') or [],d.get('altPicks') or [];S=collections.defaultdict(set);L=collections.defaultdict(set)
  k=lambda r:(str(r.get('participant')),str(r.get('market')),str(r.get('gameId') or r.get('start') or ''))
  for r in P:S[k(r)].add(r.get('line'))
  for r in A:L[k(r)].add(r.get('line'))
  real=sum(len(v-S[q]) for q,v in L.items() if S.get(q));print(lg,'standard picks',len(P),'alt picks',len(A),'| alt bets',len(L),'with 2+ numbers',sum(len(v)>1 for v in L.values()),'with 3+',sum(len(v)>2 for v in L.values()),'| numbers that differ from a known standard one',real,'| with a multiplier',sum((r.get('multiplier') or r.get('additionalData',{}).get('multiplier')) is not None for r in A))
  if A:print(lg,'fields',sorted(A[0]))
def main():
  os.makedirs(OUT,exist_ok=True)
  if not KEY:print('NO KEY SAVED YET. Nothing was asked for.');sys.exit(3)
  os.makedirs(OUT,exist_ok=True)
  if MODE=='ppladder':  # the full price list, where a ladder counts as one market
    B=call('/sportsbooks');names=[b if isinstance(b,str) else b.get('sportsbook') or b.get('name') or b.get('id') for b in (B or {}).get('sportsbooks',[])];ub=[n for n in names if n and 'underdog' in n.lower()];print('their names for Underdog:',ub)
    pass
    for lg,ms in (('NFL',['Player Rushing Yards','Player Receiving Yards','Player Receptions','Player Passing Yards']),('NBA',['Player Points','Player Rebounds','Player Assists','Player Threes'])):
      for b in(dict(league=lg,markets=ms,sportsbooks=ub or ['Underdog','Underdog (Alt)'],timing='prematch',maxCredits=25),):
        d=call('/odds',b)
        for g in (d or {}).get('games',[]):
          L=collections.defaultdict(lambda:collections.defaultdict(set))
          for o in g.get('odds',[]):
            w=' '.join(str(o.get('selection')).split()[:-2]);L[o.get('sportsbook')][w,o.get('market')].add(o.get('line'))
          for bk,v in L.items():print(lg,bk,'bets',len(v),'with 2+ numbers',sum(len(x)>1 for x in v.values()),'with 3+',sum(len(x)>2 for x in v.values()))
          if not g.get('odds'):print(lg,'no Underdog prices came back')
        if d and not d.get('games'):print(lg,'nothing came back')
  elif MODE=='ppcheck':
    for p in('/usage','/leagues'):call(p)
    for lg in('NFL','NBA'):board(lg,True)
  else:
    for i in(0,1):
      if i:time.sleep(GAP)
      for lg in('NFL','NBA'):
        if USED[0]+50>CAP:print('stopping, credit cap');break
        d=board(lg)
        if d:look(lg,d)
  json.dump(SAVE,open(f'{OUT}/pp.json','w'));print('credits used',USED[0])
if __name__=='__main__':main()
