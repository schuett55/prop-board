"""See CORRECTION.md, written before the run. Totals only. Uses the math of curves.py unchanged"""
import os,sys,subprocess,pickle,collections,math,tempfile,secrets,statistics as st
import curves as c
HEAD='''
import pickle,collections,os
OUT=[];CT=collections.Counter()
def add(r,ok,val,kw):
  g,d,rows=r;K=collections.defaultdict(lambda:dict(two=collections.defaultdict(dict),one=collections.defaultdict(dict),lone=collections.defaultdict(dict)))
  for b,mk,p,pt,o,u in rows:
    if b in('underdog','kalshi','polymarket','polymarket_us','prizepicks') or '@' in mk or 'td' in mk or not mk.startswith('player_') or pt is None or not pt%1 or o is None:continue
    w=ok(p)
    if not w:CT['price without a player who played']+=1;continue
    b2=GR.get(b,b);k=K[w,mk.rstrip('+')]
    if u is not None:
      if 1<=ip(o)+ip(u)<1.2:k['two'][pt].setdefault(b2,ip(o)/(ip(o)+ip(u)))
    else:k['one' if mk.endswith('+') else 'lone'][pt].setdefault(b2,(ip(o),b=='betmgm'))
  for (w,mk),k in K.items():
    v,how=val(w,mk);CT[how]+=1
    CT['numbers with a real milestone price' if v is not None else 'numbers left out']+=len(k['one'])
    if v is not None:OUT.append(dict(d=d,g=g,p=w,mk=mk,v=v,how=how,**{x:{n:dict(h) for n,h in y.items()} for x,y in k.items()}))
def done(season):
  pickle.dump(dict(token=os.environ['CVTOKEN'],season=season,rows=OUT,counts=dict(CT)),open(os.environ['CVOUT'],'wb'))
'''
NFL='''
exec(open(os.environ['CVHEAD']).read())
import lastyear as LY_
Y=int(os.environ['CVSEASON'])
OF=pd.read_parquet(f'https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_{Y}.parquet');GD=LY_.games().set_index('game_id').gameday.astype(str).str[:10].to_dict()
CO=dict(player_receptions=['receptions'],player_reception_yds=['receiving_yards'],player_reception_targets=['targets'],player_rush_yds=['rushing_yards'],player_rush_attempts=['carries'],player_rush_reception_yds=['rushing_yards','receiving_yards'],player_pass_yds=['passing_yards'],player_pass_attempts=['attempts'],player_pass_completions=['completions'],player_pass_interceptions=['passing_interceptions'],player_pass_rush_yds=['passing_yards','rushing_yards'],player_field_goals_made=['fg_made'],player_extra_points_made=['pat_made'],player_kicking_points=['fg_made','fg_made','fg_made','pat_made'])
ROW={(r['player_id'],GD.get(r['game_id'])):r for r in OF[sorted({'player_id','game_id'}|{x for v in CO.values() for x in v})].to_dict('records')}
RAW=(globals().get('G0') or dict(S=S))['S']
for gid,g in RAW['g'].items():
  if not g.get('r') or 'a' not in g:continue
  A_,H_t=TM.get(g['a'].split()[-1]),TM.get(g['h'].split()[-1]);d=pd.Timestamp(g['t']).tz_convert('America/New_York').strftime('%Y-%m-%d')
  def ok(p):
    w=WHO.get(('nfl',key(p),A_)) or WHO.get(('nfl',key(p),H_t));return w[0] if w and d in PLAY.get(('nfl',w[0]),{}) else None
  def val(w,mk):
    if mk not in CO:return None,'left out: stat we cannot confirm'
    r=ROW.get((w,d))
    if r is not None:
      x=[r[z] for z in CO[mk]]
      if any(z!=z or z is None for z in x):return None,'left out: blank in the official file'
      v=float(sum(x));old=STAT.get(('nfl',mk,w),{}).get(d);CT['official and our own agree' if (old or 0)==v else 'official and our own differ']+=1;CT['of those, we had scored a missing stat as 0']+=old is None and v!=0;return v,'official'
    if (PLAY['nfl',w][d][2] or (0,0))[0]>0 and not any(z in('fg_made','pat_made') for z in CO[mk]):return 0.,'zero, had a snap'
    return None,'left out: no row and no snap'
  add((gid,d,g['r']),ok,val,0)
done(Y);sys.exit()
'''
NBA='''
import os
s=open('nbastudy.py').read();exec(compile(s[:s.index("lt=lambda x:math.log(x+.5);dec=")],'nbastudy.py','exec'))
exec(open(os.environ['CVHEAD']).read())
CO=dict(points=['points'],rebounds=['rebounds'],assists=['assists'],threes=['three_point_field_goals_made'],steals=['steals'],blocks=['blocks'],turnovers=['turnovers'],points_rebounds_assists=['points','rebounds','assists'],points_rebounds=['points','rebounds'],points_assists=['points','assists'],rebounds_assists=['rebounds','assists'],blocks_steals=['blocks','steals'])
RW=collections.defaultdict(list);NM=[z for z in sorted({x for v in CO.values() for x in v})]
for r in BX[['k','d']+NM].to_dict('records'):RW[r['k'],r['d']].append(r)
for gid,g in C.items():
  if not g.get('r') or not g.get('t'):continue
  d=pd.Timestamp(g['t']).tz_convert('America/New_York').strftime('%Y-%m-%d')
  def ok(p):
    q=key(p);return q if (q,d) in RW else None
  def val(w,mk):
    if mk[7:] not in CO:return None,'left out: stat we cannot confirm'
    if len(RW[w,d])!=1:return None,'left out: two players by that name'
    x=[pd.to_numeric(RW[w,d][0][z],errors='coerce') for z in CO[mk[7:]]]
    return (None,'left out: blank in the box score') if any(z!=z for z in x) else (float(sum(x)),'box score')
  add((gid,d,g['r']),ok,val,0)
done('nba')
'''
HOOK="exec(open(os.environ['CVBODY']).read(),{**globals(),**locals()})\n"  # one name space, so the helpers see everything
class Bad(Exception):pass
def load(f,token,season,code,least=1000):
  if code!=0:raise Bad(f'{season}: extraction ended with an error')
  if not os.path.exists(f):raise Bad(f'{season}: no file')
  z=pickle.load(open(f,'rb'))
  if z.get('token')!=token:raise Bad(f'{season}: file from another run')
  if z.get('season')!=season:raise Bad(f'{season}: file is for {z.get("season")}')
  if len(z['rows'])<least:raise Bad(f'{season}: only {len(z["rows"])} rows')
  return z
