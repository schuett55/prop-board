"""The good price alert replayed (his yes, Dec 28, 2026): the last hourly board 30 to 100 minutes before each kickoff, one buzz for all the games in that window. How many buzzes, how many picks, how they did, and whether the price was still there. Totals only. python buzz.py"""
import os,sys,textwrap,bisect
HERE=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE+'/check.py').read();exec(SRC.split("if PART=='season':")[0]);Q0=list(Q);PART='month'
exec(textwrap.dedent(SRC.split("\nelse:\n")[1].split("  print('CHECK month")[0]))
def uniq(q):  # one entry per bet, averaged over the books that took a turn
  G=collections.defaultdict(list)
  for r in q:G[r['d'],r['g'],r['p'],r['mk']].append(r)
  return [(k[0],k[3],st.mean(r['f'] for r in v),st.mean(r['y'] for r in v)) for k,v in G.items()]
OT_BET=uniq([r for r in Q0 if OV(r)]);OT_BY=collections.defaultdict(list)
for d,m,f,y in OT_BET:OT_BY[d].append((m,f,y))
OT_DAYS=sorted(OT_BY)
def bias(K=200,K0=300,flat=0):  # day -> {market: how far overs run from the books' chance, from earlier days only}
  o={};s=collections.defaultdict(float);n=collections.Counter();S_=N_=0
  for d in OT_DAYS:
    b0=S_/(N_+K0);o[d]=(b0,{} if flat else {m:(s[m]+K*b0)/(n[m]+K) for m in n},N_)
    for m,f,y in OT_BY[d]:s[m]+=y-f;n[m]+=1;S_+=y-f;N_+=1
  o['end']=(S_/(N_+K0),{} if flat else {m:(s[m]+K*S_/(N_+K0))/(n[m]+K) for m in n},N_);return o
def at_(o,d,m):
  k=[x for x in OT_DAYS if x<=d];z=o[k[-1]] if k and k[-1]==d else o['end'] if d>OT_DAYS[-1] else o[next((x for x in OT_DAYS if x>=d),'end')];return z[1].get(m.partition('@')[0],z[0]),z[2]
def adj(q,o,c=1):
  R=[]
  for r in q:
    b,n=at_(o,r['d'],r['mk']);f=min(.97,max(.03,r['f']+c*(b if OV(r) else -b)));R.append(dict(r,f0=r['f'],f=f,raw=f*r['dec']))
  return R
def usual(r):  # his last 10 before that day
  c=(r['p'],r['mk'],r['d'])
  if c not in OT_UC:
    pl=PLAY.get(('nfl',r['p']),{});V=STAT.get(('nfl',r['mk'],r['p']),{});DS=[z for z in sorted(pl) if z<r['d']][-10:]
    ca=STAT.get(('nfl','player_rush_attempts',r['p']),{});OT_UC[c]=None if len(DS)<4 else (st.mean(V.get(z,0) for z in DS),st.mean(ca.get(z,0) for z in DS[-4:]),st.median(V.get(z,0) for z in DS))
  return OT_UC[c]
OT_UC={}

UM={s_:sorted((ip(int(k)),v) for k,v in m.items()) for s_,m in json.load(open(HERE+'/udmap.json')).items()}
SX={}
def slipx(o,u):  # what a slip pays, rebuilt from Underdog's own price (twoprice.py)
  if (o,u) not in SX:
    q=ip(o)/(ip(o)+ip(u));SX[o,u]=(1,1) if abs(q-.5)<=.0225 else tuple(min(UM[s_],key=lambda z:abs(z[0]-ip(p)))[1] for s_,p in(('o',o),('u',u)))
  return SX[o,u]
random.seed(3);BK=collections.defaultdict(dict);DELAY=300
for g,R1 in BKS.items():
  for p,mk,b,seg in R1:
    if seg:BK[g,key(p),mk].setdefault(GR.get(b,b),seg)
def at(seg,h):
  z=None
  for s in seg:
    if s[0]>=h:z=s
    else:break
  return z
E=[]  # one entry per bet: times and rows
KO={g:pd.Timestamp(v['t']).timestamp() for g,v in U.items()}
for x in X:
  mk=x['mk']
  if '@' in mk or 'td' in mk or 'sacks' in mk or 'interception' in mk or 'targets' in mk:continue
  B=BK.get((x['g'],NAMEK[x['g']].get(x['p']),mk),{})
  if len(B)<3:continue
  us=x['seg'];ev=sorted({s[0] for s in us if s[0]<=170}|{s[0] for v in B.values() for s in v if s[0]<=170}|{h/2 for h in range(0,337)},reverse=True);T_=[];R_=[];t0=KO[x['g']]
  for h in ev:
    s=at(us,h)
    if not s:continue
    i=us.index(s);he=us[i+1][0] if i+1<len(us) else 0;o,u=(s[2],s[3]) if s[0]-h<h-he else (s[4],s[5]);l=s[1]
    if not o or not u or not l%1:row=None
    else:
      N=collections.defaultdict(dict)
      for b,v in B.items():
        z=at(v,h)
        if z:N[z[1]][b]=z[2]
      hv=dict(N.get(l,{}));ex=len(hv);hv.update(moved('nfl',mk,l,N,hv))
      row=None if len(hv)<3 else (l,slipx(o,u),st.median(hv.values()),len(hv),ex)
    T_.append(t0-h*3600);R_.append(row)
  if T_:E.append((x,T_,R_))
