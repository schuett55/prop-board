"""Tables for an outside audit (his ask, Dec 29, 2026). Saved data only. Log prints counts only. python export.py nfl|nba|slips|movement|dev"""
import os,sys,json,gzip,io,zipfile,csv,re,collections,math,statistics as st,contextlib,subprocess,time
import pandas as pd
PART=sys.argv[1];OUT='/tmp/out';HERE=os.getcwd()
from common import unlock
import common
def op(f):
  b=unlock(json.load(open(f)))
  try:b=gzip.decompress(b)
  except Exception:pass
  return b
def J(f):return json.loads(op(f))
def put(folder,name,rows,cols=None,small=False):
  d=rows if isinstance(rows,pd.DataFrame) else pd.DataFrame(rows,columns=cols);os.makedirs(f'{OUT}/{folder}',exist_ok=True)
  if small:d.to_csv(f'{OUT}/{folder}/{name}.csv',index=False)
  else:
    for c in d.columns:
      if d[c].dtype==object and len({type(v) for v in d[c] if v is not None and v==v})>1:d[c]=d[c].map(lambda v:None if v is None or v!=v else str(v))
    for c in d.columns:
      if d[c].dtype==object and any(isinstance(v,(list,tuple,dict)) for v in d[c].head(5000)):d[c]=d[c].map(lambda v:json.dumps(v,default=str))
    d.to_parquet(f'{OUT}/{folder}/{name}.parquet',index=False,compression='zstd')
  print('EX',folder,name,len(d),'rows',list(d.columns),flush=True);return d
ip=lambda a:100/(a+100) if a>0 else -a/(-a+100)
DFS={'underdog','prizepicks','sleeper','dabble','parlayplay','pick6','betr'}
def quiet(src,g,name='x'):
  with contextlib.redirect_stdout(io.StringIO()):exec(compile(src,name,'exec'),g)
def status(a,pt,played):return 'no_result_dnp_or_unmatched' if not played else 'push' if a==pt else 'over' if a>pt else 'under'
def games_table(sp,S,G,TM,ET):
  o=[]
  for i,g in S.items():
    t=pd.Timestamp(g['t']) if g.get('t') else None;o.append(dict(event_id=i,sport=sp,start_utc=g.get('t'),date_eastern=t.tz_convert(ET).strftime('%Y-%m-%d') if t is not None else None,away=g['a'],home=g['h'],away_abbr=TM.get(g['a'].split()[-1]) if g['a'] else None,home_abbr=TM.get(g['h'].split()[-1]) if g['h'] else None,saved_rows=len(g.get('r') or [])))
  return o
def who_(sp,G,k,A,H):
  if sp=='nba':return k
  w=G['WHO'].get(('nfl',k,A)) or G['WHO'].get(('nfl',k,H));return w[0] if w else None
def closing(sp,S,G):
  o=[];ET=G['ET'];TM=G['TM'];key=G['key'];ST=G['STAT'];PL=G['PLAY'];miss=0
  for i,g in S.items():
    if not g.get('r'):continue
    d=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')];C={}
    for b,mk,p,pt,ov,un in g['r']:
      game=mk in('spreads','totals');ml=mk.endswith('+');base=mk[:-1] if ml else mk
      if not game:
        if p not in C:
          w=who_(sp,G,key(p),A,H);P=PL.get((sp,w),{}) if w else {};C[p]=(w,P.get(d))
        w,z=C[p];played=z is not None;a=ST.get((sp,base,w),{}).get(d,0) if played else None
      else:w,z,played,a=None,None,False,None
      am=b not in DFS;q=im=None
      if am and ov and un:s_=ip(ov)+ip(un);im=round(s_,4);q=round(ip(ov)/s_,5) if s_ else None
      o.append((i,d,b,base,'yes_only_or_milestone' if ml else 'game' if game else 'over_under' if un is not None else 'over_or_yes_only',p,w,z[3] if z else None,z[0] if z else None,pt,ov if am else None,un if am else None,ov if not am else None,un if not am else None,im,q,a,None if game else status(a,pt if pt is not None else .5,played)))
  return o
