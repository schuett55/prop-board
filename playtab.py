"""Every play of the season turned into what a player should have had. Used by luck.py."""
import pandas as pd,numpy as np,collections
def tables(p,N,posn):  # p is the frame styletab.build() already sorted and flagged
  p=p[p.posteam.notna()].copy();p['db']=p.qb_dropback.eq(1)&p.two_point_attempt.ne(1);p['ru']=p.rush_attempt.eq(1)&p.qb_scramble.ne(1)&p.qb_kneel.ne(1)&p.two_point_attempt.ne(1);p['junk']=((p.wp<.05)|(p.wp>.95))&(p.qtr>=3)
  t=p[p.receiver_player_id.notna()&p.pass_attempt.eq(1)&p.two_point_attempt.ne(1)&p.air_yards.notna()].copy()
  t['cpx']=t.cp.fillna(t.cp.mean());xy=t.xyac_mean_yardage;t['xy']=t.cpx*(t.air_yards+xy.fillna(xy.mean()));t['rec']=t.complete_pass.fillna(0);t['yds']=t.receiving_yards.fillna(0);t['xl']=t.air_yards+xy.fillna(xy.mean());t['near']=t.is_interception_worthy.map(lambda v:1. if str(v).lower()in('true','1','1.0') else 0.) if 'is_interception_worthy' in t else 0.
  T={};D_=lambda s:{k:float(v) for k,v in s.items() if v==v}
  def side(key,tag,q):
    g=q.groupby([key,'game_date']);T[tag+'xy']=D_(g.xy.sum());T[tag+'xc']=D_(g.cpx.sum());T[tag+'y']=D_(g.yds.sum());T[tag+'c']=D_(g.rec.sum());T[tag+'n']=D_(g.size());T[tag+'xl']=D_(g.apply(lambda z:(z.xl).nlargest(2).mean()))
    T[tag+'big']=D_(g.yds.max());T[tag+'junk']=D_(q[q.junk].groupby([key,'game_date']).yds.sum().reindex(g.size().index).fillna(0));T[tag+'near']=D_(g.near.sum());T[tag+'int']=D_(g.interception.sum())
  side('receiver_player_id','R ',t);side('passer_player_id','Q ',t);side('defteam','D ',t);side('posteam','O ',t)
  r=p[p.ru&p.rusher_player_id.notna()].copy();b=r.n_defense_box.where(r.n_defense_box>0) if 'n_defense_box' in r else pd.Series(np.nan,index=r.index)
  r['k']=pd.cut(r.yardline_100,[0,5,10,20,100],labels=False).astype(str)+pd.cut(b.fillna(7),[0,6,7,20],labels=False).astype(str)+pd.cut(r.ydstogo,[0,2,7,99],labels=False).astype(str)
  y=r.rushing_yards.fillna(0);r['yds']=y;m=y.groupby(r.k).agg(['sum','count']);ov=y.mean();r['xy']=r.k.map((m['sum']+50*ov)/(m['count']+50))  # what an average run gains from that spot, box and distance
  for key,tag in(('rusher_player_id','C '),('defteam','G ')):
    g=r.groupby([key,'game_date']);T[tag+'xy']=D_(g.xy.sum());T[tag+'y']=D_(g.yds.sum());T[tag+'n']=D_(g.size());T[tag+'big']=D_(g.yds.max());T[tag+'junk']=D_(r[r.junk].groupby([key,'game_date']).size().reindex(g.size().index).fillna(0));T[tag+'close']=D_(r[r.wp.between(.2,.8)].groupby([key,'game_date']).size().reindex(g.size().index).fillna(0))
  dr=p.drop_duplicates(['game_id','fixed_drive','posteam']).copy();dr['td']=dr.fixed_drive_result.eq('Touchdown').astype(float);mn=p.groupby(['game_id','fixed_drive','posteam']).yardline_100.min();dr['in']=[mn.get(k,99)<=38 for k in zip(dr.game_id,dr.fixed_drive,dr.posteam)];dr['st']=(dr['in']&dr.td.eq(0)).astype(float);dr['fg']=dr.fixed_drive_result.eq('Field goal').astype(float)
  for key,tag in(('posteam','K '),('defteam','L ')):
    g=dr.groupby([key,'game_date'])
    for c in('td','st','fg'):T[tag+c]=D_(g[c].sum())
  return T
class Past:
  def __init__(s,T):
    s.G={}
    for n,t in T.items():
      o=collections.defaultdict(list)
      for (k,d),v in t.items():o[k].append((d,v))
      s.G[n]={k:sorted(v) for k,v in o.items()}
    s.M={n:sum(t.values())/max(1,len(t)) for n,t in T.items()}
  def l(s,n,k,day,last=8,least=4):
    v=[x for d,x in s.G[n].get(k,()) if d<day][-last:];return v if len(v)>=least else None
  def m(s,n,k,day,last=8,least=4):
    v=s.l(n,k,day,last,least);return None if v is None else sum(v)/len(v)
