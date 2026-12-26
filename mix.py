"""Our two football unders (rushing against a top 8 run defense, receiving yards for a cold player) mixed with his recent games, the line moving and who he is. The owner asked Dec 26, 2026 about Aaron Jones under 9.5 longest rush: over in 6 of 10, against a top 3 run defense.
Season = sportsbooks' closing lines, last month = Underdog's own. Everything is the UNDER unless it says over. Prints totals only."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'moves.py')).read().split("print('Games',len(U)")[0])
RU=('player_rush_yds','player_rush_attempts','player_rush_longest');SR=[r for r in (full if 'full' in globals() else R) if '@' not in r['mk'] and .4<=r['f']<=.6]
flip=lambda Q:[dict(r,f=1-r['f'],y=1-r['y']) for r in Q]
# his last 10 against the number, for both sets
LG={}
def last(r,l):
  c=(r.get('p'),r['mk'],r['d'])
  if c not in LG:pl=PLAY.get(('nfl',c[0]),{});V=STAT.get(('nfl',c[1],c[0]),{});LG[c]=[V.get(z,0) for z in sorted(pl) if z<c[2]]
  return LG[c][-10:]
def dress(r,l):L=last(r,l);return dict(r,ln=l,L_=L,hh=sum(z>l for z in L)/len(L) if len(L)>=5 else None,av=st.mean(L)/l if len(L)>=5 and l else None,l3=sum(z>l for z in L[-3:]) if len(L)>=5 else None,l5=sum(z>l for z in L[-5:]) if len(L)>=5 else None,sd=max(L[-10:])/l if len(L)>=5 and l else None)
A=[dress(r,r['l']) for r in SR];B=[dress(x,x['seg'][-1][1]) for x in FG];mv_=lambda x:x['seg'][-1][1]/x['seg'][0][1]-1 if x['seg'][0][1] else 0
def go(n,c,ov=False):
  a=[r for r in A if c(r)];b=[x for x in B if c(x)]
  show(n+(' OVER' if ov else ''),a if ov else flip(a));sv('    Underdog'+(' over' if ov else ''),[fin(x,'o' if ov else 'u') for x in b],25)
ru=lambda r:r['mk'] in RU and r['mt']<0;cu=lambda r:r['mk']=='player_reception_yds' and r['hh'] is not None and r['hh']<=.3;H=lambda lo,hi:lambda r:r['hh'] is not None and lo-.001<=r['hh']<=hi+.001
BK=((0,.3,'over in 0 to 3 of 10'),(.31,.5,'4 or 5 of 10'),(.51,1,'6+ of 10'),(.7,1,'7+ of 10'))
print('RUSHING UNDER, TOP 8 RUN DEFENSE');go('all',ru)
for lo,hi,n in BK:go(n,lambda r:ru(r) and H(lo,hi)(r))
for m in RU:
  for lo,hi,n in BK[:3]:go(f'  {T(m)}, {n}',lambda r:ru(r) and r['mk']==m and H(lo,hi)(r))
for p in('RB','QB'):
  for lo,hi,n in BK[:3]:go(f'  {p}, {n}',lambda r:ru(r) and r['pos']==p and H(lo,hi)(r))
go('his average is 15%+ over the line',lambda r:ru(r) and r['av'] and r['av']>=1.15);go('his average is under the line',lambda r:ru(r) and r['av'] and r['av']<1)
go('under in each of his last 3',lambda r:ru(r) and r['l3']==0);go('over in each of his last 3',lambda r:ru(r) and r['l3']==3);go('top 4 run defense, 6+ of 10',lambda r:ru(r) and r['rk']>=29 and H(.51,1)(r));go('top 4 run defense, 0 to 5 of 10',lambda r:ru(r) and r['rk']>=29 and H(0,.5)(r))
print('\nRUSHING AGAINST EVERYONE ELSE')
for lo,hi,n in BK:go('average defense, '+n,lambda r:r['mk'] in RU and r['mt']==0 and r['rk'] and H(lo,hi)(r))
for lo,hi,n in BK:go('soft defense, '+n,lambda r:r['mk'] in RU and r['mt']>0 and H(lo,hi)(r),True)
print('\nRECEIVING YARDS UNDER, COLD PLAYER');go('all',cu)
for t,n in((-1,'top 8 defense'),(0,'average'),(1,'soft')):go(n,lambda r:cu(r) and r['mt']==t and r['rk'])
go('0 to 1 of 10',lambda r:cu(r) and r['hh']<=.15);go('2 or 3 of 10',lambda r:cu(r) and r['hh']>.15);go('under in each of his last 3',lambda r:cu(r) and r['l3']==0);go('over in 1+ of his last 3',lambda r:cu(r) and r['l3'])
go('line under 20',lambda r:cu(r) and r['ln']<20);go('line 20 to 40',lambda r:cu(r) and 20<=r['ln']<40);go('line 40+',lambda r:cu(r) and r['ln']>=40)
print('\nRECEIVING YARDS, tough defense and form')
for lo,hi,n in BK:go('top 8 defense, '+n,lambda r:r['mk']=='player_reception_yds' and r['mt']<0 and H(lo,hi)(r))
print('\nDID THE LINE MOVE, Underdog only, from its first number to its last')
for lab,S_ in(('rushing under, top 8',ru),('cold receiving under',cu),('all rushing',lambda r:r['mk'] in RU),('all receiving yards',lambda r:r['mk']=='player_reception_yds')):
  for n,c in(('dropped 10%+',lambda x:mv_(x)<=-.1),('about the same',lambda x:-.1<mv_(x)<.1),('rose 10%+',lambda x:mv_(x)>=.1)):
    Q=[x for x in B if S_(x) and c(x)];sv(f'{lab}, {n}, under',[fin(x,'u') for x in Q],25);sv(f'{lab}, {n}, over',[fin(x,'o') for x in Q],25)
print('\nBOTH SIGNS AGREE OR CLASH, one bet per player and game')
def uniq(Q):
  o={}
  for r in sorted(Q,key=lambda r:r['mk']!='player_rush_yds'):o.setdefault((r['p'],r['g']),r)
  return list(o.values())
for n,c in(('agree: top 8 and 5 or fewer of 10',lambda r:ru(r) and H(0,.5)(r)),('clash: top 8 but 6+ of 10',lambda r:ru(r) and H(.51,1)(r))):show(n,flip(uniq([r for r in A if c(r)])));sv('    Underdog',[fin(x,'u') for x in uniq([x for x in B if c(x)])],25)