def pull(season):
  D=tempfile.mkdtemp(prefix='cv');t=secrets.token_hex(8);f=D+'/out.pkl';open(D+'/head.py','w').write(HEAD);env=dict(os.environ,CVSEASON=str(season),CVHEAD=D+'/head.py',CVOUT=f,CVTOKEN=t)
  if season=='nba':open('cv2nba_.py','w').write(NBA);r=subprocess.run([sys.executable,'cv2nba_.py'],env=env,capture_output=True,text=True)
  else:open(D+'/body.py','w').write(NFL);open('/tmp/exphook.py','w').write(HOOK);env['CVBODY']=D+'/body.py';r=subprocess.run([sys.executable,'rulecheck.py',str(season)],env=dict(env,EXP='1'),capture_output=True,text=True)
  try:return load(f,t,season,r.returncode)
  except Bad as e:raise Bad(str(e)+' | '+r.stderr.strip().splitlines()[-1][:160] if r.stderr.strip() else str(e))
def under(T,h,D):
  O=[x for x in c.ones(D) if .1<=x[1]<.3]
  if len(O)<300:return print(f'CV3 {T} {h}: {len(O)} too few') or None
  m=st.mean(x[2]-x[1] for x in O);(l,u),n=c.rng([(x[0],x[2]-x[1]) for x in O]);print(f'CV3 {T} {h}: overs said 10 to 30%: {len(O)}, {n} days, said {100*st.mean(x[1] for x in O):.1f} hit {100*st.mean(x[2] for x in O):.1f}, miss {100*m:+.1f} [{100*l:+.1f} {100*u:+.1f}]');return m<=-.01 and u<0
