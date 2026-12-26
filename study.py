"""Tests football rules on the finished games past.py saved. Prints totals only: the log is public and must never show names, picks or odds.
Every rule is looked for in weeks 1 to 9 and checked on week 10 and later. "said" is the sportsbooks' chance, "hit" is what happened."""
import os,sys,json,re,math,random,collections,statistics as st
import past
HERE=os.path.dirname(os.path.abspath(__file__));W=sys.argv[1] if len(sys.argv)>1 else 'studywork';os.makedirs(W+'/cache',exist_ok=True);CDIR=W+'/cache'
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
print('\n11 NEW IDEAS (each is the OVER unless it says under). HOLDS as below')
PB=pd.read_parquet(f'{CDIR}/pbp{NFLY}.parquet') if os.path.exists(f'{CDIR}/pbp{NFLY}.parquet') else None
WXD={}
if PB is not None:
  for (gd,h),q in PB.groupby([PB.game_date.astype(str).str[:10],'home_team']):
    t_=next((str(z) for z in q.weather.dropna()),'');rf=next((str(z) for z in q.roof.dropna()),'');w_,c_=re.search(r'Wind:[^0-9]*(\d+)',t_),re.search(r'Temp:\s*(-?\d+)',t_);out_=rf in('outdoors','open');WXD[gd,h]=(int(w_[1]) if w_ and out_ else None,int(c_[1]) if c_ and out_ else None,rf,bool(re.search('rain|snow|shower',t_,re.I)) and out_)
SPR={}
for gid,g in S['g'].items():
  A,H=[TM.get(g[x].split()[-1]) for x in('a','h')];sp_,to_=collections.defaultdict(list),collections.defaultdict(list)
  for b,mk,p,pt,o,u in g['r']:
    if mk=='spreads' and p==g['h'] and o is not None and pt is not None:sp_[pt].append(abs(ip(o)-.524))
    if mk=='totals' and o is not None and pt is not None:to_[pt].append(abs(ip(o)-.524))
  pickm=lambda D:max(D,key=lambda k:(sum(z<.03 for z in D[k]),len(D[k]))) if D else None
  SPR[gid]=(A,H,pickm(sp_),pickm(to_))
TEAMD=collections.defaultdict(set)
for (sp,i),P_ in PLAY.items():
  if sp=='nfl':
    for d,x in P_.items():TEAMD[x[3]].add(d)
SN={i:{d:(x[2][0] if x[2] else 0) or 0 for d,x in P_.items()} for (sp,i),P_ in PLAY.items() if sp=='nfl'}
def regular_out(tm,pos,pid,d):  # a teammate at a skill spot with half the snaps or more who played the team's last game but not this one
  pd_=[z for z in sorted(TEAMD[tm]) if z<d]
  if not pd_:return []
  o=[]
  for i,Q_ in SN.items():
    if i!=pid and d not in Q_ and pd_[-1] in Q_ and POS.get(i) in('RB','WR','TE','QB') and PLAY['nfl',i][pd_[-1]][3]==tm and st.mean([v for z,v in sorted(Q_.items()) if z<d][-4:])>=50:o.append(POS[i])
  return o
OC={}
for r in full:
  P_=PLAY['nfl',r['p']];x=P_[r['d']];A,H,sp_,to_=SPR[r['g']];tm=x[3];r['tm']=tm;r['home']=tm==H;r['fav']=None if sp_ is None else (-sp_ if tm==H else sp_);r['tot']=to_
  z=[SN[r['p']][k] for k in sorted(P_) if k<r['d']];r['use']=st.mean(z[-3:])/max(1,st.mean(z[-10:])) if len(z)>=6 else None;r['snap']=z[-1] if z else None
  prev=[k for k in sorted(TEAMD[tm]) if k<r['d']];r['back']=bool(prev and len(z)>=3 and prev[-1] not in P_);c=(tm,r['pos'],r['p'],r['d']);OC[c]=OC[c] if c in OC else regular_out(*c);r['outs']=OC[c]
  w=WXD.get((r['d'],H));r['wx']=w;r['rest']=(pd.Timestamp(r['d'])-pd.Timestamp(prev[-1])).days if prev else None
  V=STAT.get(('nfl',r['mk'],r['p']),{});Lx=[V.get(k,0) for k in sorted(P_) if k<r['d']][-10:];r['avg']=st.mean(Lx)/r['l'] if len(Lx)>=5 and r['l'] else None;r['last']=Lx[-1]>r['l'] if Lx else None
