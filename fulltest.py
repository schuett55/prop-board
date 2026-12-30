"""The football beta on whole past Sundays (Underdog's own numbers), with the beta's own checks and the touch test in Safari's engine. Saved data only, counts only."""

import os,sys,json,io,pickle,collections,statistics as st,contextlib,hashlib,re,subprocess,time
import pandas as pd
SP='nfl';HERE=os.getcwd();OUT='/tmp/out/research9';os.makedirs(OUT,exist_ok=True)
ENG=open('engine.py').read();ns={};exec(ENG[ENG.index('\nLAB={'):ENG.index('\nTEAM={')],ns);LAB=ns['LAB']
LAB_=lambda sp,m:LAB[sp].get(m) or (lambda b,e:{'q1':'1Q ','h1':'1H '}[e]+LAB[sp][b])(*m.split('@'))
TAX={'player_pass_rush_yds':-.042,'player_reception_longest':-.04,'player_solo_tackles':-.036,'player_rush_yds':-.031,'player_rush_longest':-.03,'player_rush_attempts':-.03,'player_rush_reception_yds':-.02,'player_pass_interceptions':-.02,'player_pass_attempts':-.019,'player_extra_points_made':-.018,'player_pass_completions':-.017,'player_reception_yds':-.017,'player_tackles_assists':-.014,'player_longest_completion':-.008,'player_receptions':-.005,'player_assists':0,'player_field_goals_made':.008,'player_kicking_points':.014,'player_pass_yds':.014}
TAXE={'player_reception_yds@h1':-.043,'player_rush_yds@h1':-.043,'player_rush_yds@q1':-.044,'player_pass_yds@q1':-.04,'player_receptions@q1':0,'player_reception_yds@q1':0}
tax=lambda m:TAXE[m] if m in TAXE else min(-.0165,TAX.get(m.split('@')[0],0)) if '@' in m else TAX.get(m,-.0165)
ip=lambda a:100/(a+100) if a>0 else -a/(-a+100)
UM={k:sorted((ip(int(a)),v) for a,v in m.items() if v) for k,m in json.load(open('udmap.json')).items()}
def pay(po,pu,s):  # a slip leg's payout from both sides' prices (as chances with the cut in): 1.87x near even, else the table read off Underdog on Dec 27, 2026. AN ESTIMATE
  q=po/(po+pu);return 1.87 if abs(q-.5)<=.0225 else 1.87*min(UM[s],key=lambda z:abs(z[0]-(po if s=='o' else pu)))[1]
B=collections.defaultdict(dict)  # (sample, day, source) -> (game, player, bet) -> row
def put(sample,d,b,g,t,p,pos,mk,l,f,n,po,pu,xo,xu,yo,rk,h,withheld,**kw):
  if not l%1:return
  lg=[l+1]*round(10*h)+[l-1]*(10-round(10*h)) if h is not None else []
  r=dict(g=str(g),p=str(p),t=t,o='',pos=pos or '',m=LAB_(SP,mk),mk=mk,l=l,f=round(f,4),n=n,om=round(xo/1.87,4),um=round(xu/1.87,4),lg=lg,rk=int(rk) if rk else None,d=d,yo=int(yo),wh=withheld,**{k:v for k,v in kw.items() if v})
  if SP=='nfl':
    r['ns']=1;r['tx']=tax(mk);r['fah']=round(min(.98,max(.02,r['f']+tax(mk)/2)),4);r['faf']=round(min(.98,max(.02,r['f']+tax(mk))),4)
    if po/(po+pu)<.425:r['lc']=1
  if '@' in mk:r['pd']=mk.split('@')[1]
  B[sample,d,b].setdefault((str(g),str(p),mk),r)
if SP=='nfl':
  s=open('sg_nfl.py').read();a="import hist,offs\nhist.main();offs.pull()\n";assert s.count(a)==1;s=s.replace(a,"import hist,offs\n");s=s[:s.index("import pandas as pd,lastyear as LY")]
  with contextlib.redirect_stdout(io.StringIO()):exec(compile(s,'head','exec'),{'__name__':'x','__file__':HERE+'/sg_nfl.py'})
  import lastyear as LY,past
  E=LY.load();GS=LY.games().set_index('game_id');S=past.load();fill=set()
  for i in E:
    if i[:4]=='2026':
      g=GS.loc[i]
      for q,v in S['g'].items():
        if v.get('r') and (v['a'].split()[-1],v['h'].split()[-1])==(LY.NICK[g.away_team],LY.NICK[g.home_team]) and abs((pd.Timestamp(v['t'][:10])-pd.Timestamp(g.gameday)).days)<=1:fill.add(q)
  def feed(sample,R,ud=False,wh=lambda g:False):
    G=collections.defaultdict(dict)
    for r in R:
      if r['n']>=3 and (ud or '@' not in r['mk']):G[r['d'],r['b'],r['g'],r['p'],r['mk'],r['l']][r['s']]=r
    for (d,b,g,p,mk,l),v in G.items():
      if len(v)<2:continue
      o,u=v['o'],v['u']
      try:LAB_('nfl',mk)
      except KeyError:continue
      if ud:
        if not o.get('sx') or not u.get('sx'):continue
        po,pu=1/o['dec'],1/u['dec'];xo,xu=o['sx'],u['sx']
      else:po,pu=1/o['dec'],1/u['dec'];xo,xu=pay(po,pu,'o'),pay(po,pu,'u')
      put(sample,d,b,g,o['t'],p,o['pos'],mk,l,o['f'],o['n'],po,pu,xo,xu,o['y'],o['rk'],o['hh'],wh(g),ru=1 if o['ru'] else 0,cu=1 if u['cu'] else 2 if o['cold'] else 0,tp=1 if o['tp'] else 2 if o.get('few') else 0,sy=1 if '@' not in mk and 'yds' in mk and l<20 else 0)
  for y in(2024,2025,2026):feed(str(y),pickle.load(open(f'/tmp/q{y}.pkl','rb'))[0],wh=(lambda g:True) if y<2026 else (lambda g:g in fill))
  feed('Underdog month',pickle.load(open('/tmp/qm.pkl','rb'))[0],ud=True)
