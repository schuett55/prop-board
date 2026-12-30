"""python compare.py sample.json screens.csv out.csv. screens.csv, typed from his screenshots: player,stat,side,line,mult,open,shot (ISO time). Pass marks are in README.md. Writes only the choices that are on his screens."""
import sys,json,csv,collections,statistics as st,re,unicodedata
from datetime import datetime
key=lambda s:re.sub(r'[^a-z]','',re.sub(r'\b(jr|sr|ii|iii|iv)\b\.?','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()))
T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'))
def run(sample,screens,out):
  J=json.load(open(sample));U={};B=collections.defaultdict(dict);asked=T(J['asked'])
  for b in J['data'].get('bookmakers',[]):
    for m in b['markets']:
      by=collections.defaultdict(dict)
      for o in m['outcomes']:
        k=(key(o.get('description') or ''),m['key'].replace('_alternate','').replace('player_',''),float(o['point']) if o.get('point') is not None else None);by[k][o['name'].lower()]=o['price']
        if b['key']=='underdog':U[k+(o['name'].lower(),)]=(o.get('multiplier'),o['price'],m.get('last_update'),m['key'].endswith('_alternate'))
      if b['key']!='underdog':
        for k,v in by.items():
          if 'over' in v and 'under' in v:a,c=1/v['over'],1/v['under'];B[k][b['key']]=a/(a+c)
  R=[]
  for r in csv.DictReader(open(screens)):
    k=(key(r['player']),r['stat'],float(r['line']));s={'higher':'over','lower':'under'}.get(r['side'],r['side']);u=U.get(k+(s,));op=r['open'].strip().lower() in('1','yes','true');f=B.get(k);p=None
    if f and len(f)>=3:p=st.median(f.values());p=p if s=='over' else 1-p
    R.append(dict(player=r['player'],stat=r['stat'],side=s,line=r['line'],screen_open=op,screen_mult=float(r['mult']) if r['mult'] else None,found=bool(u),feed_mult=u and u[0],alternate=u and u[3],age_s=round((asked-T(u[2])).total_seconds()) if u and u[2] else None,shot_gap_s=round(abs((asked-T(r['shot'])).total_seconds())),books=len(f or ()),book_chance=p and round(p,4)))
  if not R:sys.exit('no screens')
  O=[r for r in R if r['screen_open']];F=[r for r in O if r['found']];M=[r for r in F if r['screen_mult'] is not None];ok=[r for r in M if r['feed_mult'] is not None and abs(r['feed_mult']-r['screen_mult'])<=.0201];bad=[r for r in R if not r['screen_open'] and r['found']];A=[r['age_s'] for r in F if r['age_s'] is not None]
  N=collections.defaultdict(set);[N[r['player'],r['stat']].add(r['line']) for r in O];PL={p for (p,_),v in N.items() if len(v)>=3};late=[r for r in R if r['shot_gap_s']>180]
  res=dict(enough=len(O)>=40 and len(PL)>=4,there=bool(O) and len(F)/len(O)>=.95,multipliers=bool(M) and len(ok)/len(M)>=.95,closed=not bad,fresh=len(A)==len(F)>0 and max(A)<=300,in_time=not late)
  print(f"{J['sport']}: open choices on screen {len(O)}, players with 3+ numbers {len(PL)}, found {len(F)}, multipliers within .02 {len(ok)} of {len(M)}, closed on screen but in feed {len(bad)}, oldest stamp {max(A) if A else 'none'} s, screens over 3 minutes off {len(late)}")
  for k,v in res.items():print('  ',k,'PASS' if v else 'no')
  v='PASS' if all(res.values()) else 'TOO FEW' if not res['enough'] else 'NOT A FAIR TEST, screens too far from the pull' if late else 'FAIL';print('RESULT',v)
  g=open(out,'w',newline='');w=csv.DictWriter(g,R[0].keys());w.writeheader();w.writerows(R);g.close();return v
if __name__=='__main__':run(*sys.argv[1:4])