un=lambda Q:[dict(r,f=1-r['f'],y=1-r['y']) for r in Q];RUSH={'player_rush_yds','player_rush_attempts','player_rush_longest'};PASS={'player_pass_yds','player_pass_attempts','player_pass_completions','player_longest_completion'};REC={'player_receptions','player_reception_yds','player_reception_longest'};nt=lambda r:not(r['mk'] in RUSH and r['mt']<0)
I=[]
for grp,K_ in(('rushing',RUSH),('passing',PASS),('catching',REC)):
  G_=[r for r in full if r['mk'] in K_]
  for n,c in(('favored by 7+',lambda r:r['fav'] is not None and r['fav']>=7),('favored by 3 to 6.5',lambda r:r['fav'] is not None and 3<=r['fav']<7),('underdog by 3 to 6.5',lambda r:r['fav'] is not None and -7<r['fav']<=-3),('underdog by 7+',lambda r:r['fav'] is not None and r['fav']<=-7),('total 48+',lambda r:r['tot'] and r['tot']>=48),('total under 41',lambda r:r['tot'] and r['tot']<41),('at home',lambda r:r['home']),('on the road',lambda r:not r['home']),('wind 15+ outdoors',lambda r:r['wx'] and r['wx'][0] and r['wx'][0]>=15),('32 degrees or colder',lambda r:r['wx'] and r['wx'][1] is not None and r['wx'][1]<=32),('dome',lambda r:r['wx'] and r['wx'][2] in('dome','closed')),('short week',lambda r:r['rest'] and r['rest']<=5),('off a bye',lambda r:r['rest'] and r['rest']>=13),('playing more lately',lambda r:r['use'] and r['use']>=1.1),('playing less lately',lambda r:r['use'] and r['use']<=.85),('first game back',lambda r:r['back']),('went over last game',lambda r:r['last'] is True),('average well over the line',lambda r:r['avg'] and r['avg']>=1.25),('average well under the line',lambda r:r['avg'] and r['avg']<=.8),('8+ sportsbooks',lambda r:r['n']>=8),('3 to 4 sportsbooks',lambda r:r['n']<=4)):I.append((f'{grp}, {n}',[r for r in G_ if c(r)]))
for n,c in(('same-spot regular out',lambda r:r['pos'] in r['outs']),('any regular out, not his spot',lambda r:r['outs'] and r['pos'] not in r['outs']),('starting QB out, catching',lambda r:'QB' in r['outs'] and r['mk'] in REC)):I.append((n,[r for r in full if c(r)]))
for p_ in('RB','WR','TE'):I.append((f'same-spot regular out, {p_}',[r for r in full if r['pos']==p_ and p_ in r['outs']]))
A_=[r for r in full if r['mk']=='player_rush_attempts' and nt(r)];I+=[('rush attempts, NOT tough defense',A_),('  hot 6+ of 10',[r for r in A_ if (r['h'] or 0)>=.6]),('  running backs',[r for r in A_ if r['pos']=='RB']),('  quarterbacks',[r for r in A_ if r['pos']=='QB']),('rush yards, NOT tough defense',[r for r in full if r['mk']=='player_rush_yds' and nt(r)]),('cold receiving yards',[r for r in full if r['mk']=='player_reception_yds' and r['h'] is not None and r['h']<=.3]),('cold catching, all three bets',[r for r in full if r['mk'] in REC and r['h'] is not None and r['h']<=.3]),('hot completions and attempts',[r for r in full if r['mk'] in('player_pass_attempts','player_pass_completions') and (r['h'] or 0)>=.6]),('tough, passing',[r for r in full if r['mk'] in PASS and r['mt']<0]),('tough, catching',[r for r in full if r['mk'] in REC and r['mt']<0])]
for lo,hi,n in((0,2,'tiny line, under 2'),(2,5,'line 2 to 5')):I.append((f'receptions, {n}',[r for r in full if r['mk']=='player_receptions' and lo<=r['l']<hi]))
for lo,hi in((0,15),(15,30),(30,50),(50,200)):I.append((f'receiving yards, line {lo} to {hi}',[r for r in full if r['mk']=='player_reception_yds' and lo<=r['l']<hi]))
cnt=0
for n,Q in I:
  if len(Q)<40:continue
  cnt+=1;show(n,Q)
