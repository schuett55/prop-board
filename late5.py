"""Late posted players run again, stricter, plus every other prop looked at the same way (his ask, Dec 28, 2026, 10:28 PM). Totals only. python late3.py"""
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

C=lambda b:'recep' in b['mk'] and 'rush' not in b['mk']
up=collections.defaultdict(dict)
for x in XX:up[x['g'],tm(x)][x['p']]=NK(x)
def live_gap(b):  # only what could be seen when he was posted
  z=[v for p,v in up[b['g'],tm(b['x'])].items() if p!=b['p'] and v>=b['t']];return st.median(z)-b['t'] if len(z)>=4 else None
for b in B:b['lg']=live_gap(b);b['sn']=osn(b)
S1=[b for b in B if b['sn']>0]
row1=lambda n,R:row(n,R)

def psh(p,d):  # his snaps in the 4 games BEFORE this one
  V=[v[2][0] for z,v in sorted(PLAY.get(('nfl',p),{}).items()) if z<d and v[2]][-4:];return st.mean(V) if len(V)>1 else None
def ups(b):return sum(v>=b['t'] for p,v in up[b['g'],tm(b['x'])].items() if p!=b['p'])
Y_=[b for b in B if b['mk']=='player_reception_yds'];sm=lambda b:b['f'][1]<10;L24=lambda b:b['lg'] is not None and b['lg']>=24
print('LK == FAIR AGAIN, nothing from the game itself used')
row('late 24 h+',[b for b in Y_ if L24(b)]);row('late 24 h+, 7+ teammates already up',[b for b in Y_ if L24(b) and ups(b)>=7]);row('late 24 h+, 9+ teammates already up',[b for b in Y_ if L24(b) and ups(b)>=9])
row('late 24 h+, number under 10',[b for b in Y_ if L24(b) and sm(b)]);row('late 24 h+, number 10+',[b for b in Y_ if L24(b) and not sm(b)]);row('late, under 10, back or tight end',[b for b in Y_ if L24(b) and sm(b) and b['x']['pos'] in('RB','FB','TE')])
row('NOT late, number under 10',[b for b in Y_ if not L24(b) and sm(b)])
for lo,hi in((0,20),(20,40),(40,60),(60,101)):
  row(f'usual snaps {lo} to {hi}%, any time',[b for b in Y_ if psh(b['p'],b['d']) is not None and lo<=psh(b['p'],b['d'])<hi]);row(f'usual snaps {lo} to {hi}%, late',[b for b in Y_ if L24(b) and psh(b['p'],b['d']) is not None and lo<=psh(b['p'],b['d'])<hi])
row('inside a day of kickoff, late',[b for b in Y_ if L24(b) and b['t']<=24]);row('inside a day, late, under 10',[b for b in Y_ if L24(b) and b['t']<=24 and sm(b)])

row1=row
print('LK == EVERY PROP, each side, many cuts, Underdog\'s month, first number and last number')
ALL=[]
for x in X:
  mk=x['mk'];sg=x['seg']
  if not sg or x['p'] is None:continue
  try:s_=psh(x['p'],x['d'])
  except Exception:s_=None
  V=[z for z in x['L'] if z is not None][-5:];us=sg[-1][1]/max(.5,st.mean(V)) if len(V)>=4 else None;t=NK(x) if FULL(mk) else None;oth=[v for p,v in team[x['g'],tm(x)].items() if p!=x['p'] and t is not None and v>=t]
  lg=st.median(oth)-t if len(oth)>=4 else None;ch=sg[-1][1]-sg[0][1]
  for w in(0,-1):
    z=sg[w];o,u=(z[2],z[3]) if w==0 else (z[4],z[5])
    if not o or not u or x['a']==z[1]:continue
    m=slipx(o,u);q=ip(o)/(ip(o)+ip(u))
    for s in 'ou':
      if not m[s=='u']:continue
      cut=['all',str(x['pos'])]
      if lg is not None:cut.append('late' if lg>=24 else 'on time')
      if us is not None:cut.append('number 20%+ over his usual' if us>=1.2 else 'number 20%+ under his usual' if us<=.8 else 'number near usual')
      if s_ is not None:cut.append('usually under 40% of snaps' if s_<40 else 'usually 70%+ snaps' if s_>=70 else 'usually 40 to 70% snaps')
      if x['rk']:cut.append('soft defense' if x['rk']<=8 else 'tough defense' if x['rk']>=25 else 'middle defense')
      if w==-1 and ch:cut.append('number went up' if ch>0 else 'number came down')
      pr=1.866*m[s=='u'];cut.append('pays under 1.7x' if pr<1.7 else 'pays over 1.95x' if pr>1.96 else 'pays about even')
      ALL.append((mk,s,w,cut,x['g'],x['p'],int((x['a']>z[1])==(s=='o')),pr,q if s=='o' else 1-q))
