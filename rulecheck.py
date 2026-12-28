"""Do our football rules and slips hold on seasons they were never found on? Runs the same season test on last season's closing lines (EndzoneAPI, lastyear.py). 2026 is our own saved season with its thin games filled in. Totals only. python rulecheck.py 2025|2024|2026"""
import os,sys,shutil,types,subprocess
Y=int(sys.argv[1]);H0=os.path.dirname(os.path.abspath(__file__));W=f'/tmp/rc{Y}'
if os.environ.get('RC')!='1':  # work in a copy, with the stats of that season
  shutil.rmtree(W,ignore_errors=True);shutil.copytree(H0,W,ignore=shutil.ignore_patterns('.git','work','studywork','site'))
  e=open(W+'/engine.py').read();a='NFLY=y if mo>=8 else y-1';assert e.count(a)==1;open(W+'/engine.py','w').write(e.replace(a,f'NFLY={Y}'))
  sys.exit(subprocess.run([sys.executable,'rulecheck.py',str(Y)],cwd=W,env=dict(os.environ,RC='1')).returncode)
import collections,pandas as pd,lastyear as LY
import past as PAST
OURS=PAST.load();E=LY.load();G=LY.games().set_index('game_id');BK={'hardrockbet':'hardrock','espnbet':'thescorebet'};MK={'player_pass_longest_completion':'player_longest_completion'}
def rows_(v):return [[BK.get(b,b),MK.get(m,m),n,l if l is not None else (.5 if 'td' in m else None),o,u] for p,n,m,b,l,o,u,t in v if m!='player_tds_over' and b and m and n and o is not None]
def iso(g):return pd.Timestamp(f'{g.gameday} {g.gametime if isinstance(g.gametime,str) else "13:00"}').tz_localize('America/New_York').tz_convert('UTC').strftime('%Y-%m-%dT%H:%M:%SZ')
S_={}
if Y==2026:
  S_={k:dict(v,r=list(v['r'])) for k,v in OURS['g'].items() if v.get('r')};IX={(v['a'].split()[-1],v['h'].split()[-1]):[] for v in S_.values()}
  for k,v in S_.items():IX[v['a'].split()[-1],v['h'].split()[-1]].append(k)
  add=0
  for i,v in E.items():
    if i[:4]!='2026':continue
    g=G.loc[i];K=[k for k in IX.get((LY.NICK[g.away_team],LY.NICK[g.home_team]),[]) if abs((pd.Timestamp(S_[k]['t'][:10])-pd.Timestamp(g.gameday)).days)<=1]
    if K:
      have=collections.Counter(b for b,m,*_ in S_[K[0]]['r']);S_[K[0]]['r']+=[x for x in rows_(v) if have[x[0]]<30];add+=1
  print('RC filled',add)
else:
  for i,v in E.items():
    if i[:4]==str(Y):g=G.loc[i];S_[i]=dict(t=iso(g),a='x '+LY.NICK[g.away_team],h='x '+LY.NICK[g.home_team],r=rows_(v))
