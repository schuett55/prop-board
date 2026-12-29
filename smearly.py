"""Small early lines by kind, the whole 2026 season (his ask, Dec 28, 2026: they can be sneaky, like a lead back's 1st quarter rush yards). Sportsbook lines all season (mostly one book each) and Underdog's own prices since Nov 26. Totals only. python smearly.py"""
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
want=lambda mk:'@' in mk and 'td' not in mk and 'interc' not in mk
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

SM=lambda r:not re.search('pass|completion|tackle',r['mk']) and r['l']<=(9.5 if 'yds' in r['mk'] else 1.5)
import re
def P(q,s='o'):
  if len(q)<20:return f'few ({len(q)})'
  k=BEV if q[0]['src']=='ud' else 1;G=collections.defaultdict(list);[G[r['g']].append(int((r['a']>r['l'])==(s=='o'))*(r['o'] if s=='o' else r['u'])*k) for r in q];v=list(G.values());b=sorted((lambda z:sum(map(sum,z))/sum(map(len,z)))(random.choices(v,k=len(v))) for _ in range(300))
  return f"{100*st.mean((r['a']>r['l'])==(s=='o') for r in q):.1f} needs {100*st.mean(1/((r['o'] if s=='o' else r['u'])*k) for r in q):.1f} back {st.mean(x for z in v for x in z):.2f} [{b[15]:.2f} {b[-16]:.2f}] ({len(q)})"