print('ideas looked at',cnt)
def shuf():  # how many ideas would HOLD if every result were luck at the sportsbooks' chance
  c=0
  for n,Q in I:
    if len(Q)<40:continue
    Y=[(r['late'],(random.random()<r['f'])-r['f']) for r in Q];a=[v for l,v in Y if not l];b=[v for l,v in Y if l]
    if len(a)<25 or len(b)<25:continue
    m=st.mean(v for _,v in Y);se=st.pstdev([v for _,v in Y])/len(Y)**.5;c+=st.mean(a)*st.mean(b)>0 and abs(m)>1.96*se
  return c
print('would hold by pure luck, about',round(st.mean(shuf() for _ in range(40)),1))
print('\n12 THE HOT NUDGE, best picks with and without it (near-even lines, all three rules on)')
W=collections.defaultdict(list);[W[r['d']].append(r) for r in full if r['known'] and .46<=r['f']<=.54]
def wt(r,hw,s=1):h=r['h'] if r['h'] is not None else .5;t=r['mk'] in RUN and r['mt']<0;return (r['f'] if s>0 else 1-r['f'])/.5373+hw*s*(h-.5)+s*.037*min(0,ez(r))-(s*.11 if t else 0)
for sh in(.1,.2):
  for hw in(.04,0,.1,-.04):
    T_=[]
    for Q in W.values():
      p=[(wt(r,hw),r) for r in Q]+[(wt(r,hw,-1),dict(r,f=1-r['f'],y=1-r['y'])) for r in Q if r['mk'] in RUN and r['mt']<0];T_+=[r for _,r in sorted(p,key=lambda x:-x[0])[:max(1,int(sh*len(Q)))]]
    show(f'top {100*sh:.0f}%, hot nudge {hw}',T_)
print('\n13 THE BEST OF THOSE WITHOUT THE TOUGH RUN DEFENSE BETS, as UNDERS (one bet per player on the last line of each)')
one=lambda Q:list({(r['g'],r['p']):r for r in sorted(Q,key=lambda r:r['mk'])}.values());RU=[r for r in full if r['mk'] in RUSH and not(r['known'] and r['mt']<0)]
dog=lambda r:r['fav'] is not None and r['fav']<=-3
J={'rushing, underdog by 3+':[r for r in RU if dog(r)],'  backs':[r for r in RU if dog(r) and r['pos']=='RB'],'  quarterbacks':[r for r in RU if dog(r) and r['pos']=='QB'],'rushing, NOT underdog by 3+':[r for r in RU if not dog(r)],'rushing, road':[r for r in RU if not r['home']],'rushing, road and not underdog':[r for r in RU if not r['home'] and not dog(r)],'rushing, short week':[r for r in RU if r['rest'] and r['rest']<=5],'rushing, total 48+':[r for r in RU if r['tot'] and r['tot']>=48],'rushing, average well over the line':[r for r in RU if r['avg'] and r['avg']>=1.25],'QB rushing, all three':[r for r in RU if r['pos']=='QB'],'QB rush attempts':[r for r in RU if r['pos']=='QB' and r['mk']=='player_rush_attempts'],'QB rush attempts, not underdog':[r for r in RU if r['pos']=='QB' and r['mk']=='player_rush_attempts' and not dog(r)],
 'cold receiving yards':[r for r in full if r['mk']=='player_reception_yds' and r['h'] is not None and r['h']<=.3],'cold longest reception':[r for r in full if r['mk']=='player_reception_longest' and r['h'] is not None and r['h']<=.3],'cold receptions':[r for r in full if r['mk']=='player_receptions' and r['h'] is not None and r['h']<=.3],'first game back, catching':[r for r in full if r['mk'] in REC and r['back']],'first game back, everything':[r for r in full if r['back']]}
for p_ in('RB','WR','TE'):J[f'cold receiving yards, {p_}']=[r for r in J['cold receiving yards'] if r['pos']==p_]
for n,c in(('4 of 10 or fewer',lambda h:.3<h<=.4),('5 of 10',lambda h:.4<h<.6)):J[f'receiving yards, {n}']=[r for r in full if r['mk']=='player_reception_yds' and r['h'] is not None and c(r['h'])]
for g_,K_ in(('passing',PASS),('catching',REC),('kicking',{'player_kicking_points','player_field_goals_made'}),('rushing',RUSH)):
  for n,c in(('wind 15+',lambda w:w[0] is not None and w[0]>=15),('wind 10 to 14',lambda w:w[0] is not None and 10<=w[0]<15),('32 or colder',lambda w:w[1] is not None and w[1]<=32),('rain or snow',lambda w:w[3])):J[f'{g_}, {n}']=[r for r in full if r['mk'] in K_ and r['wx'] and c(r['wx'])]