def cover(T,h,D):
  a=b=both=na=0
  for r in D:
    m=set(c.mix(r));z=c.curve(r);k=set(z[1]) if z else set();na+=z is None and bool(m);a+=len(m);b+=len(k);both+=len(m&k)
  print(f'CV4 {T} {h}: bets {len(D)}, numbers priced now {a}, matched {b}, both {both}; bets with a price now but no center number {na}')
def gaps(T,D):
  g=[]
  for r in D:
    for n,h in r['two'].items():
      o=r['one'].get(n,{})
      if len(h)>=3 and len(o)>=3:t=st.median(h.values());g.append((t,st.median(c.cut(x) for x in o.values())-t))
  if len(g)<60:return print(f'CV5 {T}: {len(g)} too few')
  f=lambda q:f"{len(q)}: middle {100*st.median(x for _,x in q):+.1f}, typical {100*st.median(abs(x) for _,x in q):.1f}, over 5 points {100*st.mean(abs(x)>.05 for _,x in q):.1f}%";print(f'CV5 {T} one sided minus two sided',f(g))
  for a,b in((.1,.3),(.3,.5),(.5,.7),(.7,.9)):
    q=[x for x in g if a<=x[0]<b]
    if len(q)>=60:print(f'CV5   {a}-{b}',f(q))
def main():
  Z={s:pull(s) for s in(2026,'nba')};S={}
  for s,z in Z.items():
    R=[r for r in z['rows'] if r['d']!='2026-10-04'];print('CV0',s,'rows',len(R),'newest',max(r['d'] for r in R),z['counts']);print('CV0',s,'numbers at 3+ books: real milestones',sum(len(h)>=3 for r in R for h in r['one'].values()),'| plain Overs without an Under, not used',sum(len(h)>=3 for r in R for h in r['lone'].values()),'| single prices',sum(len(h) for r in R for h in r['one'].values()),sum(len(h) for r in R for h in r['lone'].values()));S[s]=R
  F=S[2026];N=[r for r in F if r['how']!='zero, had a snap'];B=S['nba'];d=sorted({r['d'] for r in B});m=d[len(d)//2];H=[('first half',[r for r in B if r['d']<m]),('second half',[r for r in B if r['d']>=m])]
  E=[('2025',[]),('2026',F)]
  for T,X in(('NFL',E),('NBA',H)):c.test1(T,X)
  both=lambda R:[dict(r,one={n:{**r['lone'].get(n,{}),**r['one'].get(n,{})} for n in set(r['one'])|set(r['lone'])}) for r in R]
  print('CV3 for comparison, plain Overs put back in, results corrected');under('NFL','2026',both(F));[under('NBA',h,both(D)) for h,D in H];print('CV3 the rule, real milestones only')
  V=[under('NFL','2026',F),under('NFL','2026, filled in zeros left out',N)]+[under('NBA',h,D) for h,D in H];print('CV3 LIKELY UNDER FINDING','SURVIVES' if all(V) else 'DOES NOT SURVIVE',V)
  cover('NFL','2026',F);[cover('NBA',h,D) for h,D in H];gaps('NFL',F);gaps('NBA',B)
  for T,X in(('NFL',E),('NBA',H)):c.test2(T,X)
if __name__=='__main__':
  try:main()
  except Bad as e:print('CV STOPPED, no result:',e);sys.exit(1)
