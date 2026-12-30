"""Read only audit of what is saved on other sports (Dec 30, 2026). Opens the saved, locked files of the branches sports, research and esports. Asks PropLine nothing. Prints totals only: no names, no lines, no prices of a pick.
Money uses one ASSUMPTION everywhere: a standard pick pays 1/.5373 (three standard picks pay 6.5x). It is the football and NBA figure and was never checked at an Underdog checkout for these sports."""
import os,re,sys,io,json,gzip,random,collections,unicodedata,statistics as st,urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
from common import unlock
import pandas as pd
ET=ZoneInfo('America/New_York');FULL=6.5**(1/3)/(1+100/112);BE=.5373;OUT={}
imp=lambda a:100/(a+100) if a>0 else -a/(100-a);dec=lambda a:(1+(a/100 if a>0 else 100/-a))*FULL
op=lambda f,z=0:json.loads(gzip.decompress(unlock(json.load(open(f)))) if z else unlock(json.load(open(f))))
norm=lambda s:re.sub('[^a-z ]','',unicodedata.normalize('NFD',re.sub(r'\(.*?\)','',s or '').lower())).strip()
nosuf=lambda s:re.sub(r'\s+(jr|sr|ii|iii|iv|v)$','',norm(s)).replace(' ','')
def boot(G,n=400):
  K=list(G);random.seed(5);r=sorted((lambda c:sum(x for x,_ in c)/max(1,sum(y for _,y in c)))(random.choices(K,k=len(K))) for _ in range(n));return r[int(.025*n)],r[int(.975*n)-1]