CC=['event_id','date_eastern','book','market','price_kind','player_or_side','player_id','team','opponent','line','over_american','under_american','over_multiplier_feed','under_multiplier_feed','book_total_implied','over_prob_devig','actual','result_side']
def hist_ud(sp,S,G=None):
  o=[]
  for i,g in S.items():
    for n,(p,mk,seg) in enumerate(g['r']):
      for k,s in enumerate(seg):o.append((i,g['t'],mk,p,k,s[0],s[1],s[2],s[3],s[4],s[5],k==0,k==len(seg)-1))
  return o
UC=['event_id','start_utc','market','player','step','hours_before_start','line','over_first','under_first','over_last','under_last','is_opening_saved','is_last_before_start']
def hist_bk(S):
  o=[]
  for i,L in S.items():
    for p,mk,b,seg in L:
      for k,s in enumerate(seg):o.append((i,mk,p,b,k,s[0],s[1],s[2]))
  return o
BC=['event_id','market','player','book','step','hours_before_start','main_line','over_prob_devig']
RECCODE='''
REC=[];SLP=[];UID={}
def _u(x):return UID.get(id(x))
_pl=pairline
def pairline(n,Q,k0=None,least=60):
  if not n.endswith(': all'):
    for x,y in Q:REC.append((n,_u(x),_u(y),None if _u(x) is not None else x['y'],x['g'] if not isinstance(x['g'],tuple) else x['g'][1],str(x['yr']),x['f'],y['f'],x['y'],y['y'],x['m'],y['m'],k0))
  return _pl(n,Q,k0,least)
'''
def core(patch=''):
  s=open('sg_core.py').read();a="def center(U):";assert s.count(a)==1
  s=s.replace(a,RECCODE+a);b="V[g].append((p,a,all(";assert s.count(b)==1
  s=s.replace(b,"SLP.append((tag,'overs only' if overs else 'overs and unders',z,'different games' if cross else 'one game',str(g if not isinstance(g,tuple) else g[1]),' '.join(f'{_u(x)}{t}' for x,t in L),p,a,int(all(Y(x,t) for x,t in L)),math.prod(Fm(x,t) for x,t in L)));"+b)
  open('sg_core.py','w').write(s)
def sgout(folder,sp,U,core_,withheld=lambda r:False):
  o=[]
  for r in U:
    w=withheld(r);g=r['g'][1] if isinstance(r['g'],tuple) else r['g'];o.append((core_.UID[id(r)],sp,str(r['yr']),r['d'],str(g),r['t'],r['p'],r['mk'],r['pos'],None if w else r['l'],bool(w),r['f'],r['y'],r['m']))
  put(folder,f'samegame_{sp}_legs',o,['leg_uid','sport','split','date','game_id','team','player_id','market','position','line','line_withheld','over_prob_consensus','over_hit','market_split_lean'])
  P=pd.DataFrame(core_.REC,columns=['pair_class','leg_uid_a','leg_uid_b','game_bet_hit','game_id','split','prob_a','prob_b','hit_a','hit_b','lean_a','lean_b','link_used']);P['prob_both_over_multiplied']=P.prob_a*P.prob_b
  q=(P.prob_a*(1-P.prob_a)*P.prob_b*(1-P.prob_b))**.5;P['prob_both_over_adjusted']=P.prob_both_over_multiplied+P.link_used.astype(float)*q;P['both_over_hit']=(P.hit_a.astype(int)&P.hit_b.astype(int));P['both_under_hit']=((1-P.hit_a.astype(int))&(1-P.hit_b.astype(int)));P['link_used']=P.link_used.astype(float);put(folder,f'samegame_{sp}_pairs',P)
  put(folder,f'samegame_{sp}_random_slips',core_.SLP,['sport','kind','legs','same_or_different_games','anchor_game_id','leg_uids_and_side','prob_multiplied','prob_with_links','all_hit','prob_multiplied_after_lean'])
