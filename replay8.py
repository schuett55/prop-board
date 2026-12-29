"""Audit 8: football boards of EVERY size (also 1 and 2 game nights), with what the real Customize page lets in and what it leaves out. Builds no slips. Saved data only."""
import os,sys,json,io,pickle,collections,statistics as st,contextlib,hashlib,re,subprocess,time
import pandas as pd
SP='nfl';HERE=os.getcwd();OUT='/tmp/out/audit8';os.makedirs(OUT,exist_ok=True)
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
  E=LY.load();GS=LY.games().set_index('game_id');S=past.load();S0=S;fill=set()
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
print('R4 boards',len(BO))
PAGE=open('customize_index.html').read();PV=hashlib.sha256(PAGE.encode()).hexdigest()[:12];HOOK='function start(BOARD){\n';assert PAGE.count(HOOK)==1
JS=r'''(()=>{const EMPTY={games:[],rows:[],gl:[],swing:{},swc:[],fits:[],hot:{},mix:{},story:[],rec:null};
window.__run=(sp,rows,cfg)=>{COR.shown=cfg!='none';rows=rows.map(r=>({...r,fa:cfg=='half'?r.fah:cfg=='full'?r.faf:null}));const t=new Date(Date.now()+3*36e5).toISOString(),K=[...new Set(rows.map(r=>r.g))];B0.sports={nfl:{...EMPTY},nba:{...EMPTY}};B0.sports[sp]={...EMPTY,rows:rows.map((r,i)=>({...r,ix:i,sn:[],vs:[],v:[],gi:0,av:0,se:[0,0],ha:[0,0],hm:1})),games:K.map(k=>({k,n:k+' at '+k,t}))};delete B0.pp;
AP='';S.ap='ud';S.bk='ud';book('ud');S.sp=sp;S.g={};S.both=false;S.v='picks';S.fx='';S.bo='';S.own={};S.card=[];MYS=[];const O={};for(const sd of ['b','o']){S.side={...S.side,[sp]:sd};sides();S.sz=3;SHX.c='';OM={};const P=pools(),W=n=>P[n]?P[n].map(x=>[x.d.ix,x.s]):[];O[sd]=[W(0),...P.slice(1).map((_,i)=>W(i+1))];O.g=ngames();O.gt=[...gset()].length}
return O}})()'''
from playwright.sync_api import sync_playwright
os.makedirs('/tmp/site4',exist_ok=True);open('/tmp/site4/index.html','w').write(PAGE.replace(HOOK,HOOK+'window.__ev=c=>eval(c);'))
os.environ['BOARD_PASS']='practice-only-pass';import importlib,common;importlib.reload(common)
D0=dict(games=[],rows=[],gl=[],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None);json.dump(dict(common.lock(json.dumps(dict(sports=dict(nfl=D0,nba=D0),cor=dict(rank=1,store=1,shown=False))).encode()),ver='x',at='2026-12-28T20:00:00Z'),open('/tmp/site4/board.json','w'))

srv=subprocess.Popen([sys.executable,'-m','http.server','8944','-d','/tmp/site4'],stderr=-3,stdout=-3);time.sleep(1);rows=[]
LR={}
for (sm,d,src),R in BO:
  Q=collections.defaultdict(list)
  for r in R:Q[r['g'],r['t'],r['mk']].append(r)
  for q in Q.values():
    for i,r in enumerate(sorted(q,key=lambda r:-r['l'])):LR[id(r)]=i+1
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=b.new_page();g.on('pageerror',lambda e:print('R4 page error',str(e)[:200]));g.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());g.clock.install(time='2026-12-28T20:00:00Z');g.add_init_script("localStorage.setItem('propboard-pass','practice-only-pass')");g.goto('http://localhost:8944/');g.wait_for_selector('#nav button',timeout=60000);g.clock.set_fixed_time('2026-12-28T20:00:01Z');g.evaluate('c=>window.__ev(c)',JS)
  for (sm,d,src),R in BO:
    O=g.evaluate('a=>window.__run(a[0],a[1],a[2])',[SP,[{k:v for k,v in r.items() if k not in('mk','yo','wh')} for r in R],'none']);S={}
    for kd in 'bo':
      for n,W in enumerate(O[kd]):
        for i,x in W:S.setdefault((kd,i,x),n)
    ng=len({r['g'] for r in R})
    for i,r in enumerate(R):
      how=lambda kd,x:{None:'left out',0:'yes'}.get(S.get((kd,i,x)),'only when Auto is short')
      hi='@' not in r['mk'] and r['om']*1.87>1.951
      why=[w for c,w in((r.get('tp')==1,'share trap'),(r.get('tp')==2,'hardly runs it'),(r.get('sy'),'yards line under 20'),(r.get('lc'),"own price gives the over under 42.5%"),(hi,'over pays more than 1.95x'),(r['mk']=='player_receptions@q1','1Q catches'),(r.get('ru'),'overs only: run defense top 8'),(r.get('cu'),'overs only: cold receiver')) if c]
      rows.append((sm,d,src,ng,r['g'],r['p'],r['t'],r['pos'],r['mk'],LR[id(r)],None if r['wh'] else r['l'],r['f'],r['fah'],r['faf'],r['n'],None if r['wh'] else r['om'],None if r['wh'] else r['um'],r['yo'],r['rk'],how('b','o'),how('b','u'),how('o','o'),'; '.join(why),'' if r.get('ru') or r.get('cu')==1 else 'not one of the two tested unders',r['wh']))
srv.kill()
d=pd.DataFrame(rows,columns=['sample','date','price_source','games_on_board','game_id','player_id','team','position','market','line_rank_in_team','line','over_prob','over_prob_half','over_prob_full','books','over_multiplier_simulated','under_multiplier_simulated','over_hit','opponent_rank','over_allowed_overs_and_unders','under_allowed_overs_and_unders','over_allowed_overs_only','over_rule_flags','under_rule_flag','line_and_prices_withheld']);d.to_parquet(OUT+'/nfl_boards_all_sizes.parquet',index=False,compression='zstd')
print('R4 rows',len(d),'| small',(d.games_on_board<3).sum(),'nights',d[d.games_on_board<3].date.nunique());print('R4 allowed',{c:d[c].value_counts().to_dict() for c in d if 'allowed' in c})
G=LY.games();use=set(d.game_id);M={}

import numpy as np
for q,v in S0['g'].items():
  a,h=v['a'].split()[-1],v['h'].split()[-1];z=G[(G.away_team.map(LY.NICK)==a)&(G.home_team.map(LY.NICK)==h)];z=z[(pd.to_datetime(z.gameday)-pd.Timestamp(v['t'][:10])).abs().dt.days<=1]
  if len(z):M[q]=z.iloc[0].game_id
T=G[[c for c in('game_id','season','week','gameday','weekday','gametime','away_team','home_team','away_score','home_score','spread_line','total_line','roof','temp','wind') if c in G]].copy();T['spread_line_note']='home team favored by this much when positive';inv={}
for q,i in M.items():inv.setdefault(i,q)
T['propline_event_id']=T.game_id.map(inv);T=T[T.season>=2024];T.to_csv(OUT+'/nfl_games.csv',index=False)
ok=use<=set(T.game_id)|{str(x) for x in T.propline_event_id.dropna()};print('R4 games',len(T),'every board game found',ok,'missing',len(use-set(T.game_id)-{str(x) for x in T.propline_event_id.dropna()}))
