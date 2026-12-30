"""Makes kit/sample: public box scores with every player renamed, and made-up odds in the shape PropLine sends them. python kit/make_sample.py BOXFOLDER ENGINE OUT
No price comes from a sportsbook, Underdog, PrizePicks or PropLine: each line is the middle of the man's last games plus noise, each chance is drawn at random near 50%."""
import sys,os,re,json,random,unicodedata,datetime as dt,statistics as st
import pandas as pd
B,ENG,OUT=sys.argv[1:4];src=open(ENG).read();rnd=random.Random(22);DAY='2026-12-27';os.makedirs(OUT+'/box',exist_ok=True);os.makedirs(OUT+'/odds',exist_ok=True)
F1='Abel Bram Cade Dell Eron Finn Gage Hoyt Ivor Jace Kobe Lane Moss Nash Odin Pace Quin Rhys Saul Tate Umar Vern Wade Xavi York Zane Arlo Beau Cole Dax'.split();F2='bar den fell ford gate ham land ley low man mere mont more ridge shaw son stead stone ton vale ward well wick wood worth'.split();F0='Ash Birch Brook Cald Dray East Fair Glen Hart Ives Jarn Kings Lang March Nor Oak Pem Quil Red Silver Thorn Under Vex West Yar Zell'.split()
key=lambda x:re.sub('[^a-z]','',re.sub(r' (jr|sr|ii|iii|iv|v)\.?$','',unicodedata.normalize('NFKD',x or '').encode('ascii','ignore').decode().lower()))
POOL=[f'{a} {b}{c}' for a in F1 for b in F0 for c in F2];rnd.shuffle(POOL);M={}
def new(x):
  if not isinstance(x,str):return x
  k=key(x);M.setdefault(k,POOL[len(M)]);return M[k]