CELL=collections.defaultdict(list)
for i,a in enumerate(ALL):
  for c in a[3]:
    if c=='on snaps':continue
    CELL[a[0],a[1],a[2],c].append(i)
CELL={k:v for k,v in CELL.items() if len(v)>=60 and len({ALL[i][4] for i in v})>=20}
gd={g:KO[g] for g in {a[4] for a in ALL}};mid=st.median(gd.values())
def score(ys):
  o={}
  for k,v in CELL.items():
    G=collections.defaultdict(lambda:[0,0]);h=[[],[]]
    for i in v:
      e=ys[i]*ALL[i][7];G[ALL[i][4]][0]+=e;G[ALL[i][4]][1]+=1;h[gd[ALL[i][4]]>mid].append(e)
    n=len(v);m=sum(g[0] for g in G.values())/n;se=math.sqrt(sum((g[0]-m*g[1])**2 for g in G.values()))/n or 9
    o[k]=(m,(m-1)/se,st.mean(h[0]) if len(h[0])>19 else 0,st.mean(h[1]) if len(h[1])>19 else 0,n)
  return o
good=lambda r:r[1]>=1.65 and r[2]>1.03 and r[3]>1.03
R0=score([a[6] for a in ALL]);print('LK SCAN looks',len(CELL),'stand out',sum(good(r) for r in R0.values()))
nu=[]
for t in range(60):  # luck: the same bets with results drawn from Underdog's own chances, one draw a player
  U_={};ys=[]
  for a in ALL:
    fam=(a[4],a[5],'c' if 'recep' in a[0] and 'rush' not in a[0] else 'r' if 'rush' in a[0] else a[0]);r_=U_.setdefault(fam,random.random());p=a[8];ys.append(int(r_<p) if a[1]=='o' else int(r_>=1-p))
  z=score(ys);nu.append((sum(good(r) for r in z.values()),max(r[1] for r in z.values())))
print('LK SCAN by luck alone about',round(st.mean(a for a,_ in nu),1),'would stand out, most in 60 tries',max(a for a,_ in nu),'| best strength by luck: middle',round(st.median(b for _,b in nu),2),'top 5%',round(sorted(b for _,b in nu)[56],2))
for k,r in sorted(R0.items(),key=lambda z:-z[1][1]):
  if good(r) or r[1]>=1.65:
    v=CELL[k];print(f"LK STAND {k[0][7:]:24} {'over ' if k[1]=='o' else 'under'} {'first' if k[2]==0 else 'last '} {k[3]:30} {r[4]:4} bets {len({(ALL[i][4],ALL[i][5]) for i in v})} players hit {100*st.mean(ALL[i][6] for i in v):.1f} needed {100*st.mean(1/ALL[i][7] for i in v):.1f} back {r[0]:.2f} halves {r[2]:.2f} {r[3]:.2f} strength {r[1]:.1f}")
print('LK == BEST SIDE OF EACH KIND, last number')
for mk in sorted({k[0] for k in R0}):
  print('LK KIND',f"{mk[7:]:28}",' | '.join(f"{'over' if s=='o' else 'under'} {R0[mk,s,-1,'all'][0]:.2f} ({R0[mk,s,-1,'all'][2]:.2f}, {R0[mk,s,-1,'all'][3]:.2f}; {R0[mk,s,-1,'all'][4]})" for s in 'ou' if (mk,s,-1,'all') in R0))