DD=sorted({(r['d'],r['g']) for r in SR});MD=DD[len(DD)//2][0];print('  RB SMALL games season',len({r['g'] for r in SR}),'lines',len(SR),'split',MD,'| Underdog games',len({r['g'] for r in UR}),'lines',len(UR))
def L_(n,f,s='o'):
  ok_=lambda r:(r['o'] if s=='o' else r['u']) is not None and f(r);a=[r for r in SR if ok_(r)];u=[r for r in UR if ok_(r)]
  if len(a)<40 and len(u)<40:return
  bk=lambda q:f"{st.mean(int((r['a']>r['l'])==(s=='o'))*(r['o'] if s=='o' else r['u']) for r in q):.2f}" if len(q)>19 else '-'
  print(f"  RB SMALL {n:58} season {P(a,s)} halves {bk([r for r in a if r['d']<MD])} {bk([r for r in a if r['d']>=MD])} | Underdog {P(u,s)}")
F=lambda r,k:(r['F'] or {}).get(k,0) or 0
near=lambda r:r['o'] and 1.5<=r['o']<=2.35  # about 43 to 65%, what this list shows
for per,q in(('1Q','@q1'),('1H','@h1')):
  for m,nm in(('player_receptions','catches'),('player_reception_yds','receiving yards'),('player_rush_yds','rush yards'),('player_rush_attempts','carries'),('player_rush_reception_yds','rush + rec yards')):
    K=lambda r,m=m,q=q:r['mk']==m+q and SM(r) and near(r)
    L_(f'{per} {nm}, all small overs',K)
    if m=='player_receptions':
      L_(f'{per} {nm} over .5, usually has one',lambda r:K(r) and r['l']==.5 and r['med'] is not None and r['med']>=1);L_(f'{per} {nm} over .5, usually has none',lambda r:K(r) and r['l']==.5 and r['med'] is not None and r['med']<1);L_(f'{per} {nm} over 1.5',lambda r:K(r) and r['l']==1.5)
    L_(f'{per} {nm}, his middle game clears it',lambda r:K(r) and r['med'] is not None and r['med']>r['l']);L_(f'{per} {nm}, his middle game does not',lambda r:K(r) and r['med'] is not None and r['med']<=r['l'])
    L_(f'{per} {nm}, over in 7+ of 10',lambda r:K(r) and r['h'] is not None and r['h']>=.7)
    for p in('RB','WR','TE','QB'):L_(f'{per} {nm}, {p}',lambda r:K(r) and r['pos']==p)
    L_(f'{per} {nm}, favored by 3+',lambda r:K(r) and r['fav'] is not None and r['fav']>=3);L_(f'{per} {nm}, underdog by 3+',lambda r:K(r) and r['fav'] is not None and r['fav']<=-3)
    L_(f'{per} {nm}, team expected 25+',lambda r:K(r) and (r['imp'] or 0)>=25);L_(f'{per} {nm}, soft top 8',lambda r:K(r) and r['rk'] and r['rk']<=8);L_(f'{per} {nm}, tough 8',lambda r:K(r) and r['rk'] and r['rk']>=25)
# the lead back kind
for q,per in(('@q1','1Q'),('@h1','1H')):
  R=lambda r,q=q:r['mk']=='player_rush_yds'+q and r['pos']=='RB' and r['o']
  for lo,hi in((.5,1),(1,5),(5,10),(10,16),(16,99)):L_(f'{per} back rush yards line {lo} to {hi}',lambda r:R(r) and lo<=r['l']<hi)
  for a,n in((.5,'50%+ of the 1Q carries'),(.65,'65%+ of the 1Q carries')):
    L_(f'{per} back rush yards, {n}',lambda r:R(r) and F(r,'q1cs')>=a);L_(f'{per} back rush yards, {n}, line under 10',lambda r:R(r) and F(r,'q1cs')>=a and r['l']<10);L_(f'{per} back rush yards, {n}, line 10+',lambda r:R(r) and F(r,'q1cs')>=a and r['l']>=10)
  L_(f'{per} back rush yards, 3+ carries a 1Q',lambda r:R(r) and F(r,'q1c')>=3);L_(f'{per} back rush yards, 3+ carries a 1Q, line under 10',lambda r:R(r) and F(r,'q1c')>=3 and r['l']<10)
  L_(f'{per} back rush yards, line well under his middle game (half)',lambda r:R(r) and r['med'] and r['l']<=.5*r['med']);L_(f'{per} back rush yards, line over his middle game',lambda r:R(r) and r['med'] is not None and r['l']>=r['med'])
  L_(f'{per} back rush yards, not much work (under 40%)',lambda r:R(r) and r['F'] and F(r,'q1cs')<.4)
for q,per in(('@q1','1Q'),('@h1','1H')):
  C=lambda r,q=q:r['mk'] in('player_receptions'+q,'player_reception_yds'+q) and SM(r) and near(r)
  L_(f'{per} catcher, 25%+ of the 1Q throws',lambda r:C(r) and F(r,'q1ts')>=.25);L_(f'{per} catcher, 2+ throws a 1Q',lambda r:C(r) and F(r,'q1t')>=2);L_(f'{per} catcher, under 10% of the 1Q throws',lambda r:C(r) and r['F'] and F(r,'q1ts')<.1)
  L_(f'{per} back, over .5 catches',lambda r:r['mk']=='player_receptions'+q and r['pos']=='RB' and r['l']==.5 and near(r))
# what pays 1.7x or better, by price
for q,per in(('@q1','1Q'),('@h1','1H')):
  for lo,hi in((1.3,1.55),(1.55,1.75),(1.75,1.95),(1.95,2.35)):L_(f'{per} small overs paying {lo} to {hi} at the book',lambda r:r['mk'].endswith(q) and SM(r) and r['o'] and lo<=r['o']<hi)
# best combination checks kept few on purpose
L_('ALL small early overs on the list now',lambda r:SM(r) and near(r) and not(r['mk']=='player_rush_yds@q1' and r['l']==.5) and not(r['mk']=='player_reception_yds@h1' and r['rk'] and r['rk']>=25))
L_('SAME, his middle game clears it',lambda r:SM(r) and near(r) and not(r['mk']=='player_rush_yds@q1' and r['l']==.5) and r['med'] is not None and r['med']>r['l'])
L_('SAME, his middle game does not',lambda r:SM(r) and near(r) and not(r['mk']=='player_rush_yds@q1' and r['l']==.5) and r['med'] is not None and r['med']<=r['l'])
