"""Tests football rules on the finished games past.py saved. Prints totals only: the log is public and must never show names, picks or odds.
Every rule is looked for in weeks 1 to 9 and checked on week 10 and later. "said" is the sportsbooks' chance, "hit" is what happened."""
import os,sys,json,re,math,random,collections,statistics as st
import past
HERE=os.path.dirname(os.path.abspath(__file__));W=sys.argv[1] if len(sys.argv)>1 else 'studywork';os.makedirs(W+'/cache',exist_ok=True)
sys.argv=['engine.py',W];exec(compile(open(HERE+'/engine.py').read().split('# --- what is needed')[0],'engine.py','exec'));TM=load_nfl()
S=past.load();random.seed(7)
GR={'elabet':'bet99','sevenbet':'bet99','lowvig':'betonlineag','jazzsports':'heritage','ballybet':'betrivers','unibet':'betrivers','courtside':'draftkings'}  # copies count once
POS={v[0]:v[1] for z,v in WHO.items() if z[0]=='nfl'};DAYS=collections.defaultdict(set)
for (s,i),P in PLAY.items():
  for d,x in P.items():DAYS[x[0]].add(d)
ALLOW={}
def rank(m,pos,op,day):  # 1 = gave up the most to that position, from earlier games only, each team 4+ games
  c=(m,pos,day)
  if c not in ALLOW:
    s=collections.Counter()
    for (sp,mk,pid),V in STAT.items():
      if sp!='nfl' or mk!=m or POS.get(pid)!=pos:continue
      P=PLAY.get(('nfl',pid),{})
      for d,v in V.items():
        if d<day and d in P:s[P[d][0]]+=v
    n={t:sum(d<day for d in D) for t,D in DAYS.items()};T=[t for t in n if n[t]>=4];ALLOW[c]={t:i+1 for i,t in enumerate(sorted(T,key=lambda t:-s[t]/n[t]))} if len(T)>=28 else {}
  return ALLOW[c].get(op)
lt=lambda x:math.log(x+.5)
R=[];TD=[];OFF=[];used=0;books=collections.Counter()
for gid,g in S['g'].items():
  if not g['r']:continue
  t0=pd.Timestamp(g['t']);date=t0.tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')];late=date>='2026-11-10'
  if not A or not H:continue
  used+=1;P=collections.defaultdict(lambda:collections.defaultdict(dict));F=collections.defaultdict(dict)
  for b,mk,p,pt,o,u in g['r']:
    if b=='underdog' or mk.endswith('+') or mk in('spreads','totals'):continue
    b=GR.get(b,b);k=key(p)
    if mk=='player_1st_td':
      if o is not None:F[b][k]=ip(o)
    elif mk=='player_anytime_td':
      if o is not None and pt in(None,.5):q=ip(o);P[k,mk][.5].setdefault(b,q/(q+ip(u)) if u else q*.95)
    elif o is not None and u is not None and pt is not None and pt%1 and 1<=ip(o)+ip(u)<1.2:P[k,mk][pt].setdefault(b,ip(o)/(ip(o)+ip(u)))
  for b,v in F.items():
    if len(v)>=15:
      for k,q in fair1(v).items():P[k,'player_1st_td'][.5][b]=q
  for (k,mk),N in P.items():
    w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
    if not w or date not in PLAY.get(('nfl',w[0]),{}):continue
    pid=w[0];pl=PLAY['nfl',pid];V=STAT.get(('nfl',mk,pid),{});a=V.get(date,0);L=[V.get(z,0) for z in sorted(pl) if z<date][-10:];op=pl[date][0];base=mk.partition('@')[0]
    mn={}  # each book's main number
    for pt,v in N.items():
      for b,q in v.items():
        if b not in mn or abs(q-.5)<abs(mn[b][1]-.5):mn[b]=(pt,q)
    C=[(pt,v) for pt,v in N.items() if len(v)>=3]
    if C:
      pt,v=min(C,key=lambda c:abs(st.median(c[1].values())-.5));f=st.median(v.values());rk=rank(mk,w[1],op,date) if base not in('player_1st_td','player_sacks') else None
      r=dict(p=pid,d=date,g=gid,mk=mk,pos=w[1],l=pt,f=f,y=int(a>pt),late=late,h=sum(z>pt for z in L)/len(L) if len(L)>=5 else None,rk=rk,mt=0 if not rk else 1 if rk<=8 else -1 if rk>=25 else 0,known=bool(rk),n=len(v));(TD if 'td' in base and 'pass' not in base else R).append(r);books.update(v)
    if len(mn)>=4 and '@' not in mk and 'td' not in mk:  # the book furthest from the rest, once per bet
      best=None
      for b,(pt,q) in mn.items():
        o_=[1/(1+math.exp(MVK.get(mk,1.5)*(lt(pt)-lt(l))-math.log(z/(1-z)))) for c,(l,z) in mn.items() if c!=b and .03<z<.97 and abs(lt(pt)-lt(l))<.45]
        if len(o_)>=3 and .46<=q<=.54:
          d=st.median(o_)-q
          if best is None or abs(d)>abs(best[0]):best=(d,st.median(o_),pt)
      if best and best[0]:OFF.append(dict(g=gid,mk=mk,pos=w[1],late=late,d=abs(best[0]),f=best[1] if best[0]>0 else 1-best[1],y=int(a>best[2]) if best[0]>0 else int(a<best[2])))
