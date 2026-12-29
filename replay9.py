"""Football research engine, apart from the app (his ask, Dec 29, 2026, 5:49 PM). Saved data only. TWO QUESTIONS, written before looking.
1. UNDERS. Same real page and search, "overs + unders", the overs rules untouched, only which unders may enter Customize changes. Auto is never changed.
   now = the two tested unders. att = plus every rush attempts and pass attempts under (his pick, the main test). all = plus every full game under but interceptions and .5 catches (yardstick only).
   JUDGE on 2024 + 2025 first: PASS when att has (a) picks within 1 point of said, (b) whole slips closer to said than now, and (c) more back than now with a 95% range by night above 0. Then 2026 is read once, same three. Anything less = not ready.
2. ONE GAME. The page's own one game slips (Auto rules), every game, 3 to 5 legs: is the chance it shows (multiplied, with the tested links) what they hit? Honest = said inside the 95% range by game in 2024 + 2025 AND in 2026, gap under 2 points at 3 legs. Payouts are not judged, nobody knows the cut.
"""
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
PAGE=open('customize_index.html').read();A_="""czbase=()=>czm('b',czkey(),()=>pools()[0].filter(x=>!x.d.tm&&x.d.G))""";assert PAGE.count(A_)==1;PAGE=PAGE.replace(A_,"""czbase=()=>czm('b',czkey()+window.__XU,()=>[...pools()[0],...(window.__XU&&!S.oo?open_().filter(d=>d.d==day()&&!d.q&&!d.used&&d.n>2&&!d.td&&d.xu&&d.xu<=window.__XU&&mu(d,'u')).map(d=>({d,s:'u'})):[])].filter(x=>!x.d.tm&&x.d.G))""");PAGE=PAGE.replace('nba:1,nfl:0,pp:0','nba:1,nfl:1,pp:0');PV=hashlib.sha256(PAGE.encode()).hexdigest()[:12];HOOK='function start(BOARD){\n';assert PAGE.count(HOOK)==1
JS=r'''(()=>{const EMPTY={games:[],rows:[],gl:[],swing:{},swc:[],fits:[],hot:{},mix:{},story:[],rec:null};
window.__run=(sp,rows,cfg)=>{COR.shown=false;window.__XU={now:0,att:1,all:2}[cfg];rows=rows.map(r=>({...r,fa:null}));const t=new Date(Date.now()+3*36e5).toISOString(),K=[...new Set(rows.map(r=>r.g))];B0.sports={nfl:{...EMPTY},nba:{...EMPTY}};B0.sports[sp]={...EMPTY,rows:rows.map((r,i)=>({...r,ix:i,sn:[],vs:[],v:[],gi:0,av:0,se:[0,0],ha:[0,0],hm:1})),games:K.map(k=>({k,n:k+' at '+k,t}))};delete B0.pp;
AP='';S.ap='ud';S.bk='ud';book('ud');S.sp=sp;S.g={};S.both=false;S.v='picks';S.fx='';S.bo='';S.own={};S.card=[];MYS=[];const O=[];
for(const sd of ['b']){S.side={...S.side,[sp]:sd};sides();for(const z of [3,4,5]){S.sz=z;SHX.c='';OM={};CZM={};for(const k in CZ)Object.assign(CZ[k],CZ0());if(czno()){O.push([sd,z,'none','',czno(),[],0,0,0]);continue}
 const A=best(z);if(A.length==z){const e=worth(A,0,0);O.push([sd,z,'auto','',shares(A.map(x=>x.d.g))?'shares a game':'',A.map(x=>[x.d.ix,x.s]),e.p,e.full,e.W])}
 for(const by of ['h','p']){const c=cz();c.m=by;const V=czall(by),T=czstops(by,V);if(!V.length){O.push([sd,z,by,'','no slip',[],0,0,0]);continue}
  for(const t of T){c[by]=t;const F=czfind();if(F.t!==t)continue;const L=czslip(),e=worth(L,0,0);if(L.length!=z||Math.abs(e.p-F.N[0].f)>1e-9)throw 'slip is not the one found';O.push([sd,z,by,t,t===T[T.length-1]?'top of the slider':'',L.map(x=>[x.d.ix,x.s]),e.p,e.full,e.W])}}}}return O};
window.__one=(sp,rows)=>{window.__XU=0;const T=[];window.__run(sp,rows,'now');const K=[...new Set(rows.map(r=>r.g))];for(const k of K){S.g={[sp]:[k]};if(K.length==1)S.g={};for(const sd of ['b','o']){S.side={...S.side,[sp]:sd};sides();for(const z of [3,4,5]){S.sz=z;SHX.c='';S.own={};OM={};CZM={};const A=best(z);if(A.length!=z||new Set(A.map(x=>x.d.g)).size!=1)continue;T.push([sd,z,k,A.map(x=>[x.d.ix,x.s]),odds(A).p,A.reduce((a,x)=>a*f(x.d,x.s),1),0])}}}S.g={};return T}})()'''
from playwright.sync_api import sync_playwright
os.makedirs('/tmp/site4',exist_ok=True);open('/tmp/site4/index.html','w').write(PAGE.replace(HOOK,HOOK+'window.__ev=c=>eval(c);'))
os.environ['BOARD_PASS']='practice-only-pass';import importlib,common;importlib.reload(common)
D0=dict(games=[],rows=[],gl=[],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None);json.dump(dict(common.lock(json.dumps(dict(sports=dict(nfl=D0,nba=D0),cor=dict(rank=1,store=1,shown=False))).encode()),ver='x',at='2026-12-28T20:00:00Z'),open('/tmp/site4/board.json','w'))
srv=subprocess.Popen([sys.executable,'-m','http.server','8944','-d','/tmp/site4'],stderr=-3,stdout=-3);time.sleep(1);SL=[];LG=[];t0=time.time();bad=0
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=b.new_page();g.on('pageerror',lambda e:print('R4 page error',str(e)[:200]));g.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());g.clock.install(time='2026-12-28T20:00:00Z');g.add_init_script("localStorage.setItem('propboard-pass','practice-only-pass')");g.goto('http://localhost:8944/');g.wait_for_selector('#nav button',timeout=60000);g.clock.set_fixed_time('2026-12-28T20:00:01Z');g.evaluate('c=>window.__ev(c)',JS)
  G1=[]
  for n,((sample,d,src),R) in enumerate(BO):
    for x in g.evaluate('a=>window.__one(a[0],a[1])',[SP,[{k:v for k,v in r.items() if k not in('mk','yo','wh')} for r in R]]):
      kd,z,gk,L,pr,pm,sh=x;legs=[(R[i],q) for i,q in L];y=[r['yo'] if q=='o' else 1-r['yo'] for r,q in legs];G1.append((sample,d,src,'overs + unders' if kd=='b' else 'overs only',z,gk,len({r['p'] for r,_ in legs}),round(pr,6),round(pm,6),int(all(y)),sum(y),'|'.join(sorted(f"{r['p']}:{r['mk']}:{q}" for r,q in legs)),sum(q=='u' for _,q in legs)))
  pd.DataFrame(G1,columns=['sample','date','price_source','kind','legs','game_id','players','prob_with_links','prob_multiplied','all_hit','legs_hit','leg_ids','unders']).to_parquet(OUT+'/nfl_one_game.parquet',index=False);print('R4 one game slips',len(G1),flush=True)
  BO=[x for x in BO if len({r['g'] for r in x[1]})>=3]
  for n,((sample,d,src),R) in enumerate(BO):
    for cfg,(sd,z,m,t,note,L,pr,full,W) in [(c,q) for c in('now','att','all') for q in g.evaluate('a=>window.__run(a[0],a[1],a[2])',[SP,[{k:v for k,v in r.items() if k not in('mk','yo','wh')} for r in R],c])]:
      if not L:SL.append((None,cfg,SP,sample,d,src,'overs + unders' if sd=='b' else 'overs only',z,m,None,note,'',None,None,None,None,None,None,None,None,None));continue
      legs=[(R[i],s) for i,s in L];y=[r['yo'] if s=='o' else 1-r['yo'] for r,s in legs];chk=1;mu=6.5 if z==3 else 12 if z==4 else 20
      for r,s in legs:q=r['f'];chk*=q if s=='o' else 1-q;mu*=r['om'] if s=='o' else r['um']
      bad+=abs(chk-pr)>1e-6 and note!='shares a game' or abs(mu-full)>1e-6 or (m!='auto' and (len({r['g'] for r,_ in legs})<z or len({r['p'] for r,_ in legs})<z))
      key=hashlib.sha256(('|'.join(sorted(f"{d}{r['g']}{r['p']}{r['mk']}{r['l']}{s}" for r,s in legs))).encode()).hexdigest()[:16];sid=f'{SP}{len(SL)}';P3=[__import__('math').prod(r[c] if s=='o' else 1-r[c] for r,s in legs) for c in('f','fah','faf')]
      SL.append((sid,cfg,SP,sample,d,src,'overs + unders' if sd=='b' else 'overs only',z,{'auto':'Auto','h':'Hit chance','p':'Payout'}[m],t if t!='' else None,note,key,round(pr,6),*[round(v,6) for v in P3],round(full,4),round(pr*full,5),int(all(y)),round(full if all(y) else 0,4),sum(y)))
      for k,((r,s),q) in enumerate(zip(legs,y)):LG.append((sid,k+1,r['g'],r['p'],r['t'],r['pos'],r['mk'],s,None if r['wh'] else r['l'],*[round(r[c] if s=='o' else 1-r[c],4) for c in('f','f','fah','faf')],r['n'],None if r['wh'] else round(1.87*(r['om'] if s=='o' else r['um']),4),q,bool(r['wh'])))
    if n%50==49:print('R4 done',n+1,'of',len(BO),'boards,',len(SL),'slips, minutes',round((time.time()-t0)/60,1),flush=True)
