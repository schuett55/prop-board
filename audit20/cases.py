"""Before and after for the engine findings: 1 record money, 2 grading, 7 prop of the day, 8 expected. Runs both engines."""
import sys,json,os,csv,glob,shutil,collections,re,subprocess
sys.path.insert(0,'/home/claude/fx');import run
import pandas as pd
O=run.O
print('== every graded line, old engine against new (3 test days)')
for app in('','pp'):
  L={}
  for k in('old','new'):
    L[k]={(r['date'],r['sport'],r['pid'],r['market']):r for f in glob.glob(f'{O}w_{k}{app}/log/lines-*.csv') for r in csv.DictReader(open(f))}
  c=collections.Counter();ex=[]
  for k,a in L['old'].items():
    b=L['new'][k];x,y=a['res'],b['res'];t='same' if x==y or (x not in('','void') and y not in('','void') and float(x)==float(y)) else f"{x if x in('','void') else 'number'} -> {y if y in('','void') else 'number'}"
    c[(k[1],t)]+=1
    if t!='same':ex.append((k[0],a['player'],a['team'],k[3],x,y))
  print(app or 'ud',dict(c));[print('   ',e) for e in ex[:14]]
print('== star, what differs');a,b=[json.load(open(f'{O}w_{k}/log/star.json')) for k in('old','new')];print([sorted(set(y)-set(x)) for x,y in zip(a,b)],[all(x[k]==y[k] for k in x) for x,y in zip(a,b)])
print('\n== 7 Prop of the day: board at 1:30 PM Central, then the first board after the 2 PM cutoff with his price worse')
E={k:O+f'e_{k}/engine.py' for k in('old','new')};F=sorted(glob.glob(O+'d28/odds-*.json'))
def fresh(n,cache=None):
  w=O+n;shutil.rmtree(w,ignore_errors=True);os.makedirs(w+'/log');json.dump({'games':{}},open(w+'/notes.json','w'));return w
def setp(files,Q,out):  # Q: {(player, market): (over price at every book)}; Underdog pays 0.88 on those overs
  os.makedirs(out,exist_ok=True);o=[]
  for f in files:
    d=json.load(open(f))
    for b in d['bookmakers']:
      for m in b['markets']:
        for x in m['outcomes']:
          q=Q.get((x.get('description'),m['key']))
          if q is None or m.get('period') or x['name'] not in('Over','Under') or m.get('line_type')=='alternate':continue
          if b['key']=='underdog':
            if x['name']=='Over':x['payout_multiplier']=.88
          else:x['price']=q if x['name']=='Over' else -q-25 if q<0 else -q
    g=out+'/'+os.path.basename(f);json.dump(d,open(g,'w'));o.append(g)
  return o
R0=run.go(E['old'],fresh('pick'),'2026-12-28T15:00:00Z',F)
for sp in('nba','nfl'):
  MK={(r['player'],float(r['line'])):r['market'] for r in csv.DictReader(open(glob.glob(O+'pick/log/lines-*.csv')[0])) if r['sport']==sp and '@' not in r['market']}
  C_=[]
  for r in sorted(R0['sports'][sp]['rows'],key=lambda r:-r['n']):
    k=MK.get((r['p'],float(r['l'])))
    if k and r['om'] and not any(r.get(q) for q in('ru','cu','tp','wx','q','pd','td','tm','sk','z','mb')) and r['p'] not in [c[0] for c in C_] and r['l']%1:C_.append((r['p'],k))
  A,B_=C_[:2]
  G1=setp(F,{A:-300,B_:-250},O+'s1');G2=setp(F,{A:-230,B_:-300},O+'s2')
  for k in E:
    w=fresh(f'star_{k}');P=lambda:next((e for e in json.load(open(w+'/log/star.json')) if e['sport']==sp),{});T=[]
    for now,g,out in(('2026-12-28T19:30:00Z',G1,None),('2026-12-28T20:20:00Z',G2,None),('2026-12-28T21:20:00Z',G2,None),('2026-12-28T22:20:00Z',G2,A[0])):
      if out:json.dump({'games':{},sp:{'out':[out],'q':[]}},open(w+'/notes.json','w'))
      run.go(E[k],w,now,g);e=P();T.append(f"{e.get('p')} ({'locked' if e.get('lock') else 'open'})")
    print(sp,'before' if k=='old' else 'after ','| 1:30 PM',T[0],'| 2:20 PM, prices changed',T[1],'| 3:20 PM',T[2],'| ruled out, 4:20 PM',T[3])
