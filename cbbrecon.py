"""College basketball feed look (his ask, Dec 29, 2026): 3+ two sided sportsbooks on player bets? Counts only."""
import json,random,collections,itertools,statistics as st
from datetime import datetime,timezone
from common import api,LEFT,BOOKS
OUR=set(BOOKS.split(','))-{'underdog'};DFS={'underdog','prizepicks','dabble','parlayplay','pick6','sleeper','dst_propbuilder','rebet','betr','boom','chalkboard'}
MK=['player_points','player_rebounds','player_assists','player_threes','player_points_rebounds_assists','player_points_rebounds','player_points_assists','player_rebounds_assists','player_steals','player_blocks','player_turnovers','player_blocks_steals']
imp=lambda a:100/(a+100) if a>0 else -a/(100-a);nm=lambda s:(s or '').split(' (')[0].lower().replace('.','').replace("'",'').replace(' jr','').strip()
def read(d,start=None):
  B=collections.defaultdict(lambda:collections.defaultdict(dict));U=collections.defaultdict(dict)
  for b in d.get('bookmakers') or []:
    for m in b['markets']:
      if m['key'] not in MK or m.get('period') or m.get('suspended_at'):continue
      for o in m['outcomes']:
        if o.get('name') not in('Over','Under') or o.get('point') is None or o.get('price') is None:continue
        k=(str(d.get('id')),nm(o.get('description')),m['key'],float(o['point']))
        if b['key']=='underdog':U[k][o['name'][0]]=o.get('payout_multiplier') or o['price']
        elif b['key'] not in DFS:B[k][b['key']][o['name'][0]]=o['price']
  F={k:{b:imp(x['O'])/(imp(x['O'])+imp(x['U'])) for b,x in v.items() if len(x)==2 and imp(x['O'])+imp(x['U'])<1.25} for k,v in B.items()};one=collections.Counter(b for v in B.values() for b,x in v.items() if len(x)==1);return F,U,one
def tell(n,D):
  F,U,one={}, {},collections.Counter()
  for d in D:a,b,c=read(d);F.update(a);U.update(b);one+=c
  F={k:v for k,v in F.items() if v}
  if not F and not U:print(f'LKN {n}: games {len(D)}, no player bets');return F
  pl=lambda q:len({k[:2] for k in q});same=[k for k in F if len(F[k])>=3];L=[k for k in U if k in F];OC=lambda k:set(F[k])&OUR
  g=lambda q:len({k[0] for k in q})
  print(f"LKN {n}: games {len(D)}, with any two sided sportsbook {g(F)}, with Underdog {g(U)}")
  print(f"LKN   lines with 3+ books on one number {len(same)} ({pl(same)} players, {g(same)} games) | Underdog lines {len(U)}, on a number 1+ books have {len(L)}, 2+ {sum(len(F[k])>=2 for k in L)}, 3+ {sum(len(F[k])>=3 for k in L)}, 5+ {sum(len(F[k])>=5 for k in L)} | only the 11 books the app uses now: 3+ {sum(len(OC(k))>=3 for k in L)}, 2 {sum(len(OC(k))==2 for k in L)}")
  c=collections.Counter(b for v in F.values() for b in v);print('LKN   two sided lines by book',dict(c.most_common()),'one side only',dict(one.most_common(6)))
  m=collections.Counter(k[2][7:] for k in L if len(F[k])>=3);print('LKN   Underdog lines with 3+ by bet',dict(m))
  P=collections.defaultdict(list)
  for v in F.values():
    for a,b in itertools.combinations(sorted(v),2):P[a,b].append(abs(v[a]-v[b]))
  print('LKN   look like copies (same chance within .2 points on 80%+):',[(a,b,len(v),round(100*st.mean(x<.002 for x in v))) for (a,b),v in P.items() if len(v)>=20 and st.mean(x<.002 for x in v)>=.8]);print('LKN   typical gap between pairs, points:',{f'{a}/{b}':round(100*st.mean(v),1) for (a,b),v in sorted(P.items(),key=lambda z:-len(z[1]))[:14]})
  w=[(f*U[k]['O'] if s=='O' else f*U[k]['U'])/.5373 for k in L if len(F[k])>=3 for s in 'OU' if isinstance(U[k].get(s),float) and 0<U[k][s]<4 for f in [st.median(F[k].values()) if s=='O' else 1-st.median(F[k].values())]]
  wu=[(1-st.median(F[k].values()))*U[k]['U']/.5373 for k in L if len(F[k])>=3 and isinstance(U[k].get('U'),(int,float)) and 0<U[k]['U']<4]
  if wu:print('LKN   unders with 3+ books and an Underdog price',len(wu),'worth .97+',sum(x>=.97 for x in wu),'1.00+',sum(x>=1 for x in wu),'middle',round(st.median(wu),3))
  return F
def main():
  now=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M')
  R=[g for g in api('/sports/basketball_ncaab/odds',ok404=True,markets=','.join(MK)) or [] if g['commence_time']>now];tell('NOW, all college games in the feed',R)
  by=collections.Counter(g['commence_time'][:10] for g in R if any(m['key'] in MK for b in g['bookmakers'] for m in b['markets']));print('LKN games with player bets by UTC day',dict(sorted(by.items())))
  I=json.load(open('sportids.json'))['basketball_ncaab'];random.Random(3).shuffle(I);D=[]
  for i,t in I[:40]:
    if LEFT[0] is not None and LEFT[0]<2500:break
    d=api(f'/sports/basketball_ncaab/events/{i}/odds/closing',ok404=True,markets=','.join(MK))
    if d:d.setdefault('id',i);D.append(d)
  tell('CLOSING, 40 random games Nov 20 on',D);print('LKN requests left',LEFT[0])
if __name__=='__main__':main()