if PART=='nfl':
  src=open('study.py').read().split('print(f"Games used')[0];G={'__name__':'x','__file__':HERE+'/study.py'};av=sys.argv;sys.argv=['x','studywork'];quiet(src,G,'study');sys.argv=av
  S=J('past/past.json');put('nfl','games_2026',games_table('nfl',S['g'],G,G['TM'],G['ET']),small=True)
  put('nfl','closing_prices_2026',closing('nfl',S['g'],G),CC)
  X=[r for r in G['R']+G['TD']];put('nfl','consensus_props_2026',[(r['g'],r['d'],r['p'],r['mk'],r['pos'],r['l'],r['f'],r['n'],r['y'],r['rk'],r['h'],r['late']) for r in X],['event_id','date_eastern','player_id','market','position','line','over_prob_consensus','books','over_hit','opponent_rank_1_gives_up_most','share_over_last10','late_half'])
  D=J('past/ud.json');put('nfl','underdog_history_2026',hist_ud('nfl',D['g']),UC);put('nfl','book_history_2026',hist_bk(J('past/bk.json')),BC)
  A=J('apps/apps.json');put('nfl','pickem_apps_closing_2026',[(i,)+tuple(r) for i,v in A.items() for r in v],['event_id','app','market','player','line','side','price_feed','odds_type_standard_demon_goblin','line_type','unused','last_seen_minutes_before_start','stale_flag'])
  H=J('halfpast/half.json');put('nfl','halftime_prices_2026',[(i,g['id'],g['t'],g['gap'],b,mk,p,pt,s[0],s[1],s[2],bool(alt)) for i,g in H.items() for b,mk,p,pt,seg,alt in g['r'] for s in seg],['event_id','nflverse_game_id','start_utc','halftime_seconds','book','market','player','line','seconds_after_last_2q_play','over_price','under_price','alternate_line'])
  names={v[0]:z[1] for z,v in G['WHO'].items() if z[0]=='nfl'}
  put('nfl','results_2026',[(p,d,mk,v,G['PLAY'].get(('nfl',p),{}).get(d,(None,None,None,None))[3],G['PLAY'].get(('nfl',p),{}).get(d,(None,))[0],names.get(p)) for (s,mk,p),V in G['STAT'].items() if s=='nfl' for d,v in V.items()],['player_id','date_eastern','market','actual','team','opponent','player_name_key'])
  # 2024 to 2026: every book's turn, worked out numbers only for the bought seasons
  import lastyear as LY
  E=LY.load();cov=[(i,i[:4],len(v),len({r[3] for r in v})) for i,v in E.items()];put('nfl','bought_seasons_coverage',cov,['nflverse_game_id','season','rows_saved_not_included','books'],small=True)
  sys.argv=['x'];core();s=open('sg_nfl.py').read();a="import hist,offs\nhist.main();offs.pull()\n";assert s.count(a)==1;s=s.replace(a,"import hist,offs\n")
  k="center(U)\nBY=";assert s.count(k)==1 or s.count('center(U)')==1;s=s.replace('center(U)','center(U);UID.update({id(r):n for n,r in enumerate(U)})',1);G2={'__name__':'sg','__file__':HERE+'/sg_nfl.py'};buf=io.StringIO()
  with contextlib.redirect_stdout(buf):exec(compile(s,'sg_nfl','exec'),G2)
  t=buf.getvalue();print('\n'.join(x[:200] for x in t.split('\n') if 'FAILED' in x or 'SG NFL' in x));os.makedirs(OUT+'/research',exist_ok=True);open(OUT+'/research/samegame_nfl_printed_results.txt','w').write('\n'.join(x for x in t.split('\n') if x.startswith('SG')))
  import sg_core
  GS=LY.games().set_index('game_id');fill=set()
  for i in E:
    if i[:4]=='2026':
      g=GS.loc[i]
      for q,v in S['g'].items():
        if v.get('r') and (v['a'].split()[-1],v['h'].split()[-1])==(LY.NICK[g.away_team],LY.NICK[g.home_team]) and abs((pd.Timestamp(v['t'][:10])-pd.Timestamp(g.gameday)).days)<=1:fill.add(q)
  wh=lambda y,g:str(y)!='2026' or g in fill;sgout('research','nfl',G2['U'],sg_core,lambda r:wh(r['yr'],r['g'][1]))
  import pickle;o=[]
  for y in(2024,2025,2026):
    for r in pickle.load(open(f'/tmp/q{y}.pkl','rb'))[0]:
      w=wh(y,r['g']);raw=r.get('raw');o.append((y,str(r['g']),r['d'],r['p'],r['t'],r['pos'],r['mk'],r['s'],r['b'],None if w else r['l'],None if w else r['dec'],None if w else raw,None if raw is None else round(math.floor(raw/.05)*.05,2),w,r['f'],r['n'],int(r['y']),bool(r['ru']),bool(r['cu']),bool(r['cold']),bool(r['tp']),bool(r['few']),bool(r['sml']),r['rk'],r['hh']))
  put('nfl','replay_bets_2024_2026',o,['season','game_id','date','player_id','team','position','market','side','stand_in_book','line','stand_in_price_decimal','worth_prob_x_price','worth_band_low','line_and_price_withheld','side_prob_from_other_books','other_books','side_hit','rule_tough_run_defense','rule_cold_receiver_over_1_of_3','cold_receiver','rule_share_trap','rule_hardly_runs','line_under_20','opponent_rank','share_over_last10'])
  Q=pickle.load(open('/tmp/qm.pkl','rb'))[0];put('nfl','replay_bets_underdog_month',[(str(r['g']),r['d'],r['p'],r['t'],r['pos'],r['mk'],r['s'],r['l'],r['dec'],r.get('sx'),r.get('raw'),r['f'],r['n'],int(r['y'])) for r in Q],['game_id','date','player_id','team','position','market','side','underdog_line','listed_price_decimal','slip_leg_payout_estimate','worth','side_prob_books','books','side_hit'])
