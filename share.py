"""Does a player's share of his team's targets or carries say anything the line does not already know? Full season of closing sportsbook lines (study.py), then Underdog's own numbers for the last month (moves.py). Earlier games only. Prints totals only."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'moves.py')).read().split("print('Games',len(U)")[0])
pb=pd.read_parquet(CDIR+f'/pbp{NFLY}.parquet',columns=['game_date','posteam','two_point_attempt','pass_attempt','rush_attempt','sack','receiver_player_id','rusher_player_id','air_yards','yardline_100','qtr','wp']);pb['d']=pb.game_date.astype(str).str[:10];pb=pb[pb.two_point_attempt!=1]
tg=pb[(pb.pass_attempt==1)&pb.receiver_player_id.notna()].copy();tg['air']=tg.air_yards.fillna(0).clip(lower=0);ca=pb[(pb.rush_attempt==1)&pb.rusher_player_id.notna()]
D2=lambda s:{k:float(v) for k,v in s.items()}
TG,TT=D2(tg.groupby(['receiver_player_id','d']).size()),D2(tg.groupby(['posteam','d']).size());AY,TA=D2(tg.groupby(['receiver_player_id','d']).air.sum()),D2(tg.groupby(['posteam','d']).air.sum())
CA,TC_=D2(ca.groupby(['rusher_player_id','d']).size()),D2(ca.groupby(['posteam','d']).size())
Q1T,Q1TT=D2(tg[tg.qtr==1].groupby(['receiver_player_id','d']).size()),D2(tg[tg.qtr==1].groupby(['posteam','d']).size())
YD={k:STAT.get(('nfl',m,k[0]),{}).get(k[1],0) for m in('player_reception_yds',) for k in TG};YR={k:STAT.get(('nfl','player_rush_yds',k[0]),{}).get(k[1],0) for k in CA};RC={k:STAT.get(('nfl','player_receptions',k[0]),{}).get(k[1],0) for k in TG}
av=lambda v:sum(v)/len(v) if v else 0;FC={}
def feat(pid,d,kind):  # kind t or c
  c=(pid,d,kind)
  if c in FC:return FC[c]
  P=PLAY.get(('nfl',pid),{});tm=P.get(d,(0,0,0,None))[3];ds=[z for z in sorted(P) if z<d and P[z][3]==tm];A,B=(TG,TT) if kind=='t' else (CA,TC_);ds=[z for z in ds if B.get((tm,z))];o=None
  if tm and len(ds)>=5:
    sh=[A.get((pid,z),0)/B[tm,z] for z in ds];l3,bf=ds[-3:],ds[:-3];s3,sb=av(sh[-3:]),av(sh[:-3][-7:]);TD_=[z for (t,z) in B if t==tm and z<d];vol=av([B[tm,z] for z in sorted(TD_)[-6:]])
    n=sum(A.get((pid,z),0) for z in ds[-10:]);y=sum((YD if kind=='t' else YR).get((pid,z),0) for z in ds[-10:]);pm=(7.6 if P and kind=='t' else 4.3);eff=(y+pm*25)/(n+25);n3=sum(A.get((pid,z),0) for z in l3);y3=sum((YD if kind=='t' else YR).get((pid,z),0) for z in l3)
    cr=(sum(RC.get((pid,z),0) for z in ds[-10:])+.66*25)/(n+25)
    o=dict(s=av(sh[-10:]),s3=s3,up=s3-sb,vol=vol*(.5*s3+.5*av(sh[-10:])),eff=eff,cr=cr,n3=n3,e3=(y3/n3)/eff if n3>=(12 if kind=='t' else 25) else None,sd=st.pstdev(sh[-8:]),air=av([AY.get((pid,z),0)/TA[tm,z] for z in ds[-10:] if TA.get((tm,z))]) if kind=='t' else 0)
  FC[c]=o;return o
RE=['player_receptions','player_reception_yds','player_reception_longest'];RU=['player_rush_yds','player_rush_attempts','player_rush_longest']
def ratio(r,o,l):  # what his share says he should get, against the line
  m=r['mk'];e=o['vol']*o['eff'] if m in('player_reception_yds','player_rush_yds') else o['vol']*o['cr'] if m=='player_receptions' else o['vol'] if m=='player_rush_attempts' else None
  return None if e is None else e/l
def tests(Q,run,early=0):  # Q rows with o (share numbers) and q (projection against the line); run(name, rows) prints
  for kind,MS,cut in(('t',RE,((.25,9,'25%+'),(.2,.25,'20 to 25%'),(.12,.2,'12 to 20%'),(0,.12,'under 12%'))),('c',RU,((.6,9,'60%+'),(.45,.6,'45 to 60%'),(.25,.45,'25 to 45%'),(0,.25,'under 25%')))):
    w='targets' if kind=='t' else 'carries';Z=[r for r in Q if r['mk'] in MS and r['o']]
    print(f'\n{w.upper()}');run('all with 5+ earlier games',Z)
    for a,b,n in cut:run(f'share of {w} {n}',[r for r in Z if a<=r['o']['s']<b])
    st_=(.05,.03) if kind=='t' else (.12,.06)
    for n,f in((f'share up {st_[0]*100:.0f}+ points, last 3',lambda x:x>=st_[0]),(f'share up {st_[1]*100:.0f} to {st_[0]*100:.0f}',lambda x:st_[1]<=x<st_[0]),('share steady',lambda x:-st_[1]<x<st_[1]),(f'share down {st_[1]*100:.0f} to {st_[0]*100:.0f}',lambda x:-st_[0]<x<=-st_[1]),(f'share down {st_[0]*100:.0f}+',lambda x:x<=-st_[0])):
      Y=[r for r in Z if f(r['o']['up'])];run(n,Y)
      if 'up '+str(int(st_[0]*100)) in n or n.endswith(f'{st_[0]*100:.0f}+'):
        for m in MS:run(f'  {T(m)}, {n[:14]}',[r for r in Y if r['mk']==m])
    for a,b,n in((1.25,99,'projects 25%+ over the line'),(1.1,1.25,'projects 10 to 25% over'),(.9,1.1,'projects near the line'),(.75,.9,'projects 10 to 25% under'),(0,.75,'projects 25%+ under')):
      Y=[r for r in Z if r['q'] and a<=r['q']<b];run(n,Y)
      if n[-4:] in('line','nder') and 'near' not in n and 'to' not in n:
        for m in MS:run(f'  {T(m)}, {n}',[r for r in Y if r['mk']==m])
    run('unlucky: usual work, yards per touch down 30%+',[r for r in Z if r['o']['e3'] and r['o']['e3']<=.7]);run('lucky: yards per touch up 40%+',[r for r in Z if r['o']['e3'] and r['o']['e3']>=1.4])
    if kind=='t':
      run('deep role: air share 10+ over target share',[r for r in Z if r['o']['air']-r['o']['s']>=.1]);run('short role: air share 8+ under',[r for r in Z if r['o']['air']-r['o']['s']<=-.08])
    run('steadiest third of shares',[r for r in Z if r['o']['s']>.1 and r['o']['sd']/r['o']['s']<=.3]);run('jumpiest third',[r for r in Z if r['o']['s']>.05 and r['o']['sd']/r['o']['s']>=.55])
    for p in(('WR','TE','RB') if kind=='t' else ('RB','QB')):
      run(f'{p}: up',[r for r in Z if r['pos']==p and r['o']['up']>=st_[0]]);run(f'{p}: down',[r for r in Z if r['pos']==p and r['o']['up']<=-st_[0]])
      run(f'{p}: projects 20%+ over',[r for r in Z if r['pos']==p and r['q'] and r['q']>=1.2]);run(f'{p}: projects 20%+ under',[r for r in Z if r['pos']==p and r['q'] and r['q']<=.8])
def dress(r,l):o=feat(r['p'],r['d'],'t' if r['mk'] in RE else 'c');return dict(r,o=o,q=ratio(r,o,l) if o else None)
F1=[dress(r,r['l']) for r in full if r['mk'] in RE+RU and .4<=r['f']<=.6] if 'full' in globals() else [dress(r,r['l']) for r in R if r['mk'] in RE+RU and .4<=r['f']<=.6]
print('SHARE OF THE OFFENSE, sportsbook closing overs, whole season. A minus means unders won.',len(F1));tests(F1,lambda n,Q:show(n,Q))
print('\n\nSAME TESTS ON UNDERDOG NUMBERS, last month');F2=[dress(x,x['seg'][-1][1]) for x in FG if x['mk'] in RE+RU]
def two(n,Q):sv(n+' | over',[fin(x,'o') for x in Q],60);sv(n+' | under',[fin(x,'u') for x in Q],60)
tests(F2,two)