OG=[]
srv.kill();print('R4 slips',len(SL),'legs',len(LG),'numbers that did not match',bad)
C=['slip_id','correction','sport','sample','date','price_source','kind','legs','mode','target','note','unique_slip_key','prob','prob_none','prob_half','prob_full','payout_simulated_x','avg_back_per_dollar_predicted','all_hit','returned_per_dollar_simulated','legs_hit']
d=pd.DataFrame(SL,columns=C);d['page_version']=PV;d['correction_table_version']=1;d['links_note']='one player a game, so no link is ever used in a custom slip';d['payout_actual_x']=None;d.to_parquet(f'{OUT}/{SP}_slips.parquet',index=False,compression='zstd')
pd.DataFrame(LG,columns=['slip_id','leg','game_id','player_id','team','position','market','side','line','prob','prob_none','prob_half','prob_full','books','leg_payout_simulated_x','hit','line_and_leg_payout_withheld']).to_parquet(f'{OUT}/{SP}_legs.parquet',index=False,compression='zstd')
rows=[(s,dd,src,r['g'],r['p'],r['t'],r['pos'],r['mk'],None if r['wh'] else r['l'],r['f'],r['fah'],r['faf'],r['n'],None if r['wh'] else r['om'],None if r['wh'] else r['um'],'under .90' if (v:=r['om'])<.9 else '.90 to 1.00' if v<1 else '1.00' if v==1 else 'over 1.00 to 1.15' if v<=1.15 else 'over 1.15','under .90' if (v:=r['um'])<.9 else '.90 to 1.00' if v<1 else '1.00' if v==1 else 'over 1.00 to 1.15' if v<=1.15 else 'over 1.15',int(r['om']>=1.95/1.87),r['yo'],r.get('ru',0),r.get('cu',0),r.get('tp',0),r.get('sy',0),r.get('lc',0),r['rk'],r['wh']) for (s,dd,src),R in BO for r in R]
pd.DataFrame(rows,columns=['sample','date','price_source','game_id','player_id','team','position','market','line','over_prob','over_prob_half','over_prob_full','books','over_multiplier_simulated','under_multiplier_simulated','over_multiplier_band','under_multiplier_band','over_pays_1_95x_or_more','over_hit','rule_ru','rule_cu','rule_tp','rule_sy','rule_lc','opponent_rank','line_and_prices_withheld']).to_parquet(f'{OUT}/{SP}_boards.parquet',index=False,compression='zstd')
json.dump(dict(page_sha256_12=PV,page_commit='22eaa6a',sport=SP,boards=len(BO),mismatches=int(bad)),open(f'{OUT}/{SP}_meta.json','w'))