def ci(Q):
  G=collections.defaultdict(list);[G[r['g']].append(r['y']-r['f']) for r in Q];v=[(sum(x),len(x)) for x in G.values()];b=sorted((lambda s:sum(x for x,_ in s)/sum(n for _,n in s))(random.choices(v,k=len(v))) for _ in range(600));return 100*b[15],100*b[-16]
def show(n,Q,least=25):
  a,b=[r for r in Q if not r['late']],[r for r in Q if r['late']];D=lambda q:f"{100*(st.mean(r['y'] for r in q)-st.mean(r['f'] for r in q)):+5.1f} ({len(q)})" if len(q)>=least else f"   -  ({len(q)})"
  if len(Q)<least:return
  lo,hi=ci(Q);x=[(st.mean(r['y'] for r in q)-st.mean(r['f'] for r in q)) for q in(a,b) if len(q)>=least];print(f"{n:42} said {100*st.mean(r['f'] for r in Q):4.1f} hit {100*st.mean(r['y'] for r in Q):4.1f} gap {100*st.mean(r['y']-r['f'] for r in Q):+5.1f} [{lo:+.1f} to {hi:+.1f}] | wk1-9 {D(a)} | wk10+ {D(b)}{'  HOLDS' if len(x)==2 and x[0]*x[1]>0 and lo*hi>0 else ''}")
T=lambda m:LAB['nfl'].get(m,m);full=[r for r in R if '@' not in r['mk']];early=[r for r in R if '@' in r['mk']];M=sorted({r['mk'] for r in full})
print(f"Games used {used}, player bets {len(full)}, 1Q and 1H bets {len(early)}, touchdown bets {len(TD)}, books {len(books)}")
print('\n1 EVERY OVER (a minus means unders won)');show('all overs',full);[show('  '+T(m),[r for r in full if r['mk']==m]) for m in M]
print('\n2 MATCHUP, 8 softest and 8 toughest defenses');K=[r for r in full if r['known']]
for n,t in(('good',1),('average',0),('tough',-1)):show(n,[r for r in K if r['mt']==t])
for m in M:
  for n,t in(('good',1),('tough',-1)):show(f'  {T(m)}, {n}',[r for r in K if r['mk']==m and r['mt']==t])
for p in('QB','RB','WR','TE'):
  for n,t in(('good',1),('tough',-1)):show(f'  {p}, {n}',[r for r in K if r['pos']==p and r['mt']==t])
print('\n3 STREAKS (last 10, 5 games or more)');Q=[r for r in full if r['h'] is not None]
for n,c in(('hot 6+ of 10',lambda h:h>=.6),('very hot 8+',lambda h:h>=.8),('middle',lambda h:.3<h<.6),('cold 0-3',lambda h:h<=.3)):show(n,[r for r in Q if c(r['h'])])
for m in M:show(f'  {T(m)}, hot',[r for r in Q if r['mk']==m and r['h']>=.6]);show(f'  {T(m)}, cold',[r for r in Q if r['mk']==m and r['h']<=.3])
print('\n4 TOGETHER');K=[r for r in Q if r['known']]
for n,c in(('good and hot',lambda r:r['mt']>0 and r['h']>=.6),('good, not hot',lambda r:r['mt']>0 and r['h']<.6),('tough and hot',lambda r:r['mt']<0 and r['h']>=.6),('tough and cold',lambda r:r['mt']<0 and r['h']<=.3)):show(n,[r for r in K if c(r)])
print('\n5 ONE BOOK OFF FROM THE REST: the easy side (break-even 53.7)')
for d in(.01,.02,.03,.05):show(f'off by {100*d:.0f}+ points',[r for r in OFF if r['d']>=d])
for m in M:show(f'  {T(m)}, 2+',[r for r in OFF if r['mk']==m and r['d']>=.02])
print('\n6 1ST QUARTER AND 1ST HALF');show('all',early)
for m in sorted({r['mk'] for r in early}):
  show('  '+T(m),[r for r in early if r['mk']==m])
  for n,t in(('good',1),('tough',-1)):show(f'    {T(m)}, {n}',[r for r in early if r['known'] and r['mk']==m and r['mt']==t])
