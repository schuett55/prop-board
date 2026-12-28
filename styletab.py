"""What each team, coach and player does, game by game, from public play by play and charting. Used by style.py."""
import pandas as pd,numpy as np,collections
URL='https://github.com/nflverse/nflverse-data/releases/download/'
def load(src=None):
  g=lambda a,b:pd.read_csv((src+'/'+b) if src else URL+a+'/'+b,low_memory=False)
  p=g('pbp','play_by_play_2026.csv.gz');f=g('ftn_charting','ftn_charting_2026.csv')
  f=f.rename(columns={'nflverse_game_id':'game_id','nflverse_play_id':'play_id'}).drop(columns=['season','week','ftn_game_id','ftn_play_id','date_pulled'],errors='ignore').drop_duplicates(['game_id','play_id'])
  p=p.merge(f,on=['game_id','play_id'],how='left');N={}
  for k in('receiving','passing','rushing'):
    x=g('nextgen_stats',f'ngs_{k}.csv.gz');N[k]=x[(x.season==2026)&(x.week>0)]
  return p,N
def build(p,N,posn):
  p=p[p.posteam.notna()].copy();b=lambda c:p[c].map(lambda v:1. if v in(True,1,'True','TRUE','true') else 0. if v in(False,0,'False','FALSE','false') else np.nan)
  for c in('is_play_action','is_motion','is_rpo','is_screen_pass','is_no_huddle','is_catchable_ball','is_contested_ball','is_qb_out_of_pocket'):p[c]=b(c)
  p['db']=p.qb_dropback.eq(1)&p.two_point_attempt.ne(1);p['ru']=p.rush_attempt.eq(1)&p.qb_scramble.ne(1)&p.qb_kneel.ne(1);p['sn']=p.db|p.ru
  p['tg']=p.receiver_player_id.notna()&p.pass_attempt.eq(1);p['rp']=p.receiver_player_id.map(posn)
  p=p.sort_values(['game_id','play_id']);same=(p.game_id==p.game_id.shift(-1))&(p.fixed_drive==p.fixed_drive.shift(-1))&(p.posteam==p.posteam.shift(-1));p['gap']=np.where(same,p.game_seconds_remaining-p.game_seconds_remaining.shift(-1),np.nan)
  T={}
  def add(key,name,q,col=None,least=1):  # mean of col by team or player, and date
    s=q.groupby([key,'game_date'])[col].agg(['mean','count']);s=s[s['count']>=least]['mean'];T[name]={k:v for k,v in s.items() if v==v}
  neu=p.sn&p.wp.between(.25,.75)&(p.qtr<=3);p['one']=1.
  d,ru,tg=p[p.db].copy(),p[p.ru].copy(),p[p.tg].copy();sn=p[p.sn].copy();sn['ps']=sn.db.astype(float);d['deep']=(d.air_yards>=20).astype(float);d['prs']=((d.sack==1)|(d.qb_hit==1)).astype(float);d['bl']=(d.n_blitzers>=1).where(d.n_blitzers.notna()).astype(float);d['scr']=d.qb_scramble.fillna(0)
  fo=p[(p.down==4)&(p.ydstogo<=3)&p.play_type.isin(['run','pass','punt','field_goal'])].copy();fo['go']=fo.play_type.isin(['run','pass']).astype(float)
  for a,w in(('posteam','O'),('defteam','D')):
    e=' his offense' if w=='O' else ' he faces'
    add(a,w+' throws more than the situation calls for',p[p.pass_oe.notna()],'pass_oe',15);add(a,w+' early down pass rate, close game',sn[neu.reindex(sn.index)&(sn.down<=2)],'ps',8)
    add(a,w+' seconds a play, close game',p[neu&p.gap.between(5,50)],'gap',8);s=sn.groupby([a,'game_date']).size();T[w+' plays a game']={k:float(v) for k,v in s.items()}
    add(a,w+' red zone pass rate',sn[sn.yardline_100<=20],'ps',4);add(a,w+' depth of throws',d[d.air_yards.notna()],'air_yards',8);add(a,w+' deep throws',d[d.air_yards.notna()],'deep',8)
    add(a,w+' play action',d[d.is_play_action.notna()],'is_play_action',8);add(a,w+' screens',d[d.is_screen_pass.notna()],'is_screen_pass',8);add(a,w+' pressure on the passer',d,'prs',8);add(a,w+' blitzes',d[d.bl.notna()],'bl',8)
    add(a,w+' men in the box on runs',ru[ru.n_defense_box.gt(0)],'n_defense_box',6);add(a,w+' points added per run',ru,'epa',6);add(a,w+' points added per pass',d,'epa',8);add(a,w+' yards after catch',tg[tg.complete_pass==1],'yards_after_catch',5)
    for q in('RB','TE','WR'):tg['z']=(tg.rp==q).astype(float);add(a,f'{w} share of throws to {q}s',tg[tg.rp.notna()],'z',8)
  add('posteam','O motion',sn[sn.is_motion.notna()],'is_motion',15);add('posteam','O run or pass option plays',sn[sn.is_rpo.notna()],'is_rpo',15);add('posteam','O no huddle',sn[sn.is_no_huddle.notna()],'is_no_huddle',15);add('posteam','O shotgun',sn,'shotgun',15);add('posteam','O goes for it on 4th and short',fo,'go',1)
  c=tg.groupby(['posteam','game_date','receiver_player_id']).size();T['O top target share']={k:v for k,v in (c.groupby(level=[0,1]).max()/c.groupby(level=[0,1]).sum()).items()}
  c=ru.groupby(['posteam','game_date','rusher_player_id']).size();T['O top back share']={k:v for k,v in (c.groupby(level=[0,1]).max()/c.groupby(level=[0,1]).sum()).items()}
  R='receiver_player_id';add(R,'P depth of his targets',tg[tg.air_yards.notna()],'air_yards');add(R,'P catchable throws',tg[tg.is_catchable_ball.notna()],'is_catchable_ball');add(R,'P contested throws',tg[tg.is_contested_ball.notna()],'is_contested_ball');add(R,'P screens',tg[tg.is_screen_pass.notna()],'is_screen_pass');add(R,'P yards after catch',tg[tg.complete_pass==1],'yards_after_catch')
  tg['fr']=(tg.read_thrown.astype(str).str.replace('.0','',regex=False)=='1').where(tg.read_thrown.notna()).astype(float);add(R,'P first read',tg[tg.fr.notna()],'fr');tg['rz']=(tg.yardline_100<=20).astype(float);add(R,'P red zone part of his targets',tg,'rz')
  B='rusher_player_id';ru['big']=(ru.yards_gained>=10).astype(float);add(B,'P big runs',ru,'big',4);add(B,'P men in the box on his runs',ru[ru.n_defense_box.gt(0)],'n_defense_box',4);add(B,'P yards a carry',ru,'yards_gained',4)
  Z='passer_player_id'
  for n,cc in(('play action','is_play_action'),('deep throws','deep'),('blitzed','bl'),('pressured','prs'),('accuracy over expected','cpoe'),('out of the pocket','is_qb_out_of_pocket')):add(Z,'P '+n,d[d[cc].notna()],cc,8)
  W={}
  for a in('home_team','away_team'):W.update({(t,w):x for t,w,x in p[[a,'week','game_date']].drop_duplicates().itertuples(index=False)})
  for k,cs in(('receiving',(('avg_separation','P how open he gets'),('avg_cushion','P room before the snap'),('percent_share_of_intended_air_yards','P share of air yards'),('avg_yac_above_expectation','P yards after catch over expected'))),('rushing',(('rush_yards_over_expected_per_att','P yards over expected a carry'),('percent_attempts_gte_eight_defenders','P stacked boxes'),('avg_time_to_los','P patience'))),('passing',(('avg_time_to_throw','P time to throw'),('aggressiveness','P tight window throws')))):
    x=N[k]
    for c,n in cs:T[n]={(i,W[t,w]):v for i,t,w,v in x[['player_gsis_id','team_abbr','week',c]].itertuples(index=False) if v==v and (t,w) in W}
  return T
def asof(T,least=4,last=8):  # value before a given day, from his or their last 8 games
  G={}
  for n,t in T.items():
    o=collections.defaultdict(list)
    for (k,d),v in t.items():o[k].append((d,v))
    G[n]={k:sorted(v) for k,v in o.items()}
  def get(n,k,day):
    v=[x for d,x in G[n].get(k,()) if d<day][-last:];return sum(v)/len(v) if len(v)>=least else None
  return get
