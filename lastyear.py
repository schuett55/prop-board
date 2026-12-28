"""Last season's closing player lines from EndzoneAPI, first the free 24 games to see if the data is clean. Nothing here reaches the app.
Saved locked with the passcode in the "lastyear" branch. The log is public: totals only, never names, lines or odds. python lastyear.py pull|check"""
import os,sys,json,gzip,time,random,collections,urllib.request,urllib.error,statistics as st
import pandas as pd
F='lastyear/lines.json';NV='https://github.com/nflverse/nflverse-data/releases/download/';URL='https://mcp.endzoneapi.com/v1/get_player_props'
NICK={'ARI':'Cardinals','ATL':'Falcons','BAL':'Ravens','BUF':'Bills','CAR':'Panthers','CHI':'Bears','CIN':'Bengals','CLE':'Browns','DAL':'Cowboys','DEN':'Broncos','DET':'Lions','GB':'Packers','HOU':'Texans','IND':'Colts','JAX':'Jaguars','KC':'Chiefs','LA':'Rams','LAC':'Chargers','LV':'Raiders','MIA':'Dolphins','MIN':'Vikings','NE':'Patriots','NO':'Saints','NYG':'Giants','NYJ':'Jets','PHI':'Eagles','PIT':'Steelers','SEA':'Seahawks','SF':'49ers','TB':'Buccaneers','TEN':'Titans','WAS':'Commanders'}
def games():
  g=pd.read_csv(NV+'schedules/games.csv',low_memory=False);return g[g.season.isin([2024,2025,2026])&g.home_score.notna()]
def plan(g):  # 22 games spread over last season, then 2 from this one to hold against what we saved
  r=random.Random(5);a=g[(g.season==2025)&(g.game_type=='REG')];w=[];wk=sorted(a.week.unique())
  for n in range(40):
    for k in wk:
      z=sorted(set(a[a.week==k].game_id)-set(w))
      if z:w.append(r.choice(z))
  b=sorted(g[(g.season==2026)&(g.week.between(8,14))].game_id);first=w[:20]+r.sample(b,2)
  return first+list(g[g.season==2025].sort_values(['week','game_id'],ascending=[False,True]).game_id)+thin(g)+list(g[(g.season==2024)&(g.week>=6)].sort_values(['week','game_id']).game_id)  # whole weeks of 2024, from week 6 on
def thin(g):  # this season's games where we saved fewer than 3 big books
  import past
  P=past.load();o=[];BIG=('draftkings','fanduel','betmgm','bovada','pinnacle','betrivers','fanatics','hardrock','thescorebet','novig','betonlineag');B={}
  for q in P['g'].values():
    if q.get('r'):
      c=collections.Counter(b for b,m,p,l,o_,u in q['r'] if m in('player_rush_yds','player_reception_yds','player_receptions','player_pass_yds') and o_ is not None and u is not None);B[q['a'].split()[-1],q['h'].split()[-1],q['t'][:4]]=sum(c[b]>5 for b in BIG)
  for r in g[(g.season==2026)&(g.week>=5)].sort_values(['week','game_id']).itertuples():
    if B.get((NICK[r.away_team],NICK[r.home_team],'2026'),0)<3:o.append(r.game_id)
  return o
def load():
  from common import unlock
  return json.loads(gzip.decompress(unlock(json.load(open(F))))) if os.path.exists(F) else {}
def save(S):
  from common import lock
  os.makedirs('lastyear',exist_ok=True);json.dump(lock(gzip.compress(json.dumps(S,separators=(',',':')).encode())),open(F,'w'))
def ask(key,body):
  for n in range(3):
    try:
      r=urllib.request.urlopen(urllib.request.Request(URL,data=json.dumps(body).encode(),headers={'x-api-key':key,'Content-Type':'application/json','User-Agent':'prop-board/1.0'}),timeout=90);d=json.loads(r.read());return d.get('data',d),200
    except urllib.error.HTTPError as e:
      if e.code in(401,403):sys.exit(f'EndzoneAPI did not accept the key (HTTP {e.code}). Check the ENDZONE_KEY secret and that the email is verified.')
      code=e.code;print('Answer',code,'wait',e.headers.get('Retry-After'))
      if code==402:return None,code
      if code==429:time.sleep(min(90,int(e.headers.get('Retry-After') or 65)));continue
    except Exception as e:code=type(e).__name__
    time.sleep(8)
  return None,code
