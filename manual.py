"""MANUAL IMPORT, research only. His Underdog screens + the sportsbooks' own numbers. Never touches the app.
screens.csv: sport,player,stat,side,line,x,main,open,shot,default   (x = the price on his player page, which can be LOWER than what a slip pays; stat = points, rebounds, assists, threes, points_rebounds_assists, pass_yds, rush_yds, reception_yds, receptions)
THREE DIFFERENT LINES, never mix them: main = Underdog's own 1x line as the feeds list it (Henry 47.5 on Dec 29, four feeds agree). default = the number the app opens on (49.5 in his recording). book line = where the sportsbooks' own main number sits. An alternate is any number that is not main.
Rules, set Dec 29, 2026 before any of the new screens: chance = middle of 3+ different sportsbooks that post BOTH sides of that exact number, no moving, no one sided prices. Our guess of Underdog's price = .93 / chance, FROZEN. First outside check (ChatGPT, his 9:12 PM recordings, not yet redone here): too high on 53 of 60 sides, 17 within .02. Do not refit it on those same numbers and call it tested. Judge the guess at 60+ alternates per sport: middle miss .05 or less and 80%+ within .10. Worth = chance x its price. EXPERIMENTAL, nothing here is a proven chance."""
import json,csv,collections,itertools,math,statistics as st,sys
from datetime import datetime
from compare import key
GR={'elabet':'bet99','sevenbet':'bet99','sportzino':'bet99','lowvig':'betonlineag','jazzsports':'heritage','ballybet':'betrivers','unibet':'betrivers','unibet_ro':'betrivers','betparx':'betrivers','courtside':'draftkings'}
NOT={'prizepicks','underdog','underdog_predict','sleeper','dabble','parlayplay','pick6','betr','kalshi','polymarket','polymarket_us','smarkets','matchbook'}
ip=lambda a:100/(a+100) if a>0 else -a/(-a+100)
def books(f):
  d=json.load(open(f));B=collections.defaultdict(dict);UM={};TX={};DUP=[]
  for b in d['bookmakers']:
    for m in b['markets']:
      if m.get('suspended_at') or m.get('period') or not m['key'].startswith('player_'):continue
      by=collections.defaultdict(dict)
      for o in m['outcomes']:
        p=o.get('description') or m.get('description');pt=o.get('point')
        if p and pt is not None and o.get('price'):by[p,pt].setdefault(o['name'].lower(),o['price'])
      for (p,pt),v in by.items():
        k=(key(p),m['key'][7:]);TX.setdefault(key(p),p)
        if b['key']=='underdog':UM[k]=pt
        if b['key'] in NOT or pt%1==0 or not('over' in v and 'under' in v):continue
        a,c=ip(v['over']),ip(v['under'])
        if 1<=a+c<=1.2:B[k+(pt,)].setdefault(GR.get(b['key'],b['key']),a/(a+c))
  return dict(game=d['away_team']+' at '+d['home_team'],start=d['commence_time'],B=B,main=UM,names=TX)
def chance(G,p,s,line,side):
  h=G['B'].get((key(p),s,float(line)),{})
  if len(h)<3:return None,len(h)
  q=st.median(h.values());return (q if side=='over' else 1-q),len(h)
SIDE={'higher':'over','lower':'under','over':'over','under':'under'}
def load(f):
  R=[];bad=[]
  for i,r in enumerate(csv.DictReader(open(f)),2):
    try:
      r=dict(r,side=SIDE[r['side'].strip().lower()],line=float(r['line']),x=float(r['x'].lower().strip('x ')),main=r['main'].strip().lower() in('1','y','yes'),open=r['open'].strip().lower() in('1','y','yes'),default=(r.get('default') or '').strip().lower() in('1','y','yes'));assert 1.01<=r['x']<=60;R.append(r)
    except Exception:bad.append(i)
  # a slip of the eye shows up here: the easier an over gets, the less it may pay
  odd=[]
  G=collections.defaultdict(list);[G[r['player'],r['stat'],r['side']].append((r['line'],r['x'])) for r in R]
  for k,v in G.items():
    v.sort();x=[b for _,b in v];x=x if k[2]=='over' else x[::-1]
    if any(b<a for a,b in zip(x,x[1:])) or len({a for a,_ in v})<len(v):odd.append(k)
  return R,bad,odd
def judge(R,Gs):
  o=[]
  for r in R:
    g=next((g for g in Gs if (key(r['player']),r['stat']) in {k[:2] for k in g['B']}),None);c,n=chance(g,r['player'],r['stat'],r['line'],r['side']) if g else (None,0)
    o.append(dict(r,game=g['game'] if g else '',books=n,chance=c,guess=round(.93/c,2) if c else None,worth=round(c*r['x'],3) if c else None))
  return o
def report(o):
  for sp in sorted({r['sport'] for r in o}):
    a=[r for r in o if r['sport']==sp and r['chance'] and not r['main']];m=[r for r in o if r['sport']==sp and r['chance'] and r['main']]
    if not a:print(sp,'no alternates with 3+ books');continue
    e=[abs(r['guess']-r['x']) for r in a];print(f"{sp}: {len(a)} alternates with 3+ books, our price guess misses by {st.median(e):.2f} in the middle, {100*st.mean(x<=.1 for x in e):.0f}% within .10, leaning {st.mean(r['guess']-r['x'] for r in a):+.2f}; worth alternates {st.mean(r['worth'] for r in a):.2f}"+(f", standard {st.mean(r['worth'] for r in m):.2f} ({len(m)})" if m else ''),'| VERDICT','too few' if len(a)<60 else 'GOOD ENOUGH' if st.median(e)<=.05 and st.mean(x<=.1 for x in e)>=.8 else 'NOT GOOD ENOUGH')
def slips(o,z,lo,top=5):
  """different games only, one pick a player, every pick likely enough. Payout = the picks' x multiplied"""
  C=sorted((r for r in o if r['chance'] and r['open'] and r['chance']>=lo),key=lambda r:-r['worth'])[:24];S=[]
  for c in itertools.combinations(C,z):
    if len({r['game'] for r in c})<z:continue
    p=math.prod(r['chance'] for r in c);x=math.prod(r['x'] for r in c);S.append((p*x,p,x,c))
  return sorted(S,key=lambda s:-s[0])[:top]
if __name__=='__main__':
  R,bad,odd=load(sys.argv[1]);Gs=[books(f) for f in sys.argv[2:]];o=judge(R,Gs);print('read',len(R),'lines I could not read',bad,'look again at',odd);report(o)