for n,Q in J.items():
  show(n,un(Q))
  if n in('rushing, underdog by 3+','QB rushing, all three','cold receiving yards','first game back, catching'):show('   one per player',un(one(Q)))
print('\n14 ADDING THEM TO THE PICKS (near-even lines, three rules on, no hot nudge)')
cold=lambda r:r['mk']=='player_reception_yds' and r['h'] is not None and r['h']<=.3;ntR=lambda r:r['mk'] in RUSH and r['mt']>=0
SETS={'three rules only':[],'+ rushing unders for underdogs':[lambda r:ntR(r) and dog(r)],'+ QB rushing unders':[lambda r:ntR(r) and r['pos']=='QB'],'+ cold receiving yards unders':[cold],'+ skip first game back':[],'+ underdogs and cold':[lambda r:ntR(r) and dog(r),cold],'+ all':[lambda r:ntR(r) and (dog(r) or r['pos']=='QB'),cold]}
for sh in(.1,.2):
  for n,F in SETS.items():
    T_=[]
    for Q in W.values():
      p=[]
      for r in Q:
        t=r['mk'] in RUN and r['mt']<0;x=any(c(r) for c in F)
        if ('back' in n or n=='+ all') and r['back']:continue
        p.append((wt(r,0)-(.07 if x else 0),r))
        if t or x:p.append((wt(r,0,-1)+(.07 if x and not t else 0),dict(r,f=1-r['f'],y=1-r['y'])))
      T_+=[r for _,r in sorted(p,key=lambda x:-x[0])[:max(1,int(sh*len(Q)))]]
    show(f'top {100*sh:.0f}%, {n}',T_)
print('\n15 EVERY OTHER BET THROUGH THE SAME SITUATIONS (overs)')
OTH={'kicking':{'player_kicking_points','player_field_goals_made','player_extra_points_made'},'tackles':{'player_tackles_assists','player_solo_tackles','player_assists'},'solo tackles':{'player_solo_tackles'},'tackles + assists':{'player_tackles_assists'},'interceptions thrown':{'player_pass_interceptions'},'pass TDs':{'player_pass_tds'},'rush + rec yards':{'player_rush_reception_yds'},'pass + rush yards':{'player_pass_rush_yds'},'longest completion':{'player_longest_completion'}}
SIT=(('all',lambda r:True),('favored by 3+',lambda r:r['fav'] is not None and r['fav']>=3),('underdog by 3+',lambda r:r['fav'] is not None and r['fav']<=-3),('total 48+',lambda r:r['tot'] and r['tot']>=48),('total under 42',lambda r:r['tot'] and r['tot']<42),('at home',lambda r:r['home']),('on the road',lambda r:not r['home']),('dome',lambda r:r['wx'] and r['wx'][2] in('dome','closed')),('good matchup',lambda r:r['known'] and r['mt']>0),('tough matchup',lambda r:r['known'] and r['mt']<0),('hot 6+ of 10',lambda r:(r['h'] or 0)>=.6),('cold 0 to 3',lambda r:r['h'] is not None and r['h']<=.3),('average well over the line',lambda r:r['avg'] and r['avg']>=1.25),('average well under the line',lambda r:r['avg'] and r['avg']<=.8),('went over last game',lambda r:r['last'] is True),('short week',lambda r:r['rest'] and r['rest']<=5),('lower line than usual, 1 or less',lambda r:r['l']<=1))
c15=0;I=[]
for g_,K_ in OTH.items():
  Q=[r for r in full if r['mk'] in K_]
  for n,c in SIT:
    q=[r for r in Q if c(r)];I.append((n,q))
    if len(q)>=40:c15+=1;show(f'{g_}, {n}',q,20)
print('looked at',c15,', luck would hold about',round(st.mean(shuf() for _ in range(40)),1))
print('\n16 ANYTIME TOUCHDOWNS through the same situations')
for r in TD:
  P_=PLAY['nfl',r['p']];x=P_[r['d']];A,H,sp_,to_=SPR[r['g']];tm=x[3];r['home']=tm==H;r['fav']=None if sp_ is None else (-sp_ if tm==H else sp_);r['tot']=to_;r['imp']=None if to_ is None or r['fav'] is None else (to_+r['fav'])/2