def row(tag,Q,least=40):  # Q: (game, day, hit, payout, fair or None)
  if len(Q)<least:return
  G=collections.defaultdict(lambda:[0,0])
  for g,d,y,p,f in Q:G[g][0]+=y*p;G[g][1]+=1
  lo,hi=boot([tuple(v) for v in G.values()]);D=sorted(x[1] for x in Q);m=D[len(D)//2];w=lambda L:round(sum(x[2]*x[3] for x in L)/len(L),2) if L else None;f=[x[4] for x in Q if x[4] is not None]
  o=dict(n=len(Q),games=len(G),hit=round(100*sum(x[2] for x in Q)/len(Q),1),needed=round(100*st.mean(1/x[3] for x in Q),1),said=round(100*st.mean(f),1) if len(f)==len(Q) else None,back=w(Q),low=round(lo,2),high=round(hi,2),first_half=w([x for x in Q if x[1]<m]),second_half=w([x for x in Q if x[1]>=m]))
  OUT.setdefault(row.sp,{})[tag]=o;print(f"  {tag:58} n {o['n']:5} games {o['games']:3} hit {o['hit']:5} needed {o['needed']:5} said {o['said']} back {o['back']} [{o['low']} to {o['high']}] halves {o['first_half']} {o['second_half']}")
def cal(tag,Q,step=.05):  # books' chance against what happened
  B=collections.defaultdict(list)
  for g,d,y,p,f in Q:
    if f is not None:B[int(f/step+1e-9)].append((f,y,g))
  T=[]
  for b,v in sorted(B.items()):
    if len(v)>=25:T.append([f'{100*b*step:.0f} to {100*(b+1)*step:.0f}',len(v),len({x[2] for x in v}),round(100*st.mean(x[0] for x in v),1),round(100*st.mean(x[1] for x in v),1)])
  if T:OUT.setdefault(row.sp,{})['cal '+tag]=T;print('  CALIBRATION',tag,'| band, lines, games, said, hit',T)
def note(k,v):OUT.setdefault(row.sp,{})[k]=v;print(f'  {k}:',v)
# ---------------------------------------------------------------- box scores (free, public)
SD='https://github.com/sportsdataverse/sportsdataverse-data/releases/download/'
def pq(u):
  try:return pd.read_parquet(io.BytesIO(urllib.request.urlopen(SD+u,timeout=120).read()))
  except Exception as e:print('no box',u,type(e).__name__)
HOOP=dict(player_points=['points'],player_rebounds=['rebounds'],player_assists=['assists'],player_threes=['three_point_field_goals_made'],player_points_rebounds_assists=['points','rebounds','assists'],player_points_rebounds=['points','rebounds'],player_points_assists=['points','assists'],player_rebounds_assists=['rebounds','assists'],player_steals=['steals'],player_blocks=['blocks'],player_turnovers=['turnovers'],player_blocks_steals=['blocks','steals'])
ICE=dict(player_shots_on_goal=['shots_on_goal'],player_points=['points'],player_assists=['assists'],player_blocked_shots=['blocked_shots'],player_hits=['hits'],player_goals=['goals'])
def boxes():
  B={}
  for sp,u in(('basketball_ncaab','espn_mens_college_basketball_player_boxscores/player_box_2027.parquet'),('basketball_wnba','espn_wnba_player_boxscores/player_box_2026.parquet'),('basketball_nba','espn_nba_player_boxscores/player_box_2027.parquet')):
    d=pq(u)
    if d is None:continue
    d['d']=d.game_date.astype(str).str[:10];d['mi']=pd.to_numeric(d.minutes,errors='coerce').fillna(0);d['nm']=d.athlete_display_name;d['id']=d.athlete_id;d['tm']=d.team_id;B[sp]=(d,HOOP)
  d=pq('nhl_player_boxscores/player_box_2027.parquet')
  if d is not None:d['d']=d.game_date.astype(str).str[:10];d['mi']=[0 if str(x) in('00:00','None','nan') else 1 for x in d.toi];d['nm']=d.player_name;d['id']=d.player_id;d['tm']=d.team_id;B['hockey_nhl']=(d,ICE)
  return B
def ini(n):
  w=[x for x in norm(n).split() if x not in('jr','sr','ii','iii','iv')];return w[0][0]+'|'+w[-1] if w else ''
def match(sp,g,B):  # each saved player against the box score of that day, and the feed's final number against the box score's
  if sp not in B:return
  D,M=B[sp];C=collections.Counter();A=collections.Counter();bym=collections.defaultdict(collections.Counter);ice=sp=='hockey_nhl';k=ini if ice else nosuf
  D=D.assign(k=D.nm.map(k));day=collections.defaultdict(list)
  for r in D.itertuples():day[r.d,r.k].append(r)
  season=collections.Counter(D.drop_duplicates('id').k);last=D.d.max();seen=set(D.k)
  for i,x in g.items():
    t=datetime.fromisoformat(x['t'].replace('Z','+00:00')).astimezone(ET);d=str(t.date())
    if d>last:continue
    V=x.get('v') or {}
    P={p for p,*_ in x['r']}|{q.split('|')[0] for q in V};done=set()
    for p in P:
      kk=k(p)
      if kk in done:continue
      done.add(kk);z=day.get((d,kk),[]);C['players']+=1
      C['one match' if len(z)==1 else 'two people share the name that day' if z else 'name known this season, not in that day' if kk in seen else 'name never in the box scores']+=1
      if season[kk]>1:C['name shared by 2+ people this season']+=1
      if len(z)==1 and z[0].mi==0:C['matched, 0 minutes: a true void']+=1
      if len(z)!=1 or z[0].mi==0:continue
      for m,cs in M.items():
        v=next((V[q] for q in(norm(p)+'|'+m,p.lower()+'|'+m,p.split(' (')[0].lower()+'|'+m) if q in V),None)
        if v is None or any(c not in D.columns for c in cs):continue
        y=sum(float(getattr(z[0],c) or 0) for c in cs);ok=abs(y-float(v))<1e-6;A['same' if ok else 'different']+=1;bym[m]['same' if ok else 'different']+=1
  note('PLAYER MATCH by name and day',dict(C));note('FEED RESULT against the free box score',dict(A));note('   by bet',{m:dict(c) for m,c in bym.items()})
# ---------------------------------------------------------------- 1. finished games, nine sports
def sports(B):
  S=op('saved/sports.json',1)
  for sp,g in S.items():
    row.sp=sp;print('\n#####',sp);T=sorted(x['t'][:10] for x in g.values());L=[(i,x) for i,x in g.items() if x['r']];note('GAMES saved, with bets, first, last',[len(g),len(L),T[0],T[-1]]);note('closing prices saved for',sum(bool(x.get('c')) for x in g.values()))
    if not L:continue
    note('GAMES BY MONTH',dict(collections.Counter(t[:7] for t in T)))
    R=[(i,x['t'][:10],x.get('v') or {},r) for i,x in L for r in x['r']];per=collections.Counter((i,r[0],r[1]) for i,_,_,r in R)
    note('BETS a game (one player, one stat), middle game',st.median(collections.Counter(i for i,_,_ in per).values()));note('NUMBERS per bet: only one',round(100*sum(v==1 for v in per.values())/len(per),1));note('   most on one bet',max(per.values()))
    note('RESULT missing or a tie, left out',[sum(r[5] is None for *_,r in R),len(R)]);note('OVER ONLY, no under offered',round(100*sum(r[4] is None for *_,r in R)/len(R),1))
    c=[(r[5],V.get(r[0].split(' (')[0].lower()+'|'+r[1]),r[2]) for _,_,V,r in R if r[5] is not None];h=[(a,v,l) for a,v,l in c if v is not None];note('FINAL NUMBER saved for, agrees with won or lost',[len(h),sum(a==(v>l) for a,v,l in h),len(c)])
    note('SPORTSBOOKS on the same number, both sides: 0, 1, 2, 3+ (% of numbers)',[round(100*sum(f(r[7]) for *_,r in R)/len(R),1) for f in(lambda n:n==0,lambda n:n==1,lambda n:n==2,lambda n:n>2)])
    def Q(side,ok=lambda i,r:True):return [(i,d,int(r[5]==(side=='o')),dec(r[3] if side=='o' else r[4]),None if r[6] is None else (r[6] if side=='o' else 1-r[6])) for i,d,_,r in R if r[5] is not None and r[3 if side=='o' else 4] and ok(i,r)]
    one=lambda i,r:per[i,r[0],r[1]]==1;ev=lambda q:[x for x in q if 1.6<=x[3]<=2.3]
    for s,n in(('o','overs'),('u','unders')):
      row('RAW, every number seen, '+n,Q(s));row('CLEANER, bets with one number only, near even, '+n,ev(Q(s,one)))
      row('CLEANER and both sides priced, '+n,ev(Q(s,lambda i,r:one(i,r) and r[3] and r[4])))
    cal('raw, 2+ books, overs',Q('o',lambda i,r:r[7]>1));cal('cleaner, 1+ books, overs',ev(Q('o',lambda i,r:one(i,r) and r[7]>0)))
    for m,_ in collections.Counter(r[1] for *_,r in R).most_common(12):
      for s,n in(('o','overs'),('u','unders')):row(f'cleaner, {m[7:]}, {n}',ev(Q(s,lambda i,r:one(i,r) and r[1]==m)))
    note('BETS offered, by stat (distinct player bets)',dict(collections.Counter(m for _,_,m in per).most_common(25)))
    match(sp,g,B)
    # graded again from the box score, so neither the feed's result nor its missing ones matter
    if sp in B:
      D,M=B[sp];k=ini if sp=='hockey_nhl' else nosuf;day=collections.defaultdict(list)
      for z in D.assign(k=D.nm.map(k)).itertuples():day[z.d,z.k].append(z)
      E={'o':[],'u':[]};C=collections.Counter();AG=collections.Counter();AM=collections.defaultdict(collections.Counter);LV=collections.defaultdict(list);byid=collections.defaultdict(list)
      for z in D.itertuples():byid[z.id].append(z)
      for i,x in L:
        d=str(datetime.fromisoformat(x['t'].replace('Z','+00:00')).astimezone(ET).date())
        for r in x['r']:
          if r[1] not in M or per[i,r[0],r[1]]!=1 or any(c not in D.columns for c in M[r[1]]):continue
          z=day.get((d,k(r[0])),[])
          if len(z)!=1:C['cannot match']+=1;continue
          if z[0].mi==0:C['did not play']+=1;continue
          y=sum(float(getattr(z[0],c) or 0) for c in M[r[1]]);C['graded']+=1
          if y!=r[2] and r[5] is not None:AG['same' if (y>r[2])==r[5] else 'DIFFERENT']+=1;AM[r[1]]['same' if (y>r[2])==r[5] else 'DIFFERENT']+=1
          hist=[sum(float(getattr(q,c) or 0) for c in M[r[1]]) for q in byid[z[0].id] if q.d!=d and q.mi>0]
          if len(hist)>=8 and r[1] in('player_points','player_rebounds','player_points_rebounds_assists','player_shots_on_goal'):LV[r[1]].append((r[2]-st.mean(hist),y-st.mean(hist),i))
          if y==r[2]:continue
          for s,j in(('o',3),('u',4)):
            if r[j] and 1.6<=dec(r[j])<=2.3:E[s].append((i,x['t'][:10],int((y>r[2])==(s=='o')),dec(r[j]),None))
      note('FEED SAID WON OR LOST, the box score agrees',dict(AG));note('   by stat',{m[7:]:dict(c) for m,c in AM.items()})
      for m,v in LV.items():
        if len(v)>=60:note(f'IN-GAME LINES? {m[7:]}: lines, correlation of (line minus his other games) with (that night minus his other games)',[len(v),round(st.correlation([a for a,_,_ in v],[b for _,b,_ in v]),2)])
      note('GRADED FROM THE BOX SCORE',dict(C));row('BOX SCORE GRADED, one number, near even, overs',E['o']);row('BOX SCORE GRADED, one number, near even, unders',E['u'])
# ---------------------------------------------------------------- 2. the daily watcher
def watch(B):
  S=op('saved/research.json');print('\n##### DAILY WATCHER')
  for k,sp in(('nhl','hockey_nhl'),('cbb','basketball_ncaab')):
    row.sp='watcher '+sp;X=S.get(k,{});print('\n--',sp);note('LINES saved, by result',dict(collections.Counter(str(r['res']) for r in X.values())));note('GAMES, first, last',[len({i.split('|')[1] for i in X}),min([i[:10] for i in X] or ['']),max([i[:10] for i in X] or [''])]);note('LINES by day',dict(collections.Counter(i[:10] for i in X)))
    if not X:continue
    note('BOOKS behind each chance',dict(sorted(collections.Counter(r['n'] for r in X.values()).items())));note('ON UNDERDOG at the same number',[sum(bool(r.get('om')) for r in X.values()),len(X)]);P=[r for r in X.values() if r.get('om')]
    if P:note('VALUE on Underdog, middle: overs, unders',[round(st.median(r['f']*r['om']/BE for r in P),3),round(st.median([(1-r['f'])*r['um']/BE for r in P if r.get('um')] or [0]),3)])
    G=[(i.split('|')[1],i[:10],i.split('|')[3],r) for i,r in X.items() if r['res'] in(0,1)]
    a=[(g,d,r['res'],1/r['f'],r['f']) for g,d,m,r in G];row('all, at fair prices, overs',a);cal('overs',a)
    row('on Underdog, overs',[(g,d,r['res'],r['om']/BE,r['f']) for g,d,m,r in G if r.get('om')]);row('on Underdog, unders',[(g,d,1-r['res'],r['um']/BE,1-r['f']) for g,d,m,r in G if r.get('um')])
    for m in sorted({m for _,_,m,_ in G}):row(f'on Underdog, {m[7:]}, overs',[(g,d,r['res'],r['om']/BE,r['f']) for g,d,q,r in G if q==m and r.get('om')]);row(f'on Underdog, {m[7:]}, unders',[(g,d,1-r['res'],r['um']/BE,1-r['f']) for g,d,q,r in G if q==m and r.get('um')])
    for a_,b_ in((0,.9),(.9,.96),(.96,9)):
      for s in 'ou':row(f'on Underdog, worth {a_} to {b_}, {"overs" if s=="o" else "unders"}',[(g,d,r['res'] if s=='o' else 1-r['res'],(r['om'] if s=='o' else r['um'])/BE,r['f'] if s=='o' else 1-r['f']) for g,d,m,r in G if (r.get('om') if s=='o' else r.get('um')) and a_<=(r['f']*r['om'] if s=='o' else (1-r['f'])*r['um'])/BE<b_])
    if sp not in B:continue
    D,M=B[sp];kk=ini if k=='nhl' else nosuf;D=D.assign(k=D.nm.map(kk));day=collections.defaultdict(list);tm=collections.defaultdict(set)
    for z in D.itertuples():day[z.d,z.k].append(z)
    seen=set(D.k);W=collections.Counter()
    for i,r in X.items():
      if r['res']!='void':continue
      d,_,p,m,pt=i.split('|');q=p.split();key=(q[0][0]+'|'+q[-1]) if k=='nhl' else p.replace(' ','');z=day.get((d,key),[])
      W['two people share the shortened name: should wait, not void' if len(z)>1 else 'listed that day with ice time or minutes: WRONG void' if z and z[0].mi else 'listed, did not play: true void' if z else 'known this season, not listed that day: likely did not play' if key in seen else 'name never in the box scores: a name problem, not a void']+=1
    note('WHAT THE VOIDS REALLY ARE (lines)',dict(W))
  E=S.get('esports',{});row.sp='watcher esports';print('\n-- esports');note('LINES by game and result',{f'{a} {b}':n for (a,b),n in collections.Counter((r.get('game'),str(r['res'])) for r in E.values()).items()});note('LINES by app or book',dict(collections.Counter(i.split('|')[2] for i in E)))
# ---------------------------------------------------------------- 3. esports
def esports():
  S=op('saved/esp.json',1);row.sp='esports';print('\n##### ESPORTS, finished matches');T=sorted(g['t'][:10] for g in S.values());note('MATCHES saved, first, last',[len(S),T[0],T[-1]]);note('GAME name in the feed',dict(collections.Counter(g['g'] or 'blank' for g in S.values())))
  U=[(i,g,p,m,s) for i,g in S.items() for p,m,b,s in g['r'] if b=='underdog'];note('UNDERDOG BETS by stat',dict(collections.Counter(m for *_,m,_ in U)));note('UNDERDOG BETS a match, middle',st.median(collections.Counter(i for i,*_ in U).values()));note('BOTH SIDES priced',[sum(bool(s[-1][2] and s[-1][3]) for *_,s in U),len(U)]);note('COURTSIDE lines on',len({i for i,g in S.items() for p,m,b,s in g['r'] if b=='courtside'}))
  note('MATCHES that look like CS2 (headshot bets)',sum(any(m.startswith('player_headshots') for _,m,_,_ in g['r']) for g in S.values()))
B=boxes();{'':lambda:(sports(B),watch(B),esports())}.get('')()
print('\nJSONSTART'+json.dumps(OUT,separators=(',',':'))+'JSONEND')
