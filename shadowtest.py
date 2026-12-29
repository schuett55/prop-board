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
  L=pool(rnd.choice([8,20,60]),rnd.choice([1,2,6,13]),rnd.choice([0,6,15]));S.mark(L);live=[dict(size=z,legs=[dict(L[(k*3+j)%len(L)]) for j in range(n)],prob=.1,pay=5) for k,(z,n) in enumerate(((103,3),(104,4),(9,3)))]
  out,info=S.build(L,live);C=[s for s in out if s['kind']=='Core'];cnt=collections.Counter(S.who(l) for s in out if not s.get('study') for l in s['legs'])
  assert not cnt or max(cnt.values())<=2,'cap';assert all(l['s']=='u' for s in C for l in s['legs']),'side';assert all(s['ev']>0 for s in C),'gate';assert all(len({l['g'] for l in s['legs']})==len(s['legs']) for s in out if s['kind'].startswith('Core')),'games'
  assert all(len({S.lid(l) for l in a['legs']}&{S.lid(l) for l in b['legs']})<=1 for a,b in itertools.combinations(C,2)),'overlap';assert all(abs(s['ev']-(S.prod(l['f'] for l in s['legs'])*S.STD[len(s['legs'])]*S.prod(l['x'] for l in s['legs'])-1))<1e-3 for s in C),'ev'
  assert max(collections.Counter(len(s['legs']) for s in C).values(),default=0)<=2 and all(len(s['legs']) in(3,4) for s in C)
  assert not(info['games']==1 and C)
# the best board is really the best: small pool, checked by trying every pair of slips
S.SIZES=(2,);S.SCORE='ev';S.SIDES='ou';L=pool(7,4,7);got,_=S.optimize(L);P=[l for l in L if S.core(l)];A=[(a,b) for a,b in itertools.combinations(P,2) if a['g']!=b['g'] and S.ev([a,b])>0];b=max((S.ev(x)+S.ev(y) for x,y in itertools.combinations(A,2)),default=0);assert abs(sum(S.ev(x) for x in got)-b)<1e-6,(sum(S.ev(x) for x in got),b);S.SIZES=(3,4);S.SCORE='risk';S.SIDES='u'
assert [S.rescue(dict(mk=m,s=s)) for m,s in(('player_rush_yds','o'),('player_rush_yds','u'),('player_receptions@q1','o'),('player_kicking_points','o'),('player_anytime_td','o'))]==['','under','quarter or half line','kicker or defense','']
# a pretend Sunday: three kickoffs, a board every hour plus the extra ones, one group where the fresh board never came
T=S.TSV('2027-01-03T18:00:00Z');TOT=collections.defaultdict(lambda:45.5);KO={'A0@B0':T,'A1@B1':T,'A2@B2':T,'A3@B3':T+11100,'A4@B4':T+12300,'A5@B5':T+26400};B0=pool(60,6,15);made=[T-7200,T-4800,T-2400,T+3600,T+7200,T+8700,T+21600]
rows=lambda now:[dict(p=l['p'],t=l['t'],g=l['g'],d='2027-01-03',m=l['mk'][7:],l=l['l'],f=l['f'] if l['s']=='o' else round(1-l['f'],3),n=5,om=l['x'],um=l['x'],gdp='u' if i%7==0 else '') for i,l in enumerate(B0) if KO.get(l['g'],0)>now]+[dict(p='T '+g,t=g.split('@')[1],g=g,d='2027-01-03',m='Total',l=TOT[g],f=.5,n=9,om=1.0,um=1.0,tm=1) for g in KO if KO[g]>now]
clock=[T-5400];lines=lambda:[dict(date='2027-01-03',sport='nfl',player=l['p'],pid=l['pid'],market=l['mk'],line=str(l['l']),fair=str(l['f'] if l['s']=='o' else round(1-l['f'],3)),om=str(l['x']),um=str(l['x']),books='5',res=str(l['l']+rnd.choice([-3,3]))) for l in B0]+[dict(date='2027-01-03',sport='nfl',game=g,player='T '+g,pid=g.split('@')[1],market='totals',line=str(TOT[g]),line0='43.5',fair='0.5',om='1.0',um='1.0',books='9',res='40') for g in KO]
def look():
  at=max(m for m in made if m<=clock[0]);return at,dict(sports=dict(nfl=dict(games=[dict(k=k,t=S.iso(t)) for k,t in KO.items() if t>at],rows=rows(at))))
live=[dict(sport='nfl',date='2027-01-03',size=z,legs=[dict(B0[k+j*7]) for j in range(n)]) for k,(z,n) in enumerate(((3,3),(4,4),(5,5),(103,3),(9,3)))]
S.roles=lambda *a:{};G={};c={}
close=lambda g:{f"{l['pid']}|{l['mk']}":[l['l'],round((l['f'] if l['s']=='o' else 1-l['f'])+.01,4),l['x'],l['x'],5] for l in B0 if l['g'] in g}|{x.split('@')[1]+'|totals':[42.0 if x=='A1@B1' else 45.5,.5,1,1,9] for x in g}
if os.path.exists(S.F):os.remove(S.F)
log=[]
while True:
  a=len(str(G));n=S.tick(G,clock[0],look,lambda:(live,lines()),close,c)
  if n is None:break
  clock[0]+=n