print('\n== 2 grading, one thing broken at a time. Results for the 3 test days, old then new')
def variant(name,fn):
  d=O+'cache_'+name;shutil.rmtree(d,ignore_errors=True);shutil.copytree(O+'cache',d);say=fn(d)
  out=[]
  for k in E:
    w=fresh('g_'+k)
    for f in glob.glob(f'{O}w_new/log/lines-*.csv'):
      R=list(csv.DictReader(open(f)));q=open(w+'/log/'+os.path.basename(f),'w');c=csv.DictWriter(q,R[0].keys());c.writeheader()
      for r in R:c.writerow(dict(r,res=''))
      q.close()
    r=subprocess.run([sys.executable,E[k],w],capture_output=True,text=True,env={**os.environ,'TNOW':'2027-01-09T15:00:00Z' if name=='late' else '2026-12-29T15:00:00Z','CACHE':d,'APP':''})
    if r.returncode:print(name,k,'FAILED',r.stderr[-300:]);continue
    [print('   ',k,l[:170]) for l in r.stdout.split('\n') if 'WARN' in l]
    out.append({(x['date'],x['sport'],x['player'],x['market']):x['res'] for f in glob.glob(w+'/log/lines-*.csv') for x in csv.DictReader(open(f))})
  print(f'{name}: {say}');hit=say if isinstance(say,str) else '';
  for t,o in zip(('  before','  after '),out):
    S={k:v for k,v in o.items() if WANT(k)};print(t,len(S),'lines:',sum(v=='' for v in S.values()),'waiting,',sum(v=='void' for v in S.values()),'void,',sum(v not in('','void') and float(v)==0 for v in S.values()),'zeros,',sum(v not in('','void') and float(v)!=0 for v in S.values()),'numbers')
WANT=lambda k:True
def none(d):return 'nothing broken'
variant('clean',none)
def nan(d):
  global WANT
  f=d+'/nba2027.parquet';b=pd.read_parquet(f);m=(b.game_date.astype(str).str[:10]=='2026-12-28')&(b.team_abbreviation=='LAL' if False else True);t='LAL' if 0 else next(r['team'] for z in glob.glob(f'{O}w_new/log/lines-*.csv') for r in csv.DictReader(open(z)) if r['date']=='2026-12-28' and r['sport']=='nba' and r['market']=='player_rebounds');i=b[m&(b.team_abbreviation==t)].index;b.loc[i,'rebounds']=float('nan');b.to_parquet(f)
  P=set(b.loc[i].athlete_display_name);WANT=lambda k:k[0]=='2026-12-28' and k[2] in P and k[3]=='player_rebounds';return f'NBA: rebounds blank for one team ({t}) on Dec 28'
variant('nan',nan)
def half(d):
  global WANT
  f=d+'/nbapbp2027.parquet';b=pd.read_parquet(d+'/nba2027.parquet');x=b[b.game_date.astype(str).str[:10]=='2026-12-28'];g=x.game_id.iloc[0];P=set(x[x.game_id==g].athlete_display_name);p=pd.read_parquet(f);p=p[~((p.game_id==g)&(p.period_number>=4))];p.to_parquet(f)
  for c in('points','rebounds','assists'):b.loc[b.game_id==g,c]=(b.loc[b.game_id==g,c]*.7).round()
  b.to_parquet(d+'/nba2027.parquet');WANT=lambda k:k[0]=='2026-12-28' and k[2] in P;return 'NBA: one box score caught in the 4th quarter'
variant('unfinished nba',half)
def nhalf(d):
  global WANT
  f=d+'/pbp2026.parquet';p=pd.read_parquet(f);g=p[p.game_date=='2026-12-27'].game_id.iloc[0];T=set(p[p.game_id==g][['home_team','away_team']].iloc[0]);p=p[~((p.game_id==g)&(p.qtr>=4))];p.to_parquet(f)
  O_=[r for z in glob.glob(f'{O}w_new/log/lines-*.csv') for r in csv.DictReader(open(z)) if r['date']=='2026-12-27' and r['team'] in T];P={(r['player'],r['market']) for r in O_};WANT=lambda k:k[0]=='2026-12-27' and (k[2],k[3]) in P;return f'NFL: play by play stops after the 3rd quarter ({g})'
variant('unfinished nfl',nhalf)
def late(d):
  global WANT
  f=d+'/snap2026.parquet';s=pd.read_parquet(f);p=pd.read_parquet(d+'/pbp2026.parquet',columns=['game_id','game_date','home_team','away_team']);g=p[p.game_date=='2026-12-27'].game_id.iloc[0];T=set(p[p.game_id==g][['home_team','away_team']].iloc[0]);s=s[s.game_id!=g];s.to_parquet(f)
  O_=[r for z in glob.glob(f'{O}w_new/log/lines-*.csv') for r in csv.DictReader(open(z)) if r['date']=='2026-12-27' and r['team'] in T];P={(r['player'],r['market']) for r in O_};WANT=lambda k:k[0]=='2026-12-27' and (k[2],k[3]) in P;return 'NFL: snap file never arrives for one game, looked at 13 days later'
variant('late',late)
