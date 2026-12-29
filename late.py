"""Players Underdog posts late (his ask, Dec 28, 2026): is a rushed number a weak one? Underdog's own number history, one month. Totals only. python late.py"""
import os
HERE0=os.path.dirname(os.path.abspath(__file__));exec(open(HERE0+'/early.py').read().split('\nimport itertools')[0])
FULL=lambda mk:not('@' in mk or 'td' in mk or 'sacks' in mk or 'interception' in mk or 'targets' in mk)
post=collections.defaultdict(float)
for gid,g in U.items():
  for p,mk,seg in g['r']:
    if seg and FULL(mk):post[gid,key(p)]=max(post.get((gid,key(p)),0),max(z[0] for z in seg))
nk_=lambda x:NAMEK[x['g']].get(x['p'])
NK=lambda x:post.get((x['g'],nk_(x)),0) or max(z[0] for z in x['seg'])
print('LK names matched',sum((x['g'],nk_(x)) in post for x in X),'of',len(X))
def osn(b):
  return PLAY['nfl',b['p']][b['d']][2][0]
tm=lambda x:(PLAY.get(('nfl',x['p']),{}).get(x['d']) or [None]*4)[3]
team=collections.defaultdict(dict)
XX=[x for x in X if FULL(x['mk']) and x['seg']]
for x in XX:team[x['g'],tm(x)][x['p']]=NK(x)
def loads(x):  # his work that day against his last 4 games
  c=STAT.get(('nfl','player_rush_attempts',x['p']),{});r=STAT.get(('nfl','player_receptions',x['p']),{});D=[z for z in sorted(PLAY.get(('nfl',x['p']),{})) if z<x['d']][-4:]
  return (c.get(x['d'],0)+r.get(x['d'],0),st.mean(c.get(z,0)+r.get(z,0) for z in D)) if len(D)>2 else None
EK={(x['g'],x['p'],x['mk']):k for k,(x,_,_) in enumerate(E)}
B=[]
for x in XX:
  sg=x['seg'];f=sg[0];t=NK(x);oth=[v for p,v in team[x['g'],tm(x)].items() if p!=x['p']]
  if len(oth)<3:continue
  gap=st.median(oth)-t;own=t-max(z[0] for z in sg);pt=lambda h:at(sg,h) or f
  B.append(dict(x=x,g=x['g'],p=x['p'],d=x['d'],mk=x['mk'],t=t,gap=gap,own=own,f=f,h=pt(max(0,f[0]-.5)),l=sg[-1]))
def side(b,w,s):
  z=b[w];l=z[1];o,u=(z[2],z[3]) if w!='l' else (z[4],z[5])
  if not o or not u or b['x']['a']==l:return None
  m=slipx(o,u)[s=='u']
  return (int((b['x']['a']>l)==(s=='o')),1/(1.866*m),1.866*m) if m else None
def row(n,R):
  if len(R)<25:print(f"LK {n:44} {len(R)} bets, too few");return
  for w,wn in(('f','first number'),('l','last number')):
    o=[]
    for s in 'ou':
      G=collections.defaultdict(list)
      for b in R:
        z=side(b,w,s)
        if z:G[b['g']].append(z)
      v=list(G.values());A=[z for q in v for z in q]
      if not A:continue
      bk=sorted((lambda q:sum(z[0]*z[2] for c in q for z in c)/sum(map(len,q)))(random.choices(v,k=len(v))) for _ in range(500))
      ds=sorted(G,key=lambda g:KO[g]);h=len(ds)//2;hh=[(lambda a:round(st.mean(z[0]*z[2] for z in a),2) if len(a)>9 else '-')([z for g in q for z in G[g]]) for q in(ds[:h],ds[h:])]
      o.append(f"{'over' if s=='o' else 'under'} {100*st.mean(z[0] for z in A):.1f} hit, {100*st.mean(z[1] for z in A):.1f} needed, back {st.mean(z[0]*z[2] for z in A):.2f} [{bk[25]:.2f} {bk[-26]:.2f}] halves {hh[0]} {hh[1]}")
    print(f"LK {n:44} {wn:12} {len(R)} bets {len({(b['g'],b['p']) for b in R})} players {len({b['g'] for b in R})} games | "+' | '.join(o))