def pull():
  key=os.environ.get('ENDZONE_KEY','').strip()
  if not key:sys.exit('Add the ENDZONE_KEY secret first (Settings, Secrets and variables, Actions).')
  most=int(os.environ.get('MOST') or 24);S=load();n=bad=0
  for i in plan(games()):
    if i in S or n>=most:continue
    d,c=ask(key,dict(game_id=i,snapshot_type='closing',limit=2000))
    if d is None:
      print('Stopped, answer',c);bad+=1
      if c in(402,429) or bad>2:break
      continue
    time.sleep(3.2);S[i]=[[p.get('gsis_id'),p.get('player_name'),p.get('market'),p.get('bookmaker'),p.get('line'),p.get('over_odds'),p.get('under_odds'),p.get('minutes_before_scheduled_start')] for p in d.get('props') or []];n+=1
    if n%25==0:save(S)
  save(S);print('By season',dict(collections.Counter(i[:4] for i in S)));print('Games pulled now',n,'saved',len(S),'lines',sum(map(len,S.values())))
ip=lambda a:100/(a+100) if a>0 else -a/(100-a)
COL={'player_pass_yds':'passing_yards','player_rush_yds':'rushing_yards','player_reception_yds':'receiving_yards','player_receptions':'receptions','player_pass_tds':'passing_tds','player_pass_attempts':'attempts','player_pass_completions':'completions','player_rush_attempts':'carries','player_pass_interceptions':'passing_interceptions'}
def check():
  S=load();G=games().set_index('game_id');T={}
  for y in {i[:4] for i in S}:
    d=pd.read_parquet(f'{NV}stats_player/stats_player_week_{y}.parquet')
    for r in d.to_dict('records'):T[y,int(r['week']),r['player_id']]=r
  print('CHECK games',len(S),'with nothing in them',sum(not v for v in S.values()));L=collections.defaultdict(dict);mk=collections.Counter();bk=collections.Counter();late=[];noid=one=0
  for i,v in S.items():
    for p,n,m,b,l,o,u,t in v:
      mk[m]+=1;bk[b]+=1;noid+=not p;one+=u is None
      if t is not None:late.append(t)
      if p and l is not None and o and u:L[i,p,m,l][b]=(ip(o)/(ip(o)+ip(u)),ip(o)+ip(u))
  print('CHECK kinds of bets',dict(mk.most_common()));print('CHECK books',dict(bk.most_common()));print('CHECK no player id',noid,'only one side priced',one)
  for y in sorted({i[:4] for i in S}):print('CHECK books in',y,{b:round(sum(any(x[3]==b for x in v) for i,v in S.items() if i[:4]==y)/sum(i[:4]==y for i in S),2) for b in bk})
  if late:late.sort();print('CHECK minutes before kickoff the line was saved: middle',late[len(late)//2],'latest 10%',late[len(late)//10],'earliest 10%',late[-len(late)//10],'after kickoff',sum(x<0 for x in late))
  B=collections.defaultdict(list);cut=[]
  for (i,p,m,l),v in L.items():
    B[i,p,m].append((len(v),l,v));cut+=[x[1] for x in v.values()]
  R=[];miss=0
  for (i,p,m),z in B.items():
    if m not in COL:continue
    n,l,v=max(z,key=lambda a:a[0]);r=T.get((i[:4],int(G.loc[i].week),p))
    if r is None:miss+=1;continue
    a=r.get(COL[m]);a=0 if a is None or a!=a else a
    if a!=l:R.append((m,n,st.median(x[0] for x in v.values()),int(a>l),i))
  print('CHECK the books cut, middle',round(st.median(cut),3) if cut else None,'| players with a line and no stat line',miss,'of',len(B))
  if R:
    print(f"CHECK overs: {len(R)} bets, said {100*st.mean(r[2] for r in R):.1f}, hit {100*st.mean(r[3] for r in R):.1f}, with 4+ books {sum(r[1]>=4 for r in R)}")
    for m in COL:
      q=[r for r in R if r[0]==m]
      if q:print(f"CHECK   {m:28} {len(q):4} books on the number {st.mean(r[1] for r in q):.1f} said {100*st.mean(r[2] for r in q):.1f} hit {100*st.mean(r[3] for r in q):.1f}")
  # this season's two games against the lines we saved from PropLine
  import past
  from datetime import datetime
  P=past.load();norm=lambda s:''.join(c for c in s.lower().replace(' jr.','').replace(' iii','').replace(' ii','') if c.isalpha());X=[];Y=[];tot=collections.Counter()
  for i,v in S.items():
    if i[:4]!='2026':continue
    g=G.loc[i]
    for q in P['g'].values():
      if q.get('r') and q['a'].endswith(NICK[g.away_team]) and q['h'].endswith(NICK[g.home_team]) and abs((pd.Timestamp(q['t'][:10])-pd.Timestamp(g.gameday)).days)<=1:
        M=collections.defaultdict(dict)
        for b,m,p,l,o,u in q['r']:
          if l is not None and o is not None and u is not None:M[b,m,norm(p)][l]=(o,u)
        print('CHECK this season, their books',dict(collections.Counter(x[3] for x in v)),'| ours',dict(collections.Counter(b for b,_,_ in M).most_common(14)))
        O=collections.defaultdict(dict);H=collections.defaultdict(dict);mid=lambda d:min(d.items(),key=lambda a:(abs(a[1]-.5),a[0]))
        for (b,m,n),L_ in M.items():
          if b in('underdog','prizepicks'):continue
          f={l:ip(o)/(ip(o)+ip(u)) for l,(o,u) in L_.items()};O[m,n][b]=mid(f)
        for p,n,m,b,l,o,u,t in v:
          if l is not None and o and u:H[m,norm(n or '')].setdefault(b,{})[l]=ip(o)/(ip(o)+ip(u))
        for k,d in H.items():
          if k in O:
            d={b:mid(f) for b,f in d.items()};a,b=st.median(x[0] for x in d.values()),st.median(x[0] for x in O[k].values());Y.append((k[0],a,b))
        for p,n,m,b,l,o,u,t in v:
          z=M.get((b,m,norm(n or '')))
          if l is not None and o and u:tot[bool(z)]+=1
          if z and l is not None and o and u:X.append((l in z,abs(ip(o)-ip(z[l][0]))<.02 if l in z else False))
  if Y:print('CHECK same player and bet in both:',len(Y),'| middle number exactly the same',sum(a==b for _,a,b in Y),'| within 1 or 5%',sum(abs(a-b)<=max(1,.05*b) for _,a,b in Y),'| off by more than 15%',sum(abs(a-b)>max(1,.15*b) for _,a,b in Y))
  print('CHECK against our own saved lines, this season: compared',len(X),'same number',sum(a for a,_ in X),'and same price',sum(b for _,b in X),'| not in ours',tot[False])
def gaps():  # which of our own saved games lack the big books' player lines
  import past
  P=past.load();BIG=('draftkings','fanduel','betmgm','bovada','pinnacle','betrivers','fanatics','hardrock','thescorebet','novig','betonlineag');W=collections.defaultdict(list)
  for g in P['g'].values():
    c=collections.Counter(b for b,m,p,l,o,u in g.get('r') or [] if m in('player_rush_yds','player_reception_yds','player_receptions','player_pass_yds') and o is not None and u is not None)
    W[g['t'][:10]].append((sum(c[b]>5 for b in BIG),len(c)))
  for d,v in sorted(W.items()):print('CHECK our games',d,len(v),'big books per game',sorted(x[0] for x in v),'any book',round(st.mean(x[1] for x in v),1))
  A=[x for v in W.values() for x in v];print('CHECK our games in all',len(A),'with 3+ big books',sum(x[0]>=3 for x in A),'with none',sum(x[0]==0 for x in A))
if __name__=='__main__':{'pull':pull,'check':check,'gaps':gaps}[sys.argv[1]]()