if PART=='nba':
  core();s=open('sg_nba.py').read();s=s.replace('center(U)','center(U);UID.update({id(r):n for n,r in enumerate(U)})',1);G={'__name__':'sg','__file__':HERE+'/sg_nba.py'};buf=io.StringIO();av=sys.argv;sys.argv=['x']
  with contextlib.redirect_stdout(buf):exec(compile(s,'sg_nba','exec'),G)
  sys.argv=av;t=buf.getvalue();os.makedirs(OUT+'/research',exist_ok=True);open(OUT+'/research/samegame_nba_printed_results.txt','w').write('\n'.join(x for x in t.split('\n') if x.startswith('SG')))
  import sg_core;sgout('research','nba',G['U'],sg_core)
  C=J('nbapast/close.json');put('nba','games_2026_27',games_table('nba',C,G,G['TM'],G['ET']),small=True);put('nba','closing_prices_2026_27',closing('nba',C,G),CC)
  put('nba','consensus_props_2026_27',[(r['g'],r['d'],r['p'],r['tm'],r['mk'],r['pos'],r['l'],r['f'],r['n'],r['y'],r['rk'],r['h'],r['late']) for r in G['R']],['event_id','date_eastern','player_id','team','market','position','line','over_prob_consensus','books','over_hit','opponent_rank_1_gives_up_most','share_over_last10','late_half'])
  put('nba','replay_bets_stand_in_books',[(r['g'],r['d'],r['p'],r['tm'],r['mk'],r['b'],r['l'],r['o'],r['u'],r['f'],r['n'],r['y'],r['rk'],r['h'],r['late']) for r in G['E']],['event_id','date_eastern','player_id','team','market','stand_in_book','line','over_decimal','under_decimal','over_prob_other_books','other_books','over_hit','opponent_rank_1_gives_up_most','share_over_last10','late_half'])
  M=J('nbapast/moves.json');put('nba','underdog_history_last_30_days',hist_ud('nba',M),UC);put('nba','book_history_last_30_days',hist_bk({i:g.get('b') or [] for i,g in M.items()}),BC)
  put('nba','results_2026_27',[(p,d,mk,v,G['PLAY'].get(('nba',p),{}).get(d,(None,None,None,None))[3],G['PLAY'].get(('nba',p),{}).get(d,(None,))[0]) for (s,mk,p),V in G['STAT'].items() if s=='nba' for d,v in V.items()],['player_id','date_eastern','market','actual','team','opponent'])