print('LK all bets',len(B),'games',len({b['g'] for b in B}))
pl={(b['g'],b['p']):(b['t'],b['gap']) for b in B};print('LK players posted: in the last 24 h',sum(t<=24 for t,_ in pl.values()),'12 h',sum(t<=12 for t,_ in pl.values()),'6 h',sum(t<=6 for t,_ in pl.values()),'2 h',sum(t<=2 for t,_ in pl.values()),'| a day after teammates',sum(g>=24 for _,g in pl.values()),'of',len(pl))
row('everyone',B);row('up with teammates (within 12 h)',[b for b in B if abs(b['gap'])<12])
LATE=lambda b,h:b['gap']>=h
for h in(12,24,48):row(f'{h} h+ after teammates',[b for b in B if LATE(b,h)])
for h in(24,12,6,3):row(f'late and inside {h} h of kickoff',[b for b in B if LATE(b,6) and b['t']<=h])
Lt=[b for b in B if LATE(b,24)]
for n,c in(('back',lambda b:b['x']['pos'] in('RB','FB')),('receiver',lambda b:b['x']['pos']=='WR'),('tight end',lambda b:b['x']['pos']=='TE'),('quarterback',lambda b:b['x']['pos']=='QB'),('kicker',lambda b:b['x']['pos'] in('K','PK')),('rushing',lambda b:'rush' in b['mk']),('catches, yards',lambda b:'recep' in b['mk'] and 'rush' not in b['mk']),('longest',lambda b:'longest' in b['mk'])):row('24 h+ late, '+n,[b for b in Lt if c(b)])
def lvl(b):  # number against his own usual
  V=[z for z in b['x']['L'] if z is not None];return b['f'][1]/max(.5,st.mean(V[-5:])) if len(V)>=4 else None
row('24 h+ late, number 25%+ over his usual',[b for b in Lt if (lvl(b) or 0)>=1.25]);row('24 h+ late, number near his usual',[b for b in Lt if lvl(b) and .85<=lvl(b)<1.25]);row('24 h+ late, number 15%+ under his usual',[b for b in Lt if lvl(b) and lvl(b)<.85])
row('on time, number 25%+ over his usual',[b for b in B if abs(b['gap'])<12 and (lvl(b) or 0)>=1.25])
row('extra bet added 24 h+ after his others',[b for b in B if b['own']>=24])
def mv(n,R):
  R=[b for b in R if b['f'][1]];up=sum(b['l'][1]>b['f'][1] for b in R);dn=sum(b['l'][1]<b['f'][1] for b in R);print(f"LK MOVED {n}: number went up {100*up/max(1,len(R)):.0f}%, down {100*dn/max(1,len(R)):.0f}% of {len(R)}, average {100*st.mean((b['l'][1]-b['f'][1])/max(b['f'][1],1) for b in R):+.1f}%")
mv('on time',[b for b in B if abs(b['gap'])<12]);mv('24 h+ late',Lt);mv('inside 12 h',[b for b in B if LATE(b,6) and b['t']<=12])
# where 3 books are up as well: does the late number leave a better price?
for n,c in(('on time',lambda b:abs(b['gap'])<12),('12 h+ late',lambda b:LATE(b,12)),('24 h+ late',lambda b:LATE(b,24))):
  for lab,lo,hi in((' worth .97+',.97,9),(' worth .90 to .97',.9,.97)):
    A=[]
    for b in B:
      k=EK.get((b['g'],b['p'],b['mk']))
      if k is None or not c(b):continue
      done=set()
      for T in E[k][1]:
        if T>KO[b['g']]-300:break
        for s in 'ou':
          if s in done:continue
          r=rowof(k,T,s)
          if r and lo<=r['raw']<hi and r['dec']<=1.951:A.append(r);done.add(s)
    for s,sn in(('o','overs'),('u','unders')):
      Z=[r for r in A if r['s']==s]
      if len(Z)>9:print(f"LK PRICE {n}{lab} {sn}: {len(Z)} bets, said {100*st.mean(r['f'] for r in Z):.1f}, hit {100*st.mean(r['y'] for r in Z):.1f}, back {st.mean(r['y']*r['dec'] for r in Z)/1.87*1.866:.2f}")
# how fast do the books follow
dl=[]
for b in Lt:
  v=sorted((s[0][0] for s in BK.get((b['g'],NAMEK[b['g']].get(b['p']),b['mk']),{}).values()),reverse=True);dl.append((b['f'][0],v))
print('LK of the 24 h+ late bets, at Underdog\'s first post: no book up',sum(not any(t>=f for t in v) for f,v in dl),'1 or 2',sum(0<sum(t>=f for t in v)<3 for f,v in dl),'3+',sum(sum(t>=f for t in v)>2 for f,v in dl))
