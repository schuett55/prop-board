"""More sportsbooks on today's real board, for looking only: how many Underdog numbers get 3+ and 5+ books, and how far our chances move. Two requests. Totals only. python bookboard.py"""
import collections,statistics as st
from common import api,BOOKS,LEFT
NEW='bet99,fliff,heritage,kalshi,polymarket_us';ip=lambda a:100/(a+100) if a>0 else -a/(-a+100)
MK={'football_nfl':'player_pass_attempts,player_pass_completions,player_pass_yds,player_pass_interceptions,player_pass_tds,player_longest_completion,player_rush_attempts,player_rush_yds,player_rush_longest,player_rush_reception_yds,player_receptions,player_reception_yds,player_reception_longest,player_kicking_points,player_field_goals_made,player_tackles_assists,player_solo_tackles','basketball_nba':'player_points,player_rebounds,player_assists,player_threes,player_steals,player_blocks,player_points_rebounds_assists,player_points_rebounds,player_points_assists,player_rebounds_assists,player_turnovers'}
OLD=set(BOOKS.split(','))-{'underdog'}
for sp,mk in MK.items():
  P=collections.defaultdict(dict);UD={};lone=collections.Counter()
  for g in api(f'/sports/{sp}/odds',ok404=True,markets=mk,bookmakers=BOOKS+','+NEW) or []:
    if g.get('live'):continue
    for b in g.get('bookmakers') or []:
      for m in b['markets']:
        if m.get('period') or (m.get('line_type') or 'main')!='main':continue
        X=collections.defaultdict(dict)
        for o in m['outcomes']:
          if o['name'] in('Over','Under') and o.get('point') is not None:X[o.get('description'),o['point']][o['name']]=o['price']
        for (p,l),v in X.items():
          k=(g['id'],p,m['key'],l)
          if b['key']=='underdog':UD[k]=1
          elif len(v)==2 and None not in v.values():
            a,z=ip(v['Over']),ip(v['Under'])
            if 1<=a+z<1.2:P[k][b['key']]=a/(a+z)
            else:lone[b['key']]+=1
  U=[P[k] for k in UD];n=lambda v,S:sum(b in S for b in v);A=OLD|set(NEW.split(','));print('LK BB',sp,'Underdog numbers',len(U),'| 1+ book',sum(n(v,OLD)>0 for v in U),'to',sum(n(v,A)>0 for v in U),'| 3+',sum(n(v,OLD)>=3 for v in U),'to',sum(n(v,A)>=3 for v in U),'| 5+',sum(n(v,OLD)>=5 for v in U),'to',sum(n(v,A)>=5 for v in U),'| average books',round(st.mean(n(v,OLD) for v in U),1) if U else 0,'to',round(st.mean(n(v,A) for v in U),1) if U else 0)
  Z=[v for v in P.values() if n(v,OLD)>=3];md=lambda v,S:st.median(q for b,q in v.items() if b in S)
  for c in NEW.split(','):
    d=[v[c]-md(v,OLD) for v in Z if c in v];same=max(((sum(abs(v[c]-v[b])<.002 for v in P.values() if c in v and b in v)/max(1,sum(c in v and b in v for v in P.values())),b) for b in A-{c} if sum(c in v and b in v for v in P.values())>=20),default=(0,'-'))
    print('LK BB',sp,c,'on Underdog numbers',sum(c in v for v in U),'compared',len(d),*( ('average off',round(100*st.mean(map(abs,d)),2),'points, lean',round(100*st.mean(d),2),', 5+ off',sum(abs(x)>.05 for x in d)) if d else ()),'closest to',same[1],f'{100*same[0]:.0f}% the same','| odd prices',lone[c])
  d=[abs(md(v,A)-md(v,OLD)) for v in Z]
  if d:print('LK BB',sp,'our chance moves',round(100*st.mean(d),2),'points on average, 2+ points on',sum(x>.02 for x in d),'of',len(d))
print('LK BB left',LEFT[0])