if PART=='slips':
  Z=zipfile.ZipFile(io.BytesIO(op('history/history.json')));print('EX in history',Z.namelist());S=[];L=[];os.makedirs(OUT+'/slips',exist_ok=True)
  for app,pre in(('underdog',''),('prizepicks','pp/')):
    N=[n for n in Z.namelist() if n.startswith(pre+'log/')]
    X=[r for n in N if re.search(r'lines-.*csv$',n) for r in csv.DictReader(io.StringIO(Z.read(n).decode()))];gm={(r['date'],r['sport'],r['team']):r['game'] for r in X};gm.update({(r['date'],r['sport'],r['opp']):r['game'] for r in X})
    put('slips',f'board_lines_log_{app}',pd.DataFrame(X))
    for f,src in(('slips.json','app slip'),('quiet.json','quiet test, never shown')):
      if pre+'log/'+f not in Z.namelist():continue
      for n,s in enumerate(json.loads(Z.read(pre+'log/'+f))):
        z=s['size'];kind='quiet test' if f[0]=='q' else 'main' if z<9 else 'long shot (Hail Mary or Buzzer Beater)' if z<100 else 'price + hot' if z<200 else 'game + players' if z<300 else 'shuffle' if z<400 else 'game story' if z<500 else 'locks' if z<600 else 'nba overs + unders'
        uid=f"{app[:2]}{'q' if f[0]=='q' else 's'}{n}";S.append(dict(slip_id=uid,app=app,source=src,status_type='live app paper slip' if f[0]=='s' else 'live quiet test (paper)',date=s['date'],sport=s['sport'],size_code=z,slip_type=kind,shuffle_no=s.get('k'),overs_only=s.get('ov'),game=s.get('g'),legs=len(s['legs']),first_start_utc=s.get('t0'),created_at=None,engine_version=None,prob_stored_multiplied=s['prob'],prob_with_links=None,payout_estimate_x=s['pay'],payout_estimate_underdog_long_shot=s.get('up'),payout_actual_x=None,game_story_cut_used=s.get('cut'),result=s['res'] or 'open',paper_stake=2,paper_return=s['ret'] if s['res'] else None))
        for k,l in enumerate(s['legs']):L.append(dict(slip_id=uid,leg=k+1,player=l['p'],player_id=l.get('pid'),team=l.get('t'),game=gm.get((s['date'],s['sport'],l.get('t'))),market=l.get('mk'),line=l['l'],side=l['s'],multiplier_feed=l.get('x'),prob=l['f'],result=l.get('r','open'),text=l.get('say')))
    for f in('clv.json','star.json','goodheld.json','good.json'):
      if pre+'log/'+f in Z.namelist():open(f'{OUT}/slips/{app}_{f}','wb').write(Z.read(pre+'log/'+f))
  put('slips','slips',S,small=True);put('slips','slip_legs',L,small=True)
  for n in('shadowlog','nbashadowlog'):b=op(f'{n}/{n}.json');open(f'{OUT}/slips/{n}.json','wb').write(b);print('EX',n,len(b),'bytes')
  import shutil;shutil.copy('payouts.csv',OUT+'/slips/real_payout_quotes.csv')
if PART.startswith('movement'):
  sp=PART.split('-')[1];import clockpull as CP;D=CP.load(sp);o=[];t0=time.time();T0={}
  for i,g in D.items():
    T0[i]=pd.Timestamp(g['t'])
    for b,mk,p,seg in g['r']:
      by=collections.defaultdict(list)  # line -> [(from, to, chance)]
      for n,z in enumerate(seg):
        q=None
        if z[2] and z[3]:a,c=ip(z[2]),ip(z[3]);q=a/(a+c)
        e=seg[n+1][0] if n+1<len(seg) else 1e9;sw=q is not None and any(s<=z[0]-3600 and e2>z[0]-10800 and abs(q-q2)<=.01 for s,e2,q2 in by[z[1]][-60:])
        if q is not None:by[z[1]].append((z[0],e,q))
        o.append((i,b,mk,p,z[0],z[1],z[2],z[3],None if q is None else round(q,4),sw))
  d=pd.DataFrame(o,columns=['event_id','book','market','player','seconds_from_start','line','over_american','under_american','over_prob_devig','feed_swap_flag']);del o
  for c in('event_id','book','market','player'):d[c]=d[c].astype('category')
  d['seconds_from_start']=d.seconds_from_start.astype('int32')
  for c in('line','over_american','under_american','over_prob_devig'):d[c]=d[c].astype('float32')
  put('movement',f'price_changes_{sp}',d);put('movement',f'games_{sp}',[(i,g['t'],g['a'],g['h']) for i,g in D.items()],['event_id','start_utc','away','home'],small=True);print('EX minutes',round((time.time()-t0)/60,1));del d
  NW=CP.load('news');put('movement',f'news_{sp}',[dict(kind=w,**c) for w in('injuries','lineups') for c in NW.get(sp+w) or []])
  sys.argv=['movestudy.py','discovery',sp];G={'__name__':'__main__','__file__':HERE+'/movestudy.py'};buf=io.StringIO()
  with contextlib.redirect_stdout(buf):exec(compile(open('movestudy.py').read(),'movestudy','exec'),G)
  open(f'{OUT}/movement/frozen_rules_on_old_sample_{sp}_printed.txt','w').write(buf.getvalue());put('movement',f'research_picks_old_sample_{sp}',pd.DataFrame(G['R']))
  s=open('clock2.py').read();sys.argv=['x',sp];G={'__name__':'x','__file__':HERE+'/clock2.py'};buf=io.StringIO()
  with contextlib.redirect_stdout(buf):exec(compile(s,'clock2','exec'),G)
  open(f'{OUT}/movement/who_moved_{sp}_printed.txt','w').write(buf.getvalue());put('movement',f'who_moved_looks_{sp}',pd.DataFrame(G['Q']));put('movement',f'real_moves_{sp}',[dict(moved=n,date=e['d'],game=e['b']['g'],player_id=e['b']['p'],market=e['b']['mk'],seconds_from_start=e['t'],size=e['m'],direction=e['s'],news=e['nw'],**{f'other_side_{m}min':x for m,x in zip((-60,-30,-15,-5,0,5,15,30,60),e['o'])}) for n,q in G['EV'].items() for e in q])
  if sp=='nba':L=J('movelog/log.json');json.dump(L,open(OUT+'/movement/forward_test_log.json','w'));print('EX forward rows',len(L.get('rows',[])))