used=lambda d:[c for c in d.columns if re.search(rf'(?<![a-z_]){re.escape(c)}(?![a-z_])',src) or re.match(r'(solo_tackle|tackle_with_assist|assist_tackle|half_sack)_\d_(player_id|team)$',c)]
R={k:pd.read_parquet(f'{B}/{k}.parquet') for k in('nba2027','nbapbp2027','pbp2026','snap2026','ros2026','off2026')}
R['pbp2026']['desc']=R['pbp2026'].desc.fillna('').map(lambda x:'END GAME' if 'END GAME' in x else '')
for k,d in R.items():
  d=d[used(d)].copy()
  for c in d.columns:
    if c in('athlete_display_name','full_name','player','player_name','player_display_name','first_name','last_name','football_name') or re.search('_player_name$',c):d[c]=d[c].map(new)
    elif d[c].dtype==object and c in('text','short_text','athlete_short_name','headshot_url','esb_id'):d=d.drop(columns=c)
  R[k]=d;d.to_parquet(f'{OUT}/box/{k}.parquet',compression='zstd',index=False);print(k,d.shape,os.path.getsize(f'{OUT}/box/{k}.parquet')//1024,'KB')
# --- odds
am=lambda p:round(-100*p/(1-p)) if p>=.5 else round(100*(1-p)/p);BK='fanduel draftkings betmgm betrivers pinnacle'.split();half=lambda v:max(.5,int(v)+.5)
def event(i,sp,H,A,t,P,tot,fav):
  up=dt.datetime(2026,12,27,14,58).strftime('%Y-%m-%dT%H:%M:%SZ');books={b:[] for b in BK+['underdog','prizepicks']};add=lambda b,k,o,per=None:books[b].append(dict(key=k,last_update=up,period=per,suspended_at=None,line_type='main',outcomes=o))
  ph=min(.93,max(.07,.5+.033*fav))
  for b in BK:
    e=lambda p:am(min(.97,p*1.045))
    add(b,'h2h',[dict(name=H,price=e(ph)),dict(name=A,price=e(1-ph))]);add(b,'spreads',[dict(name=H,price=-110,point=-fav),dict(name=A,price=-110,point=fav)]);add(b,'totals',[dict(name='Over',price=-110,point=tot),dict(name='Under',price=-110,point=tot)])
  for n,team,mk,line,per in P:
    f=min(.62,max(.38,rnd.gauss(.495,.04)))
    for b in rnd.sample(BK,rnd.randint(3,5)):
      q=min(.7,max(.3,f+rnd.gauss(0,.008)));add(b,mk,[dict(name='Over',description=n,point=line,price=am(q*1.05)),dict(name='Under',description=n,point=line,price=am((1-q)*1.05))],per)
    g=f+rnd.gauss(0,.015);x=round(min(1.25,max(.8,.505/g)),2);y=round(min(1.25,max(.8,.505/(1-g))),2)
    add('underdog',mk,[dict(name='Over',description=n,point=line,price=am(1/(1.87*x)),payout_multiplier=x),dict(name='Under',description=n,point=line,price=am(1/(1.87*y)),payout_multiplier=y)],per)
    if not per:add('prizepicks',mk,[dict(name=s,description=n,point=line,price=-119,payout_multiplier=1.0,dfs_odds_type='standard') for s in('Over','Under')])
  json.dump(dict(id=f'SAMPLE{i}',sport_key='basketball_nba' if sp=='nba' else 'football_nfl',home_team=H,away_team=A,commence_time=t,last_update=up,sample='made-up prices, not market data',bookmakers=[dict(key=b,title=b,last_update=up,markets=m) for b,m in books.items()]),open(f'{OUT}/odds/{i:02d}-{sp}.json','w'))
b=R['nba2027'];b=b[b.season_type.isin([2,3])].copy();b['d']=b.game_date.astype(str).str[:10];b['min']=pd.to_numeric(b.minutes,errors='coerce').fillna(0);b=b.sort_values('d');old=b[b.d<DAY];i=0
C=dict(player_points=['points'],player_rebounds=['rebounds'],player_assists=['assists'],player_threes=['three_point_field_goals_made'],player_points_rebounds_assists=['points','rebounds','assists'],player_points_rebounds=['points','rebounds'],player_points_assists=['points','assists'],player_rebounds_assists=['rebounds','assists'])
for g,x in list(b[b.d==DAY].groupby('game_id'))[:7]:
  h=x[x.home_away=='home'].iloc[0];a=x[x.home_away=='away'].iloc[0];P=[]
  for t in(h.team_abbreviation,a.team_abbreviation):
    z=old[old.team_abbreviation==t];z=z[z.d.isin(sorted(z.d.unique())[-10:])];top=z.groupby('athlete_display_name')['min'].sum().nlargest(7).index
    for n in top:
      q=old[(old.athlete_display_name==n)&(old['min']>0)].tail(10)
      for m,cs in C.items():
        v=q[cs].astype(float).sum(axis=1)
        if len(v)>=5 and v.median()>=1:P.append((n,t,m,half(v.median()+rnd.choice((-1,0,0,1))*(v.median()>8)),None))
  i+=1;event(i,'nba',h.team_display_name,a.team_display_name,f'{DAY}T{18+i%6}:{"00" if i%2 else "30"}:00Z' if i<6 else f'2026-12-28T0{i-5}:00:00Z',P,rnd.randint(218,242)+.5,rnd.choice((-9.5,-6.5,-3.5,-1.5,2.5,4.5,7.5,12.5)))
p=R['pbp2026'];p=p.assign(d=p.game_date.astype(str).str[:10]);w=R['off2026'];NICK={v:k for k,v in eval(re.search(r'^NFLT=(dict\(.*?\))\n',src,re.M)[1]).items()};gd=p.drop_duplicates('game_id').set_index('game_id').d;w=w.assign(d=w.game_id.map(gd));wo=w[w.d<DAY].sort_values('d')
nm=R['ros2026'].drop_duplicates('gsis_id').set_index('gsis_id').full_name;rp=R['ros2026'].drop_duplicates('gsis_id').set_index('gsis_id').position
rl=p[(p.two_point_attempt!=1)];Y={'player_reception_yds':rl[rl.complete_pass==1].groupby(['receiver_player_id','d']).receiving_yards.sum(),'player_receptions':rl[rl.complete_pass==1].groupby(['receiver_player_id','d']).size(),'player_rush_yds':rl[(rl.rush_attempt==1)].groupby(['rusher_player_id','d']).rushing_yards.sum(),'player_rush_attempts':rl[rl.rush_attempt==1].groupby(['rusher_player_id','d']).size(),'player_pass_yds':rl[rl.complete_pass==1].groupby(['passer_player_id','d']).passing_yards.sum(),'player_pass_attempts':rl[(rl.pass_attempt==1)&(rl.sack!=1)].groupby(['passer_player_id','d']).size(),'player_pass_completions':rl[rl.complete_pass==1].groupby(['passer_player_id','d']).size()}
KIND={'QB':['player_pass_yds','player_pass_attempts','player_pass_completions','player_rush_yds'],'RB':['player_rush_yds','player_rush_attempts','player_receptions','player_reception_yds'],'WR':['player_reception_yds','player_receptions'],'TE':['player_reception_yds','player_receptions']};NEED=dict(QB=1,RB=2,WR=3,TE=1)
CITY={r.home_team for r in p.itertuples()}
for g,x in list(p[p.d==DAY].groupby('game_id'))[:7]:
  h,a=x.home_team.iloc[0],x.away_team.iloc[0];P=[]
  for t in(h,a):
    z=wo[wo.team==t];z=z[z.d.isin(sorted(z.d.unique())[-4:])].assign(u=lambda q:q[['attempts','carries','targets']].sum(axis=1),pp=lambda q:q.player_id.map(rp))
    for pos,k in NEED.items():
      for pid in z[z.pp==pos].groupby('player_id').u.sum().nlargest(k).index:
        for m in KIND[pos]:
          s=Y[m];v=[float(s.get((pid,d),0)) for d in z[z.player_id==pid].d]
          if len(v)<3 or st.median(v)<(1 if m!='player_rush_yds' else 5):continue
          l=half(st.median(v));P.append((nm[pid],t,m,l,None))
          if m in('player_receptions','player_reception_yds') and l>1:P.append((nm[pid],t,m,half(l*.24),'q1'))
  i+=1;event(i,'nfl',f'Sample {NICK[h]}',f'Sample {NICK[a]}',f'{DAY}T{"18:00" if i%3 else "21:25"}:00Z',P,rnd.randint(38,51)+.5,rnd.choice((-7.5,-5.5,-3.5,2.5,3.5,4.5,6.5,10.5)))
json.dump({'games':{},'nba':{'out':[],'q':[]},'nfl':{'out':[],'q':[]}},open(OUT+'/notes.json','w'));print('games',i,'names',len(M))
