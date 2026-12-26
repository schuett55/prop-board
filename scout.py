import re,collections,statistics as st,unicodedata
from common import api,LEFT,BOOKS
BE=.5373;imp=lambda a:100/(a+100) if a>0 else -a/(-a+100)
nm=lambda s:re.sub('[^a-z ]','',unicodedata.normalize('NFD',re.sub(r'\(.*?\)','',s)).lower()).strip()
Q={'football_ncaaf':'player_pass_yds,player_pass_attempts,player_pass_completions,player_pass_tds,player_rush_yds,player_rush_attempts,player_receptions,player_reception_yds,player_reception_longest,player_rush_longest,player_kicking_points,player_field_goals_made',
'soccer_epl':'player_shots,player_shots_on_target,goalie_saves,player_assists','tennis':'player_games_won,player_break_points_won,player_aces,player_double_faults','mma_ufc':'fighter_significant_strikes,player_significant_strikes,player_takedowns,significant_strikes,takedowns,fight_time','golf':'player_strokes,player_birdies,round_score,player_round_score',
'basketball_ncaaw':'player_points,player_rebounds,player_assists','basketball_ncaab':'player_points,player_rebounds,player_assists,player_points_rebounds_assists,player_threes'}
for sport,mk in Q.items():
  R=api(f'/sports/{sport}/odds',ok404=True,markets=mk,bookmakers=BOOKS) or [];C=collections.defaultdict(list);tot=0;G=set();lad=0
  for g in R:
    P=collections.defaultdict(dict);X={};M=collections.defaultdict(set)
    for b in g['bookmakers']:
      for m in b['markets']:
        q=collections.defaultdict(dict)
        for o in m['outcomes']:
          if m['line_type']=='milestone' and o.get('description'):
            z=re.match(r'(\d+)\+',o['name'] or '')
            if z:M[m['key'],nm(o['description']),int(z[1])-.5].add(b['key'])
          elif o.get('point') is not None and o.get('description'):q[nm(o['description']),o['point']][o['name']]=o
        for k,z in q.items():
          if b['key']=='underdog':X[(m['key'],*k)]=z
          elif 'Over' in z and 'Under' in z:
            a,c=imp(z['Over']['price']),imp(z['Under']['price'])
            if a+c<1.25:P[(m['key'],*k)][b['key']]=a/(a+c)
    for k,z in X.items():
      if 'Over' not in z:continue
      tot+=1;G.add(g['id']);p=P.get(k,{});n=len(p);lad+=len(set(p)|M.get(k,set()))>=3
      if n:f=st.median(p.values());C[min(n,3),k[0]].append((f*(z['Over'].get('payout_multiplier') or 1)/BE,(1-f)*((z.get('Under') or {}).get('payout_multiplier') or 0)/BE))
  print(sport,'games',len(R),'with Underdog',len(G),'overs',tot,'two-way price from 3+',sum(len(v) for k,v in C.items() if k[0]==3),'from 2',sum(len(v) for k,v in C.items() if k[0]==2),'from 1',sum(len(v) for k,v in C.items() if k[0]==1),'| 3+ books counting plus-lines',lad)
  for lab,ok in(('3+',lambda n:n==3),('2+',lambda n:n>=2)):
    A=[x for k,v in C.items() if ok(k[0]) for x in v]
    if len(A)>4:
      B=[u for _,u in A if u];print(f"   {lab} books: over worth {st.mean(a for a,_ in A):.3f}, .93+ {sum(a>=.93 for a,_ in A)/len(A):.0%} | under {st.mean(B) if B else 0:.3f} | .96+ either side {sum(max(x)>=.96 for x in A)} of {len(A)}",{k:round(st.mean(a for n,q in C if ok(n) and q==k for a,_ in C[n,q]),3) for k in {q for n,q in C if ok(n)}})
print('left',LEFT[0])