if PART=='dev':
  os.makedirs(OUT+'/baseline',exist_ok=True);R=os.environ.get('GITHUB_REPOSITORY');ID=[x for x in json.loads(subprocess.run(['gh','run','list','-R',R,'-b','customize-dev','-L','10','--json','databaseId,conclusion'],check=True,capture_output=True,text=True).stdout) if x['conclusion']=='success'][0]['databaseId']
  subprocess.run(['gh','run','download',str(ID),'-R',R,'-n','locked','-D','/tmp/locked'],check=True);b='/tmp/locked/board.json';open(OUT+'/baseline/board_input_2026-12-29.json','wb').write(op(b) if True else b'')
  sys.path.insert(0,'dev');import baseline as BL;print('EX run',ID);BL.run('dev/index_production.html',b,'/tmp/base.json');X=json.load(open('/tmp/base.json'));put('baseline','baseline_checks',[(k,json.dumps(v,ensure_ascii=False)) for k,v in X['o'].items()],['check','expected'],small=True);json.dump(dict(fingerprint=X['fp'],board_time=X['at'],items=len(X['o'])),open(OUT+'/baseline/baseline_meta.json','w'))
if PART.startswith('replay'):
  sp=PART.split('-')[1];s=open(f'bt_{sp}.py').read();b="S[t].append((d,v))";assert s.count(b)==1
  s=s.replace("import hist,offs\nhist.main();offs.pull()\n","import hist,offs\n").replace(b,b+";RPL.append((tag,z,'hit chance' if by=='h' else 'payout',t,d,str(b),j,round(f_(v),5),round(PAY[z]*x_(v),3),int(all(r['y'] for r in v)),' ; '.join(f\"{r['g']}|{r['p']}|{r['mk']}|{r['s']}|{r['f']:.4f}|{int(r['y'])}\" for r in v)))")
  G={'__name__':'x','__file__':HERE+f'/bt_{sp}.py','RPL':[]};sys.argv=['x'];buf=io.StringIO()
  with contextlib.redirect_stdout(buf):exec(compile(s,'bt','exec'),G)
  os.makedirs(OUT+'/baseline',exist_ok=True);open(f'{OUT}/baseline/customize_replay_{sp}_printed.txt','w').write('\n'.join(x for x in buf.getvalue().split('\n') if x.startswith(('BT','B6')) and 'BT row' not in x))
  put('baseline',f'customize_replay_{sp}_slips',G['RPL'],['sample','legs','mode','target','date','stand_in_book','attempt','prob_multiplied','payout_estimate_x','all_hit','legs_game_player_market_side_prob_hit'])
for r,_,F in os.walk(OUT):
  for f in F:print('EX file',f,round(os.path.getsize(r+'/'+f)/1e6,2),'MB')
