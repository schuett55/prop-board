"""1st quarter lines and touchdowns, the owner's question, Dec 27, 2026. Two price sources: the sportsbooks over the season (single book prices in quarters, so weaker) and Underdog's own last price since Nov 26. New here: his share of the 1st quarter looks and of the chances near the goal line, from play by play. Prints totals only."""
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
want=lambda mk:mk.endswith('@q1') or 'anytime_td' in mk or mk.startswith('player_1st_td')
DONE={mk:{d for (s,m,i),V in STAT.items() if s=='nfl' and m==mk for d in V} for mk in {m for (s,m,i) in STAT if s=='nfl' and m.endswith('@q1')}}
seen=collections.Counter();UR,SR=[],[]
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
print('Games: Underdog',len({r['g'] for r in UR}),'books',len({r['g'] for r in SR}),'| rows',len(UR),len(SR));print('Kinds seen',{k:v for k,v in sorted(seen.items())})
# Underdog's saved prices are American odds on its own multiplier; BEV turns them into the feed's 1x. A pick pays dec*BEV*1.87 x and has to hit 1/(that*.5373/1.87*1.87).
pay=lambda r,s:(lambda d:None if d is None else d)(r['o'] if s=='o' else r['u'])
def line(n,Q,s='o',least=30):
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
print('\n1 EVERY 1ST QUARTER BET')
for m in sorted({r['mk'] for r in UR+SR if '@q1' in r['mk']}):
  for s in 'ou':both(f"{LB(m)} {'over' if s=='o' else 'under'}",lambda r:r['mk']==m,s)
rec_,rey,ruy,pay_='player_receptions@q1','player_reception_yds@q1','player_rush_yds@q1','player_pass_yds@q1'
print('\n2 OUR 1ST QUARTER CATCH RULE, over .5')
uc=lambda r:r['mk']==rec_ and r['l']==.5 and r['med'] is not None and r['med']>=1
both('usually has one, any price',uc);both('usually has one, 1.7x+',lambda r:uc(r) and mult(r)>=1.695);both('usually has one, 1.7 to 2x',lambda r:uc(r) and 1.695<=mult(r)<2);both('usually has one, 2x+',lambda r:uc(r) and mult(r)>=2);both('usually has one, under 1.7x',lambda r:uc(r) and mult(r)<1.695)
both('does not usually have one, 1.7x+',lambda r:r['mk']==rec_ and r['l']==.5 and r['med'] is not None and r['med']<1 and mult(r)>=1.695)
for a,b in((1.2,1.5),(1.5,1.7),(1.7,1.9),(1.9,2.3),(2.3,3),(3,9)):both(f'over .5 catches at {a} to {b}x',lambda r:r['mk']==rec_ and r['l']==.5 and a<=mult(r)<b)
print('\n3 HIS 1ST QUARTER LOOKS, last 5 games (targets, share of the team)')
for m in(rec_,rey):
  for n,c in(('1Q targets 1.5+ a game',lambda F:F['q1t']>=1.5),('1Q targets 1 to 1.5',lambda F:1<=F['q1t']<1.5),('1Q targets under .6',lambda F:F['q1t']<.6),('1Q share 25%+',lambda F:F['q1ts']>=.25),('1Q share 5+ points over his usual share',lambda F:F['q1ts']-F['ts']>=.05),('1Q share 5+ points under it',lambda F:F['ts']-F['q1ts']>=.05)):both(f'{LB(m)}, {n}',lambda r:r['mk']==m and r['F'] and c(r['F']))
both('catch over .5 1.7x+, 1Q targets 1.2+',lambda r:r['mk']==rec_ and r['l']==.5 and mult(r)>=1.695 and r['F'] and r['F']['q1t']>=1.2);both('  and usually has one',lambda r:uc(r) and mult(r)>=1.695 and r['F'] and r['F']['q1t']>=1.2);both('  usually has one, but 1Q targets under 1.2',lambda r:uc(r) and mult(r)>=1.695 and r['F'] and r['F']['q1t']<1.2)
print('\n4 1ST QUARTER BY SITUATION')
for m in(rec_,rey,ruy,pay_,'player_rush_attempts@q1','player_pass_attempts@q1','player_pass_completions@q1'):
  for n,c in(('favored by 4+',lambda r:r['fav'] is not None and r['fav']>=4),('underdog by 4+',lambda r:r['fav'] is not None and r['fav']<=-4),('total 47+',lambda r:r['tot'] and r['tot']>=47),('total under 42',lambda r:r['tot'] and r['tot']<42),('soft defense',lambda r:r['rk'] and r['rk']<=8),('tough defense',lambda r:r['rk'] and r['rk']>=25),('over in 6+ of 10',lambda r:r['h'] is not None and r['h']>=.6),('over in 3 or fewer',lambda r:r['h'] is not None and r['h']<=.3)):
    for s in 'ou':both(f"{LB(m)} {'over' if s=='o' else 'under'}, {n}",lambda r:r['mk']==m and c(r),s)