else:
  s=open('bt_nba2.py').read();s=s[:s.index("rnd=random.Random(11);")];G={'__name__':'x','__file__':HERE+'/bt_nba2.py'};av=sys.argv;sys.argv=['x']
  with contextlib.redirect_stdout(io.StringIO()):exec(compile(s,'head','exec'),G)
  # the rest of nbastudy.py that reads Underdog's own month
  X=G.get('X');print('R4 has Underdog rows',X is not None and len(X));sys.argv=av
  for r in G['E']:
    if r['n']>=3 and r['b'] in {'bet99','tonybet','betonlineag','onexbet','stoiximan','superbet_ro'} and r['o'] and r['u']:
      po,pu=1/r['o'],1/r['u'];put('2026-27 season',r['d'],r['b'],r['g'],r['tm'],r['p'],r['pos'],r['mk'],r['l'],r['f'],r['n'],po,pu,pay(po,pu,'o'),pay(po,pu,'u'),r['y'],r['rk'],r['h'],False)
  for r in X or []:
    z=r['seg'][-1];o,u=(z[4] if z[4] is not None else z[2]),(z[5] if z[5] is not None else z[3])
    if not r['f'] or r['n']<3 or o is None or u is None:continue
    po,pu=ip(o),ip(u);put('Underdog month',r['d'],'underdog',r['g'],r['tm'],r['p'],r['pos'],r['mk'],r['l'],r['f'],r['n'],po,pu,pay(po,pu,'o'),pay(po,pu,'u'),r['y'],r['rk'],r['h'],False)
BO=[(k,list(v.values())) for k,v in sorted(B.items())]
for _,R_ in BO:
  for r in R_:
    if '@' not in r['mk'] and not r.get('ru') and r.get('cu')!=1:r['xu']=1 if r['mk'] in('player_rush_attempts','player_pass_attempts') else 0 if r['mk']=='player_pass_interceptions' or r['mk']=='player_receptions' and r['l']<1 else 2
print('R4 boards',collections.Counter(k[0] for k,_ in BO),'nights',{s:len({k[1] for k,_ in BO if k[0]==s}) for s in {k[0] for k,_ in BO}},'lines a board, middle',st.median(len(v) for _,v in BO))

import datetime,random
os.environ['BOARD_PASS']='practice-only-pass';import importlib,common;importlib.reload(common)
D0=dict(games=[],rows=[],gl=[],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None);bad=0
U=sorted([(len({r['g'] for r in R}),k,R) for k,R in BO if k[0]=='Underdog month'],key=lambda x:-x[0]);T=[u for u in U if u[0]>=9][:4]+[u for u in U if u[0]==1][:2]+[u for u in U if u[0]==2][:1]+sorted([(len({r['g'] for r in R}),k,R) for k,R in BO if k[0]=='2026'],key=lambda x:-x[0])[:2]
for ng,k,R in T:
  d=k[1];at=d+'T14:00:00Z';K=list(dict.fromkeys(r['g'] for r in R));day=datetime.date.fromisoformat(d)
  G=[dict(k=g,n=f'Game {i+1} away at Game {i+1} home',t=f'{d}T{18+(i%3)*2+(1 if i%3 else 0):02d}:0{i%10}:00Z') for i,g in enumerate(K)]
  tm={};rows=[]
  for i,r in enumerate(R):
    q={a:b for a,b in r.items() if a not in('mk','yo','wh','xu','fah','faf')};q['p']=q['p'] if len(q['p'])<40 else q['p'][:40];o=next((x['t'] for x in R if x['g']==r['g'] and x['t']!=r['t']),'');q.update(o=o,ix=i,sn=[],vs=[],v=r['lg'],gi=0,av=r['l'],se=[0,0],ha=[0,0],hm=1);rows.append(q)
  gl=[[[f'12/{j+1}','OPP',1] for j in range(10)]]
  nfl={**D0,'rows':rows,'games':G,'gl':gl};b=dict(sports=dict(nfl=nfl,nba=dict(D0)),cor=dict(rank=1,store=1,shown=False),lv={'nfl':{},'nba':{}},lg={},asof='')
  json.dump(dict(common.lock(json.dumps(b).encode()),ver='x',at=at),open('/tmp/full.json','w'))
  for t in('beta.py','iphone_nfl.py','trans.py','clock.py'):
    p_=subprocess.run([sys.executable,'fulldev/'+t,'beta_index.html','/tmp/full.json']+(['3'] if t=='trans.py' else []),capture_output=True,text=True);out=[l for l in (p_.stdout+p_.stderr).split('\n') if re.search('RESULT|FAIL|football|paper|states|TRANS|checks|full day|Error|page errors [1-9]',l)]
    print('R4',ng,'games',k[0],t,'exit',p_.returncode);bad+=p_.returncode!=0
    for l in out[:14]:print('R4   ',l[:170])
print('R4 full slate test failed',bad)