Z=[r for r in TD if r['mk']=='player_anytime_td']
for n,c in(('team expected 26+',lambda r:r['imp'] and r['imp']>=26),('team expected 20 to 26',lambda r:r['imp'] and 20<=r['imp']<26),('team expected under 20',lambda r:r['imp'] and r['imp']<20),('scored in 5+ of 10',lambda r:(r['h'] or 0)>=.5),('scored in 1 or fewer',lambda r:r['h'] is not None and r['h']<=.1),('running back favored by 3+',lambda r:r['pos']=='RB' and r['fav'] is not None and r['fav']>=3),('running back underdog 3+',lambda r:r['pos']=='RB' and r['fav'] is not None and r['fav']<=-3),('said 35%+, team expected 24+',lambda r:r['f']>=.35 and r['imp'] and r['imp']>=24),('said 35%+, team expected under 24',lambda r:r['f']>=.35 and r['imp'] and r['imp']<24),('quarterback',lambda r:r['pos']=='QB')):show(n,[r for r in Z if c(r)])
print('\n17 1ST QUARTER, 1ST HALF AND SACKS WITH ANY NUMBER OF BOOKS (overs). One-way "2+" prices are cut to .92, .875 at BetMGM')
E1=[];raw=collections.Counter()
for gid,g in S['g'].items():
  if gid not in SPR:continue
  A,H,sp_,to_=SPR[gid];date=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d');P=collections.defaultdict(lambda:collections.defaultdict(dict))
  for b,mk,p,pt,o,u in g['r']:
    m=mk.rstrip('+');base,_,e_=m.partition('@')
    if b=='underdog' or not(e_ or base=='player_sacks') or base in('spreads','totals') or o is None or pt is None:continue
    raw[m]+=1;b=GR.get(b,b)
    if u is not None:
      if pt%1 and 1<=ip(o)+ip(u)<1.25:P[key(p),m][pt][b]=ip(o)/(ip(o)+ip(u))
    elif mk.endswith('+') or base!='player_sacks':P[key(p),m][pt].setdefault(b,ip(o)*(.875 if b=='betmgm' else .92))
  for (k_,m),N in P.items():
    w=WHO.get(('nfl',k_,A)) or WHO.get(('nfl',k_,H))
    if not w or date not in PLAY.get(('nfl',w[0]),{}):continue
    pid=w[0];pl=PLAY['nfl',pid];V=STAT.get(('nfl',m,pid),{});a_=V.get(date,0);L=[V.get(z,0) for z in sorted(pl) if z<date][-10:];pt,v=min(N.items(),key=lambda c:abs(st.median(c[1].values())-.5));f=st.median(v.values());rk=rank(m,w[1],pl[date][0],date) if 'sacks' not in m else None
    if not .3<=f<=.7:continue
    E1.append(dict(g=gid,p=pid,d=date,mk=m,pos=w[1],l=pt,f=f,y=int(a_>pt),late=date>='2026-11-10',h=sum(z>pt for z in L)/len(L) if len(L)>=5 else None,rk=rk,mt=0 if not rk else 1 if rk<=8 else -1 if rk>=25 else 0,known=bool(rk),n=len(v)))
print('prices saved',sum(raw.values()),'| bets near even',len(E1),'| books per bet',sorted(collections.Counter(r['n'] for r in E1).items()))
for m in sorted({r['mk'] for r in E1}):
  Q=[r for r in E1 if r['mk']==m];show(LAB['nfl'].get(m,m),Q,20)
  for n,c in(('good',lambda r:r['known'] and r['mt']>0),('tough',lambda r:r['known'] and r['mt']<0),('hot',lambda r:(r['h'] or 0)>=.6),('cold',lambda r:r['h'] is not None and r['h']<=.3),('line .5',lambda r:r['l']==.5)):show(f'    {n}',[r for r in Q if c(r)],25)
Q=[r for r in E1 if 'rush' in r['mk'] and '@' in r['mk']];show('ALL early rushing, tough run defense',[r for r in Q if r['mt']<0],20)
print('\nHOLDS = same direction in both halves and past the noise overall. With this many lines a few will hold by luck.')