TDQ=lambda r:r['mk']=='player_anytime_td'
print('\n5 TOUCHDOWNS BY PRICE')
BD=((1.2,1.6),(1.6,2),(2,2.6),(2.6,3.2),(3.2,4.5),(4.5,7),(7,99))
for a,b in BD:both(f'TD {a} to {b}x',lambda r:TDQ(r) and a<=mult(r)<b)
print('\n6 THE HAIL MARY RULE: 2 to 2.6x, scored in 4+ of 10');s4=lambda r:sum(z>0 for z in r['L'])>=4
R4=lambda r:TDQ(r) and 2<=mult(r)<2.6;both('scored in 4+ of 10',lambda r:R4(r) and s4(r));both('fewer',lambda r:R4(r) and not s4(r));both('5+ of 10',lambda r:R4(r) and sum(z>0 for z in r['L'])>=5)
for ps in('RB','WR','TE','QB'):both(f'{ps}, 2 to 2.6x',lambda r:R4(r) and r['pos']==ps);both(f'{ps}, 2 to 2.6x, 4+ of 10',lambda r:R4(r) and r['pos']==ps and s4(r))
print('\n7 CHANCES NEAR THE GOAL LINE, last 5 games')
for lo,hi in((1.5,2),(2,2.6),(2.6,3.5),(3.5,6)):
  for n,c in(('2+ chances inside the 10 a game',lambda F:F['z10']>=2),('1 to 2',lambda F:1<=F['z10']<2),('under .5',lambda F:F['z10']<.5),('30%+ of the team inside the 10',lambda F:F['z10s']>=.3),('30%+ inside the 5',lambda F:F['z5s']>=.3),('under 10% inside the 10',lambda F:F['z10s']<.1)):both(f'TD {lo} to {hi}x, {n}',lambda r:TDQ(r) and lo<=mult(r)<hi and r['F'] and c(r['F']))
D5=lambda r:sum(z>0 for z in r['L'][-5:])
for lo,hi in((1.5,2.6),(2.6,4)):
  both(f'{lo} to {hi}x: gets chances, not scoring (1 or 0 of 5)',lambda r:TDQ(r) and lo<=mult(r)<hi and r['F'] and r['F']['z10']>=1.4 and D5(r)<=1);both(f'{lo} to {hi}x: scoring without chances (3+ of 5)',lambda r:TDQ(r) and lo<=mult(r)<hi and r['F'] and r['F']['z10']<1 and D5(r)>=3)
print('\n8 TOUCHDOWNS BY SITUATION, 1.5 to 3.2x');T3=lambda r:TDQ(r) and 1.5<=mult(r)<3.2
for n,c in(('team expected 26+',lambda r:r['imp'] and r['imp']>=26),('22 to 26',lambda r:r['imp'] and 22<=r['imp']<26),('18 to 22',lambda r:r['imp'] and 18<=r['imp']<22),('under 18',lambda r:r['imp'] and r['imp']<18),('favored by 6+',lambda r:r['fav'] is not None and r['fav']>=6),('underdog by 6+',lambda r:r['fav'] is not None and r['fav']<=-6),('soft defense for his spot',lambda r:r['rk'] and r['rk']<=8),('tough defense',lambda r:r['rk'] and r['rk']>=25),('scored in his last 3 straight',lambda r:len(r['L'])>4 and all(z>0 for z in r['L'][-3:])),('none in his last 3',lambda r:len(r['L'])>4 and not any(z>0 for z in r['L'][-3:]))):
  both(n,lambda r:T3(r) and c(r));both('  RB, '+n,lambda r:T3(r) and r['pos']=='RB' and c(r));both('  WR/TE, '+n,lambda r:T3(r) and r['pos'] in('WR','TE') and c(r))