print('RC',Y,'games',len(S_))
m=types.ModuleType('past');m.load=lambda:dict(ids=[],g=S_);sys.modules['past']=m
T=open('twoleg.py').read();a="""  VER=[('now',{})""";assert T.count(a)==1
BODY='''  import random as RN_,os
  rnd=RN_.Random(3);U=collections.defaultdict(list);U0=[q for v in D.values() for q in v]
  def show(n,f,least=40):
    G_=collections.defaultdict(list)
    for r in U0:
      if f(r):G_[r['g'],r['p'],r['mk'],r['s']].append(r)
    v=[(k[0],st.mean(r['y'] for r in z),st.mean(1/r['dec'] for r in z),st.mean(r['f'] for r in z),st.mean(r['y']*r['dec'] for r in z),z[0]['d']) for k,z in G_.items()]
    if len(v)<least:return print(f"  RC {YR} RULE {n:46} few ({len(v)})")
    C=collections.defaultdict(lambda:[0,0]);[(C[x[0]].__setitem__(0,C[x[0]][0]+x[4]),C[x[0]].__setitem__(1,C[x[0]][1]+1)) for x in v];c=list(C.values())
    b=sorted((lambda s:sum(p for p,_ in s)/sum(q for _,q in s))(rnd.choices(c,k=len(c))) for _ in range(400));h=lambda t:(lambda q:f"{st.mean(x[4] for x in q):.2f}" if len(q)>19 else 'few')([x for x in v if (x[5]<MID)==t])
    print(f"  RC {YR} RULE {n:46} bets {len(v):5} said {100*st.mean(x[3] for x in v):.1f} needed {100*st.mean(x[2] for x in v):.1f} hit {100*st.mean(x[1] for x in v):.1f} back {st.mean(x[4] for x in v):.2f} [{b[20]:.2f} to {b[-21]:.2f}] halves {h(True)} {h(False)}")
  R3=lambda r:r['mk'] in('player_rush_yds','player_rush_attempts','player_rush_longest');o_=OV;u_=lambda r:not OV(r)
  exec(open('/tmp/exphook.py').read()) if os.environ.get('EXP') else None
  show('all overs',o_);show('all unders',u_)
  for s,f in(('overs',o_),('unders',u_)):
    show(f'{s} worth .95+ on price',lambda r:f(r) and r['raw']>=.95);show(f'{s} worth .91 to .95',lambda r:f(r) and .91<=r['raw']<.95);show(f'{s} worth under .91',lambda r:f(r) and r['raw']<.91)
  show('rushing OVER, top 8 run defense',lambda r:o_(r) and r['ru']);show('rushing UNDER, top 8 run defense',lambda r:u_(r) and r['ru']);show('rushing UNDER, top 4',lambda r:u_(r) and R3(r) and (r['rk'] or 0)>=29);show('rushing UNDER, everyone else',lambda r:u_(r) and R3(r) and r['rk'] and not r['ru']);show('rushing OVER, everyone else',lambda r:o_(r) and R3(r) and r['rk'] and not r['ru'])
  for k in('yds','attempts','longest'):show(f'  under, top 8, {k}',lambda r:u_(r) and r['ru'] and r['mk'].endswith(k))
  ry=lambda r:r['mk']=='player_reception_yds'
  show('cold receiving yards OVER',lambda r:o_(r) and r['cold']);show('cold receiving yards UNDER, our rule',lambda r:u_(r) and r['cu']);show('cold UNDER, none of last 3',lambda r:u_(r) and r['cold'] and not r['cu']);show('receiving yards UNDER, not cold',lambda r:u_(r) and ry(r) and not r['cold'])
  show('yards OVER, line under 20',lambda r:o_(r) and r['sml']);show('yards OVER, line 20+',lambda r:o_(r) and 'yds' in r['mk'] and r['l']>=20);show('OVER paying more than 1.95x',lambda r:o_(r) and r['hi']);show('OVER paying 1.95x or less',lambda r:o_(r) and not r['hi'])
  show('share trap OVER',lambda r:o_(r) and r['tp']);show('hardly runs it, rush yards OVER',lambda r:o_(r) and r['few']);show('star catches OVER, 5.5+',lambda r:o_(r) and r['mk']=='player_receptions' and r['l']>=5.5);show('pass yards OVER worth .95+',lambda r:o_(r) and r['mk']=='player_pass_yds' and r['raw']>=.95);show('pass yards OVER, all',lambda r:o_(r) and r['mk']=='player_pass_yds')
  mine=set()
  for q in D.values():
    for r in pool_(q,0)[0]:
      if r['v']>=.95:mine.add((r['b'],r['g'],r['p'],r['mk'],r['s']))
  show('OUR LIST overs, .95+ after every rule',lambda r:o_(r) and (r['b'],r['g'],r['p'],r['mk'],r['s']) in mine);show('OUR LIST unders, .95+ after every rule',lambda r:u_(r) and (r['b'],r['g'],r['p'],r['mk'],r['s']) in mine)
  gm=collections.defaultdict(set)
  for k,q in D.items():gm[k[0]]|={r['g'] for r in q}
  PF_={2:1.0,3:.994,4:.981,5:.875}
  def slip(n,f):
    by=collections.defaultdict(list)
    for k,q in D.items():
      L=f(k,q)
      if L:by[k[0]].append((int(all(r['y'] for r in L)),PF_[len(L)]*math.prod(r['dec'] for r in L),sum(r['y'] for r in L)/len(L)))
    ds=sorted(by)
    if len(ds)<8:return print(f"  RC {YR} SLIP {n} few")
    m=lambda g,z:st.mean(st.mean(g(x) for x in by[d]) for d in z);bk=lambda z:f"{m(lambda x:x[0]*x[1],z):.2f}" if len(z)>2 else 'few';B=sorted((lambda s:m(lambda x:x[0]*x[1],s))(rnd.choices(ds,k=len(ds))) for _ in range(300));run=[]
    for _ in range(1000):
      t=c=mx=0
      for d in ds:x=rnd.choice(by[d]);t+=3*(x[0]*x[1]-1);c=0 if x[0] else c+1;mx=max(mx,c)
      run.append((t,mx))
    a=sorted(x[0] for x in run)
    print(f"  RC {YR} SLIP {n:34} days {len(ds):2} legs hit {100*m(lambda x:x[2],ds):.1f} pays {m(lambda x:x[1],ds):4.1f}x won {100*m(lambda x:x[0],ds):4.1f}% back {bk(ds)} [{B[15]:.2f} to {B[-16]:.2f}] halves {bk([d for d in ds if d<MID])} {bk([d for d in ds if d>=MID])} | 2+ games {bk([d for d in ds if len(gm[d])>1])} | $3 a day {a[500]:+.0f} (bad {a[100]:+.0f} good {a[900]:+.0f}) cold {sorted(x[1] for x in run)[500]}")
  top=lambda P,z:(shuf(sorted(P,key=lambda r:-r['v']),z) or [None])[0]
  for oo in(0,1):
    for z in(2,3,4,5):slip(f"app today, {z} legs, {'overs only' if oo else 'both types'}",lambda k,q:(build(q,z,oo,top=1) or [None])[0])
  for z in(3,4):
    slip(f'price only, no rules, {z} legs, both',lambda k,q:top([dict(r,v=r['raw']) for r in q],z));slip(f'price only, no rules, {z} legs, overs',lambda k,q:top([dict(r,v=r['raw']) for r in q if OV(r)],z));slip(f'random, no rules, {z} legs, both',lambda k,q:top([dict(r,v=1+r['rnd']) for r in q],z))
  sys.exit()
'''
YR=Y;os.chdir(W);sys.argv=['twoleg.py','season'];T=T.replace("NEW='''\n","NEW='''\nYR="+str(Y)+"\n",1).replace(a,BODY.replace('\\','\\\\')+a)
exec(compile(T,W+'/twoleg.py','exec'),dict(__name__='__main__',__file__=W+'/twoleg.py'))
