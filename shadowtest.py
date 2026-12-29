"""Checks for shadow.py with made-up players and a pretend clock. No network, no real picks. python shadowtest.py"""
import os,random,itertools,collections
os.environ.update(PROPLINE_KEY='x',BOARD_PASS='testtesttest1',SHADOW_LOCAL='1')
import shadow as S
rnd=random.Random(1);MK=['player_rush_yds','player_reception_yds','player_receptions','player_pass_yds','player_rush_attempts']
def pool(n,games,hot):
  o=[]
  for i in range(n):
    g=f'A{i%games}@B{i%games}';f=round(rnd.uniform(.47,.56)+(.03 if i<hot else 0),3);o.append(dict(p=f'P{i}',pid=f'id{i}',t=g.split('@')[i//games%2],g=g,m='x',mk=MK[i%5],l=20.5+i,s='u' if i%2 else 'o',x=round(rnd.uniform(.95,1.04),2),f=f,n=5,gdp=False,gds=False,gdm=False))
  return o
for t in range(12):
  L=pool(rnd.choice([8,20,60]),rnd.choice([1,2,6,13]),rnd.choice([0,6,15]));live=[dict(size=z,legs=[dict(L[(k*3+j)%len(L)]) for j in range(n)],prob=.1,pay=5) for k,(z,n) in enumerate(((103,3),(104,4),(9,3)))]
  out,info=S.build(L,live);C=[s for s in out if s['kind']=='Core'];cnt=collections.Counter(S.who(l) for s in out if not s.get('study') for l in s['legs'])
  assert not cnt or max(cnt.values())<=2,'cap';assert all(s['ev']>0 for s in C),'gate';assert all(len({l['g'] for l in s['legs']})==len(s['legs']) for s in out if s['kind'].startswith('Core')),'games'
  assert all(len({S.lid(l) for l in a['legs']}&{S.lid(l) for l in b['legs']})<=1 for a,b in itertools.combinations(C,2)),'overlap';assert all(abs(s['ev']-(S.prod(l['f'] for l in s['legs'])*S.STD[len(s['legs'])]*S.prod(l['x'] for l in s['legs'])-1))<1e-3 for s in C),'ev'
  assert max(collections.Counter(len(s['legs']) for s in C).values(),default=0)<=2 and all(len(s['legs']) in(2,3,4) for s in C)
  assert not(info['games']==1 and C)
# the best board is really the best: small pool, checked by trying every pair of slips
S.SIZES=(2,);L=pool(7,4,7);got,_=S.optimize(L);P=[l for l in L if S.core(l)];A=[(a,b) for a,b in itertools.combinations(P,2) if a['g']!=b['g'] and S.ev([a,b])>0];b=max((S.ev(x)+S.ev(y) for x,y in itertools.combinations(A,2)),default=0);assert abs(sum(S.ev(x) for x in got)-b)<1e-6,(sum(S.ev(x) for x in got),b);S.SIZES=(2,3,4)
assert [S.rescue(dict(mk=m,s=s)) for m,s in(('player_rush_yds','o'),('player_rush_yds','u'),('player_receptions@q1','o'),('player_kicking_points','o'),('player_anytime_td','o'))]==['','under','quarter or half line','kicker or defense','']
# a pretend Sunday: three kickoffs, a board every hour plus the extra ones, one group where the fresh board never came
T=S.TSV('2027-01-03T18:00:00Z');KO={'A0@B0':T,'A1@B1':T,'A2@B2':T,'A3@B3':T+11100,'A4@B4':T+12300,'A5@B5':T+26400};B0=pool(60,6,15);made=[T-7200,T-4800,T-2400,T+3600,T+7200,T+8700,T+21600]
rows=lambda now:[dict(p=l['p'],t=l['t'],g=l['g'],d='2027-01-03',m=l['mk'][7:],l=l['l'],f=l['f'] if l['s']=='o' else round(1-l['f'],3),n=5,om=l['x'],um=l['x'],gdp='u' if i%7==0 else '') for i,l in enumerate(B0) if KO[l['g']]>now]
clock=[T-5400];lines=lambda:[dict(date='2027-01-03',sport='nfl',player=l['p'],pid=l['pid'],market=l['mk'],line=str(l['l']),fair=str(l['f'] if l['s']=='o' else round(1-l['f'],3)),om=str(l['x']),um=str(l['x']),books='5',res=str(l['l']+rnd.choice([-3,3]))) for l in B0]
def look():
  at=max(m for m in made if m<=clock[0]);return at,dict(sports=dict(nfl=dict(games=[dict(k=k,t=S.iso(t)) for k,t in KO.items() if t>at],rows=rows(at))))
live=[dict(sport='nfl',date='2027-01-03',size=z,legs=[dict(B0[k+j*7]) for j in range(n)]) for k,(z,n) in enumerate(((3,3),(4,4),(5,5),(103,3),(9,3)))]
S.roles=lambda *a:{};G={};c={}
close=lambda g:{f"{l['pid']}|{l['mk']}":[l['l'],round((l['f'] if l['s']=='o' else 1-l['f'])+.01,4),l['x'],l['x'],5] for l in B0 if l['g'] in g}
if os.path.exists(S.F):os.remove(S.F)
log=[]
while True:
  a=len(str(G));n=S.tick(G,clock[0],look,lambda:(live,lines()),close,c)
  if n is None:break
  clock[0]+=n
D=G['2027-01-03'];print({k:(round((S.TSV(k)-S.TSV(v['at']))/60),v['stale'],round(v['age']/60)) for k,v in D['alert'].items()},'closing',{k:len(v) for k,v in D['close'].items()})
assert len(D['alert'])==3 and len(D['close'])==3 and all(D['close'].values());assert all(18<=(S.TSV(k)-S.TSV(v['at']))/60<=45 for k,v in D['alert'].items());assert [v['stale'] for v in D['alert'].values()]==[False,False,True],[v['age'] for v in D['alert'].values()]
S.settle(G,lines());assert all(s['res'] for s in D['slips']+D['live']);assert all(l['p_alert'] is not None and l['p_close'] is not None for s in D['slips'] if s['kind']=='Core' for l in s['legs']);S.report(G);os.remove(S.F);print('ALL CHECKS PASS')
