"""Test boards for the regression: real saved odds for 2 NFL games and 1 NBA game, and stand-ins for the rest made by moving those prices onto the real players of other games (same role), each nudged a little. Real box scores. No requests."""
import json,re,random,copy,collections,sys,pandas as pd,unicodedata
B='/tmp/bx/';O='/home/claude/fx/'
box=pd.read_parquet(B+'player_box_2027.parquet');box['min']=pd.to_numeric(box.minutes,errors='coerce')
gm=pd.read_parquet(B+'games.parquet');ro=pd.read_parquet(B+'roster_2026.parquet');sn=pd.read_parquet(B+'snap_counts_2026.parquet')
key=lambda x:re.sub('[^a-z]','',re.sub(r' (jr|sr|ii|iii|iv|v)\.?$','',unicodedata.normalize('NFKD',re.sub(r' \([A-Z]+\)$','',x or '')).encode('ascii','ignore').decode().lower()))
src=open('/home/claude/prop-board/engine.py').read();NFLT=eval(re.search(r'^NFLT=(dict\(.*?\))',src,re.M|re.S)[1]);NICK={v:k for k,v in NFLT.items()}
ip=lambda a:-a/(100-a) if a<0 else 100/(a+100);am=lambda p:round(-100*p/(1-p)) if p>=.5 else round(100*(1-p)/p)
def ranknfl(t):
  s=sn[(sn.team==t)&(sn.week>=12)].groupby(['player','position'])[['offense_snaps','defense_snaps']].sum().reset_index();o={}
  for pos,x in s.groupby('position'):o[pos]=list(x.sort_values(['offense_snaps','defense_snaps'],ascending=False).player)
  return o
def ranknba(t):
  x=box[(box.team_abbreviation==t)&(box.game_date.astype(str)>='2026-12-10')].groupby(['athlete_display_name','athlete_position_abbreviation'])['min'].sum().sort_values(ascending=False).reset_index();o=collections.defaultdict(list)
  for r in x.itertuples():o[{'PG':'G','SG':'G','G':'G','C':'C'}.get(r.athlete_position_abbreviation,'F')].append(r.athlete_display_name)
  return o
full=box.drop_duplicates('team_abbreviation').set_index('team_abbreviation').team_display_name.to_dict()
def clone(f,sp,A,H,t,i,rnd):
  d=copy.deepcopy(json.load(open(f)));sa,sh=[x for x in(d['away_team'],d['home_team'])];rk=ranknba if sp=='nba' else ranknfl
  ab=(lambda n:next(k for k,v in full.items() if v.split()[-1]==n.split()[-1])) if sp=='nba' else (lambda n:NFLT[n.split()[-1]])
  M={}
  for s,q in((ab(sa),A),(ab(sh),H)):
    a,b=rk(s),rk(q)
    for pos,L in a.items():
      for j,p in enumerate(L):
        if j<len(b.get(pos,[])):M[key(p)]=b[pos][j]
  name={sa:full[A] if sp=='nba' else 'X '+NICK[A],sh:full[H] if sp=='nba' else 'X '+NICK[H]};dl={}
  for b in d['bookmakers']:
    for m in b['markets']:
      K=[]
      for o in m['outcomes']:
        for k in('name','description','player_team','team'):
          if o.get(k) in name:o[k]=name[o[k]]
          elif isinstance(o.get(k),str) and o[k].split()[-1:] and k=='player_team':
            for z in name:
              if z.split()[-1]==o[k].split()[-1]:o[k]=name[z]
        who=o.get('description') or (o['name'] if m['key'] in('player_1st_td','player_anytime_td') else None)
        if who and o['name'] not in name.values() and m['key'].startswith('player'):
          n=M.get(key(who))
          if not n:continue
          if o.get('description'):o['description']=n
          else:o['name']=n
        if isinstance(o.get('price'),(int,float)) and abs(o['price'])>=100:
          z=(who,m['key'],m.get('period'),o.get('point'));e=dl.setdefault(z,rnd.gauss(0,.035));u=o['name'] in('Under','No') or o.get('side')=='away';o['price']=am(min(.97,max(.03,ip(o['price'])+(-e if u else e))))
        K.append(o)
      m['outcomes']=K
  d.update(id=f'T{i}',away_team=name[sa],home_team=name[sh],commence_time=t);return d
def day(D,out):
  import os;os.makedirs(O+out,exist_ok=True);rnd=random.Random(D);n=0;F=[]
  U='/tmp/lkw/odds-1.json','/tmp/lkw/odds-2.json','/home/claude/t/runt/work/odds-32699.json','/home/claude/t/runt/work/odds-32700.json'
  G=gm[(gm.season==2026)&(gm.gameday==D)].sort_values(['gametime','game_id'])
  for j,g in enumerate(G.itertuples()):
    t=pd.Timestamp(f'{D} {g.gametime}',tz='America/New_York').tz_convert('UTC').strftime('%Y-%m-%dT%H:%M:%SZ');real=next((u for u in U if [NFLT[json.load(open(u))[k].split()[-1]] for k in('away_team','home_team')]==[g.away_team,g.home_team]),None)
    if real:d=json.load(open(real));d['commence_time']=t;d['id']=f'T{n}'
    else:d=clone(U[j%4],'nfl',g.away_team,g.home_team,t,n,rnd)
    F.append(d);n+=1
  x=box[box.game_date.astype(str).str[:10]==D].drop_duplicates('game_id')
  for g in x.sort_values('game_id').itertuples():
    A,H=(g.opponent_team_abbreviation,g.team_abbreviation) if g.home_away=='home' else (g.team_abbreviation,g.opponent_team_abbreviation);t=pd.Timestamp(str(g.game_date_time)).tz_convert('UTC').strftime('%Y-%m-%dT%H:%M:%SZ')
    F.append(clone(['/home/claude/t/runt/work/odds-129671.json','/tmp/eng/odds-3.json'][n%5==4],'nba',A,H,t,n,rnd));n+=1
  for i,d in enumerate(F):json.dump(d,open(f'{O}{out}/odds-{i}.json','w'))
  print(D,'NFL',len(G),'NBA',len(x),'first',min(d['commence_time'] for d in F),'last',max(d['commence_time'] for d in F))
if __name__=='__main__':day('2026-12-27','d27');day('2026-12-28','d28');day('2026-12-20','d20')