print('LOADED bets followed',len(E),'moments',sum(len(t) for _,t,_ in E),'games',len({x['g'] for x,_,_ in E}))
RC={}
def rowof(k,T,s):  # the bet as it stood at time T
  x,T_,R_=E[k];i=bisect.bisect_right(T_,T)-1
  if i<0 or not R_[i] or T>=KO[x['g']]-60:return None
  l,m,f,n,ex=R_[i];mu_=m[s=='u'];c=(k,s,l,m,f,n)
  if c not in RC:
    if not mu_ or x['a']==l:RC[c]=None
    else:
      L=x['L'];hh_=sum(z>l for z in L)/len(L) if len(L)>=5 else None;cold=x['mk']=='player_reception_yds' and hh_ is not None and hh_<=.3
      r=dict(k=k,g=x['g'],b='underdog',p=x['p'],mk=x['mk'],d=x['d'],s=s,dec=1.87*mu_,f=f if s=='o' else 1-f,y=int((x['a']>l)==(s=='o')),hh=hh_,l=l,pos=x['pos'],t=PLAY['nfl',x['p']][x['d']][3],rk=x['rk'],n=n,ru=x['mk'] in RU and bool(x['rk']) and x['rk']>=25,cu=cold and any(z>l for z in L[-3:]));prep(r);r['v']=val(r,5);RC[c]=r
  return RC[c]

import itertools
HS=(120,96,72,48,36,24,18,12,6,4,3,2,1.5,1,.5)

dd=sorted({x['d'] for x,_,_ in E});MID=dd[len(dd)//2]
KIND=lambda r:(r['s']=='u' and not(r['mk']=='player_receptions' and r['l']<1) or r['s']=='o' and r['mk']=='player_pass_yds') and r['dec']<=1.951
C3=6.5**(1/3)/1.87
def ci(R):
  D=collections.defaultdict(list);[D[r['d']].append(r['y']*r['dec']*C3) for r in R];v=list(D.values())
  if len(v)<4:return ''
  b=sorted((lambda q:sum(map(sum,q))/sum(map(len,q)))(random.choices(v,k=len(v))) for _ in range(400));return f"[{b[20]:.2f} {b[-21]:.2f}]"
def boards(k0,lo,hi):  # the hourly board times (:07 plus about 3 minutes to land) this long before kickoff, latest first
  o=[];t=pd.Timestamp(k0,unit='s',tz='America/Chicago').floor('h')+pd.Timedelta(minutes=10)
  for j in range(0,4):
    x=(t-pd.Timedelta(hours=j)).timestamp();h=pd.Timestamp(x,unit='s',tz='America/Chicago').hour
    if lo<=(k0-x)/60<=hi and 8<=h<=21:o.append(x)
  return o
W=collections.defaultdict(list)
GT={x['g']:KO[x['g']] for x,_,_ in E};GD={x['g']:x['d'] for x,_,_ in E}
for lo,hi in((30,100),(20,80),(100,220)):
  WN=collections.defaultdict(set);miss=0
  for g,k0 in GT.items():
    b=boards(k0,lo,hi)
    if b:WN[b[0]].add(g)
    else:miss+=1
  for fl in(.95,.97,.98,1.0):
    B=[];A=[]
    for T,gs in sorted(WN.items()):
      R=sorted((r for k,(x,_,_) in enumerate(E) if x['g'] in gs for s in 'ou' for r in [rowof(k,T,s)] if r and KIND(r) and r['raw']>=fl),key=lambda r:-r['raw']);seen=set();P=[]
      for r in R:
        if r['p'] in seen:continue
        seen.add(r['p']);P.append(dict(r,T=T))
      if P:B.append(P);A+=P
    if not A:continue
    days=collections.Counter(p[0]['d'] for p in B);top=[r for P in B for r in P[:3]];big=[d for d in days if sum(GD[g]==d for g in GD)>=8]
    still=lambda m:100*st.mean((lambda z:bool(z) and z['l']==r['l'] and z['raw']>=r['raw']-.02)(rowof(r['k'],r['T']+60*m,r['s'])) for r in A)
    print(f"  RB BUZZ {lo} to {hi} min, worth {fl}+: games without a board {miss} | buzzes {len(B)} on {len(days)} days, most in a day {max(days.values())}, big Sundays {st.mean(days[d] for d in big) if big else 0:.1f} | picks {len(A)}, {len(A)/len(B):.1f} a buzz | all hit {100*st.mean(r['y'] for r in A):.1f} back {C3*st.mean(r['y']*r['dec'] for r in A):.2f} {ci(A)} halves {C3*st.mean(r['y']*r['dec'] for r in A if r['d']<MID):.2f} {C3*st.mean(r['y']*r['dec'] for r in A if r['d']>=MID):.2f} | best 3 a buzz {len(top)} hit {100*st.mean(r['y'] for r in top):.1f} back {C3*st.mean(r['y']*r['dec'] for r in top):.2f} | still there 5 min {still(5):.0f}% 15 min {still(15):.0f}% 30 min {still(30):.0f}%")