D=G['2027-01-03'];assert 'waiting' not in D and not D['blocked'] and S.TSV(D['locked'])-S.TSV(D['board_at'])<=1200 and D['early'];print('early',{k:len(v['w']) for k,v in D['early'].items()},'held',D['pool']['held'],D['pool']['new'],D['pool']['faded_out'],end=' ');print({k:(round((S.TSV(k)-S.TSV(v['at']))/60),v['stale'],round(v['age']/60)) for k,v in D['alert'].items()},'closing',{k:len(v) for k,v in D['close'].items()})
assert len(D['alert'])==3 and len(D['close'])==3 and all(D['close'].values());assert all(18<=(S.TSV(k)-S.TSV(v['at']))/60<=45 for k,v in D['alert'].items());assert [v['stale'] for v in D['alert'].values()]==[False,False,True],[v['age'] for v in D['alert'].values()]
S.settle(G,lines());assert all(s['res'] for s in D['slips']+D['live']);assert all(l['p_alert'] is not None and l['p_close'] is not None for s in D['slips'] if s['kind']=='Core' for l in s['legs']);S.report(G);os.remove(S.F);

# an old board: the fresh one never comes before the first kickoff, so Core has to stay empty. Then one that comes late but in time
def day_(made_):
  global made
  made=made_;clock[0]=T-4300;G={};c={}
  while True:
    n=S.tick(G,clock[0],look,lambda:(live,lines()),close,c)
    if n is None or clock[0]>T:break
    clock[0]+=n
  if os.path.exists(S.F):os.remove(S.F)
  return G['2027-01-03']
D=day_([T-5000]);assert D['blocked'] and not any(s['kind'].startswith('Core') for s in D['slips']) and D['live'];D=day_([T-5000,T-1000]);assert not D['blocked'] and any(s['kind']=='Core' for s in D['slips']) and S.TSV(D['locked'])>=T-1000
# no price = never on Core and never guessed; 15%+ = held out; faded = held out
b=dict(p='a',pid='a',t='X',g='A@X',mk='player_rush_yds',l=40.5,s='u',x=1.0,f=.55,n=5);assert S.core(b) and not S.core(dict(b,x=None)) and S.quoted([b,dict(b,x=None)]) is None and S.ev([b,dict(b,x=None)]) is None
L=S.mark([dict(b),dict(b,f=.63),dict(b,pid='c'),dict(b,pid='d',f=.50),dict(b,pid='e')],{'A@X':{'a|player_rush_yds|40.5|u':1.0,'d|player_rush_yds|40.5|u':.99,'c|player_rush_yds|40.5|u':.92}});assert [bool(l.get('odd')) for l in L]==[False,True,False,False,False] and [l.get('held') for l in L]==['held','held','new','faded',None] and [S.core(l) for l in L]==[True,False,True,False,True],[(l.get('odd'),l.get('held')) for l in L]
S.slipof('Hail Mary',[dict(b,x=None),b]);

C=[l for s in D['slips'] if s['kind']=='Core' for l in s['legs']]
G2={'2027-01-03':D};D['close']={'x':close(set(KO))};S.settle(G2,lines());assert C and all(l['tot_move']==(-1.5 if l['g']=='A1@B1' else 2.0) for l in C),[(l['g'],l['tot_move']) for l in C];S.totals(G2)
# small slates, a kickoff that moves, and a build that keeps failing: waiting always clears and the log still finishes
ALL=dict(KO)
for n in(1,2):
  KO.clear();KO.update(dict(list(ALL.items())[:n]))
  D=day_([T-7200,T-4800,T-2400]);assert 'waiting' not in D and 'slips' in D and not any(s['kind'] in('Core','Core, no gate','Core, overs too') for s in D['slips']) and D['close'],n
KO.update(ALL)
two=dict(list(ALL.items())[:2]);KO.clear();KO.update(two);made=[T-7200,T-4800,T-2400,T-600,T+1200];clock[0]=T-4300;G={};c={};k=0
while True:
  n=S.tick(G,clock[0],look,lambda:(live,lines()),close,c);k+=1
  if G['2027-01-03'].get('waiting') and KO['A0@B0']==T:KO['A0@B0']=KO['A1@B1']=T+3000  # both games pushed back 50 minutes right as it starts to wait
  if n is None:break
  clock[0]+=n;assert k<2000,'never finished'
assert 'waiting' not in G['2027-01-03'] and 'slips' in G['2027-01-03'];KO.clear();KO.update(ALL)
b_=S.build
def boom(*a):raise ValueError
S.build=boom;made=[T-7200,T-4800,T-2400];clock[0]=T-4300;G={};c={};k=0
while True:
  k+=1;assert k<2000,'never finished'
  try:n=S.tick(G,clock[0],look,lambda:(live,lines()),close,c)
  except ValueError:n=60
  if n is None or clock[0]>T:break
  clock[0]+=n
assert 'waiting' not in G['2027-01-03'] and G['2027-01-03']['failed'] and G['2027-01-03']['close'];S.build=b_;S.settle(G,lines());S.report(G)
if os.path.exists(S.F):os.remove(S.F)
print('ALL CHECKS PASS')