show('hot',[r for r in early if (r['h'] or 0)>=.6]);show('cold',[r for r in early if r['h'] is not None and r['h']<=.3])
print('\n7 TOUCHDOWNS')
for m in('player_anytime_td','player_1st_td'):
  Z=[r for r in TD if r['mk']==m];show(T(m),Z)
  for lo,hi in((0,.1),(.1,.2),(.2,.35),(.35,.5),(.5,1)):show(f'  said {100*lo:.0f} to {100*hi:.0f}%',[r for r in Z if lo<=r['f']<hi])
  for p in('QB','RB','WR','TE'):show(f'  {p}',[r for r in Z if r['pos']==p])
  for n,t in(('good',1),('tough',-1)):show(f'  {n} matchup',[r for r in Z if r['known'] and r['mt']==t])
print('\n8 RUNNING BETS AGAINST TOUGH RUN DEFENSES (rush yards, attempts, longest rush), UNDERS')
RUN=('player_rush_yds','player_rush_attempts','player_rush_longest');fl=lambda Q:[dict(r,f=1-r['f'],y=1-r['y']) for r in Q];Z=[r for r in full if r['mk'] in RUN and r['known']]
for n,lo,hi in(('toughest 1-4',29,32),('5-8',25,28),('9-12',21,24),('13-20',13,20),('softest 12',1,12)):show(n,fl([r for r in Z if lo<=r['rk']<=hi]))
TR=[r for r in Z if r['mt']<0]
for p in('QB','RB','WR'):show('  tough, '+p,fl([r for r in TR if r['pos']==p]))
for n,c in(('cold',lambda h:h<=.3),('middle',lambda h:.3<h<.6),('hot',lambda h:h>=.6)):show('  tough, '+n,fl([r for r in TR if r['h'] is not None and c(r['h'])]))
for lo,hi in((0,8),(8,15),(15,40),(40,200)):show(f'  tough, rush yards line {lo} to {hi}',fl([r for r in TR if r['mk']=='player_rush_yds' and lo<=r['l']<hi]))
seen={};[seen.setdefault((r['g'],r['p']),r) for r in sorted(TR,key=lambda r:RUN.index(r['mk']))];show('one bet per player',fl(list(seen.values())))
print('\n9 OLD AND NEW PICK RULES, best legs of each week (one per player, no two of one kind over 2, one per game)')
OKB={'player_pass_tds','player_pass_interceptions'}
def ez(r):return 0 if not r['rk'] else (33-2*r['rk'])/31
def old(r):e=ez(r);return .04*((r['h'] if r['h'] is not None else .5)-.5)+.037*(min(0,e) if r['pos']=='RB' else e)
def new(r):e=min(0,ez(r));return .04*((r['h'] if r['h'] is not None else .5)-.5)+.037*e-(.11 if r['mk'] in RUN and r['mt']<0 else 0)
def pick(P,z):
  L=[]
  for v,r in sorted(P,key=lambda x:-x[0]):
    if len(L)<z and all(q['p']!=r['p'] and q['g']!=r['g'] for q in L) and sum(q['mk']==r['mk'] for q in L)<2:L.append(r)
  return L
W=collections.defaultdict(list);[W[r['d']].append(r) for r in full if r['known'] and .46<=r['f']<=.54]  # near even, like Underdog's 1x lines
for z in(3,5,8):
  for n,fn in(('old rules, overs',lambda Q:[(r['f']/.5373+old(r),r) for r in Q]),('new rules, overs',lambda Q:[(r['f']/.5373+new(r),r) for r in Q]),('new rules, plus running unders',lambda Q:[(r['f']/.5373+new(r),r) for r in Q]+[((1-r['f'])/.5373+.11,dict(r,f=1-r['f'],y=1-r['y'])) for r in Q if r['mk'] in RUN and r['mt']<0])):
    show(f'{n}, best {z} a day',[r for Q in W.values() for r in pick(fn(Q),z)])
print('\n10 SAME RULES, the top slice of every near-even line each week (more bets, so a clearer answer)')
for sh in(.1,.2,.33):
  for n,fn in(('old rules, overs',lambda Q:[(r['f']/.5373+old(r),r) for r in Q]),('no good-matchup boost',lambda Q:[(r['f']/.5373+min(old(r),old(r)-.037*max(0,0 if r['pos']=='RB' else ez(r))),r) for r in Q]),('new rules, overs',lambda Q:[(r['f']/.5373+new(r),r) for r in Q]),('new, plus running unders',lambda Q:[(r['f']/.5373+new(r),r) for r in Q]+[((1-r['f'])/.5373+.11,dict(r,f=1-r['f'],y=1-r['y'])) for r in Q if r['mk'] in RUN and r['mt']<0])):
    T_=[]
    for Q in W.values():
      p=sorted(fn(Q),key=lambda x:-x[0]);T_+=[r for _,r in p[:max(1,int(sh*len(Q)))]]
    show(f'top {100*sh:.0f}%, {n}',T_)
print('\nHOLDS = same direction in both halves and past the noise overall. With this many lines a few will hold by luck.')
