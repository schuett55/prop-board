"""1st quarter touchdowns, and our own chance from past seasons against the price. Second half of q1td.py, Dec 27, 2026. Two price sources: the sportsbooks over the season (single book prices in quarters, so weaker) and Underdog's own last price since Nov 26. New here: his share of the 1st quarter looks and of the chances near the goal line, from play by play. Prints totals only."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'moves.py')).read().split("fin=lambda x,s:")[0])
PB=pd.read_parquet('https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_2026.parquet',columns=['game_id','game_date','posteam','defteam','home_team','spread_line','total_line','qtr','yardline_100','pass_attempt','rush_attempt','two_point_attempt','receiver_player_id','rusher_player_id','touchdown','td_player_id','complete_pass'])
PB=PB[PB.two_point_attempt!=1];GL={}
for r in PB.drop_duplicates(['game_id','posteam']).itertuples():
  if isinstance(r.posteam,str) and r.spread_line==r.spread_line:GL[r.game_date,r.posteam]=((r.spread_line if r.posteam==r.home_team else -r.spread_line),r.total_line)
C=pd.concat([PB[(PB.pass_attempt==1)&PB.receiver_player_id.notna()].assign(pid=lambda d:d.receiver_player_id,k='t'),PB[(PB.rush_attempt==1)&PB.rusher_player_id.notna()].assign(pid=lambda d:d.rusher_player_id,k='c')])
def cnt(q):
  a=q.groupby(['pid','game_date']).size().to_dict();b=q.groupby(['posteam','game_date']).size().to_dict();return a,b
FT={'q1t':cnt(C[(C.k=='t')&(C.qtr==1)]),'q1c':cnt(C[(C.k=='c')&(C.qtr==1)]),'t':cnt(C[C.k=='t']),'z10':cnt(C[C.yardline_100<=10]),'z5':cnt(C[C.yardline_100<=5])}
def feat(pid,date,n=5):
  pl=PLAY['nfl',pid];D=[z for z in sorted(pl) if z<date][-n:]
  if len(D)<4:return None
  o={}
  for k,(a,b) in FT.items():
    x=sum(a.get((pid,z),0) for z in D);y=sum(b.get((pl[z][3],z),0) for z in D);o[k]=x/len(D);o[k+'s']=x/y if y else 0
  return o
def mk_(gid,date,pid,mk,pt,o,u,src,rk=None):
  pl=PLAY['nfl',pid];V=STAT.get(('nfl',mk,pid),{});L=[V.get(z,0) for z in sorted(pl) if z<date][-10:];tm,op=pl[date][3],pl[date][0];sp_,tot=GL.get((date,tm),(None,None))
  return dict(g=gid,d=date,p=pid,mk=mk,pos=POS.get(pid),l=pt,o=o,u=u,a=V.get(date,0),L=L,h=sum(z>pt for z in L)/len(L) if len(L)>=5 else None,med=st.median(L) if len(L)>=6 else None,rk=rank(mk,POS.get(pid),op,date),fav=sp_,tot=tot,imp=None if sp_ is None else (tot+sp_)/2,home=None,F=feat(pid,date),src=src)
QT={'@q1':(1,),'@h1':(1,2)}
for sx,qs_ in QT.items():
  for r in PB[PB.td_player_id.notna()&PB.qtr.isin(qs_)].groupby(['td_player_id','game_date']).size().items():STAT.setdefault(('nfl','player_anytime_td'+sx,r[0][0]),{})[r[0][1]]=int(r[1])
want=lambda mk:mk.endswith('@q1') or 'anytime_td' in mk or mk.startswith('player_1st_td')
DONE={mk:{d for (s,m,i),V in STAT.items() if s=='nfl' and m==mk for d in V} for mk in {m for (s,m,i) in STAT if s=='nfl' and '@' in m}}
_all=set(PB.game_date);DONE.update({'player_anytime_td@q1':_all,'player_anytime_td@h1':_all});seen=collections.Counter();UR,SR=[],[]
for gid,g in U.items():
  date=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')]
  for p,mk,seg in g['r']:
    if not want(mk) :
      if 'td' in mk:seen['ud '+mk]+=1
      continue
    seen['ud '+mk]+=1;w=WHO.get(('nfl',key(p),A)) or WHO.get(('nfl',key(p),H))
    if not w or date not in PLAY.get(('nfl',w[0]),{}) or '@' in mk and date not in DONE.get(mk,()):continue
    s=seg[-1];o,u=s[4] if s[4] is not None else s[2],s[5] if s[5] is not None else s[3];UR.append(mk_(gid,date,w[0],mk,s[1],o and dec(o)*BEV*.5373*1.87 if 0 else (dec(o) if o is not None else None),dec(u) if u is not None else None,'ud'))
for gid,g in S['g'].items():
  date=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')];B=collections.defaultdict(lambda:collections.defaultdict(dict))
  for b,mk,p,pt,o,u in g['r']:
    if b=='underdog' or not want(mk) or o is None or mk.startswith('player_1st'):continue
    seen['books '+mk]+=1;pt=.5 if pt is None else pt
    if not pt%1:continue
    if 'td' not in mk and u is not None and not 1<=ip(o)+ip(u)<1.25:continue
    if 'td' not in mk and u is None:continue
    B[key(p),mk][pt].setdefault(GR.get(b,b),(dec(o),dec(u) if u is not None else None))
  for (k,mk),N in B.items():
    w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
    if not w or date not in PLAY.get(('nfl',w[0]),{}) or '@' in mk and date not in DONE.get(mk,()):continue
    pt,v=max(N.items(),key=lambda z:(len(z[1]),-z[0]));us=[z[1] for z in v.values() if z[1]];r=mk_(gid,date,w[0],mk,pt,st.median(z[0] for z in v.values()),st.median(us) if us else None,'bk');r['n']=len(v);SR.append(r)
for r in UR+SR:
  D=r['L'];r['lk']=r['F'] or {}
# Underdog's saved prices are American odds on its own multiplier; BEV turns them into the feed's 1x. A pick pays dec*BEV*1.87 x and has to hit 1/(that*.5373/1.87*1.87).
pay=lambda r,s:(lambda d:None if d is None else d)(r['o'] if s=='o' else r['u'])
def line(n,Q,s='o',least=20):
  Q=[r for r in Q if pay(r,s) is not None]
  if len(Q)<least:return
  y=lambda r:int((r['a']>r['l'])==(s=='o'))
  def P(q):
    if len(q)<max(12,least//3):return f'  - ({len(q)})'
    k=BEV if q[0]['src']=='ud' else 1;return f"{100*st.mean(map(y,q)):4.1f} needs {100*st.mean(1/(pay(r,s)*k) for r in q):4.1f} back {st.mean(y(r)*pay(r,s)*k for r in q):.2f} ({len(q)})"
  k=BEV if Q[0]['src']=='ud' else 1;G=collections.defaultdict(list);[G[r['g']].append(y(r)*pay(r,s)*k) for r in Q];v=[(sum(z),len(z)) for z in G.values()];b=sorted((lambda z:sum(a for a,_ in z)/sum(c for _,c in z))(random.choices(v,k=len(v))) for _ in range(300))
  c='2026-11-26' if Q[0]['src']=='bk' else CU;print(f"{n:46} {P(Q)} [{b[7]:.2f} to {b[-8]:.2f}] | early {P([r for r in Q if r['d']<c])} | late {P([r for r in Q if r['d']>=c])}")
DD=sorted({(r['d'],r['g']) for r in UR});CU=DD[len(DD)//2][0]
def both(n,c,s='o'):line('UD    '+n,[r for r in UR if c(r)],s);line('BOOKS '+n,[r for r in SR if c(r)],s)
mult=lambda r,s='o':(pay(r,s) or 0)
rec_,rey,ruy,pay_='player_receptions@q1','player_reception_yds@q1','player_rush_yds@q1','player_pass_yds@q1'


print('Games: Underdog',len({r['g'] for r in UR}),'| rows',len(UR),len(SR))
R1=lambda r:r['mk']==ruy
CS=[('all',lambda r:1),('over .5',lambda r:r['l']==.5),('number 1.5 to 4.5',lambda r:1<r['l']<5),('number 5.5 to 9.5',lambda r:5<r['l']<10),('number 10.5+',lambda r:r['l']>10),('normal price 1.75 to 2x',lambda r:1.75<=mult(r)<2),('RB, normal price',lambda r:r['pos']=='RB' and 1.75<=mult(r)<2),('QB',lambda r:r['pos']=='QB')]
F_=lambda r:r['F'] or {}
LEAD=lambda r:r['pos']=='RB' and F_(r).get('q1cs',0)>=.5
CS+=[('LEAD BACK, half his team 1Q carries',LEAD),('lead back, 5.5 or more',lambda r:LEAD(r) and r['l']>5),('lead back, 5.5 to 9.5',lambda r:LEAD(r) and 5<r['l']<10),('lead back, over in 6+ of 10',lambda r:LEAD(r) and (r['h'] or 0)>=.6),('lead back, 3.5+ 1Q carries a game',lambda r:LEAD(r) and F_(r)['q1c']>=3.5),('lead back, not a top 8 run defense',lambda r:LEAD(r) and (r['rk'] or 0)<25),('lead back, favored',lambda r:LEAD(r) and (r['fav'] or 0)>0),('RB, not the lead',lambda r:r['pos']=='RB' and not LEAD(r))]
for n,c in CS:
  for s_ in 'ou':both(f"1Q rush {'over' if s_=='o' else 'under'}, {n}",lambda r:R1(r) and c(r),s_)
