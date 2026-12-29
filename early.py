"""How early is too early? (his point, Dec 28, 2026: early on, players are not loaded and injuries are not known.) Underdog's and the books' saved number changes, the last month: at each hour before kickoff, how much is up, how many good prices, how they did, who ended up not playing, and slips built then. Totals only. python early.py"""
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
first=sorted(us[0][0] for x,_,_ in E for us in [x['seg']]);print('  RB EARLY bets',len(E),'games',len({x['g'] for x,_,_ in E}),'days',len({x['d'] for x,_,_ in E}),'| Underdog first posts, hours before: middle',round(st.median(first),1),'10% by',round(first[int(.9*len(first))],1),'latest 10%',round(first[int(.1*len(first))],1))
bf=sorted(sorted((v[0][0] for v in BK.get((x['g'],NAMEK[x['g']].get(x['p']),x['mk']),{}).values()),reverse=True)[2] for x,_,_ in E);print('  RB EARLY third sportsbook up, hours before: middle',round(st.median(bf),1),'earliest 10%',round(bf[int(.9*len(bf))],1),'latest 10%',round(bf[int(.1*len(bf))],1))
KIND=lambda r:(r['s']=='u' and not(r['mk']=='player_receptions' and r['l']<1) or r['s']=='o' and r['mk']=='player_pass_yds') and r['dec']<=1.951
def snap(h):
  o=[]
  for k,(x,T_,R_) in enumerate(E):
    for s in 'ou':
      r=rowof(k,KO[x['g']]-h*3600-1,s)
      if r:o.append(dict(r,k=k))
  return o
SN={h:snap(h) for h in HS};full=len({r['k'] for r in SN[.5]})
def day_ci(R):
  D=collections.defaultdict(list);[D[r['d']].append(r['y']*r['dec']/6.5**0) for r in R];v=list(D.values())
  if len(v)<4:return ''
  b=sorted((lambda q:sum(map(sum,q))/sum(map(len,q)))(random.choices(v,k=len(v))) for _ in range(300));return f"[{b[15]/1.87*6.5**(1/3):.2f} {b[-16]/1.87*6.5**(1/3):.2f}]"
bk_=lambda R:st.mean(r['y']*r['dec'] for r in R)/1.87*6.5**(1/3) if R else 0
end={(r['k'],r['s']):r for r in SN[.5]}
for h in HS:
  R=SN[h];G=[r for r in R if KIND(r) and r['raw']>=.97];O=[r for r in R if r['s']=='o' and r['raw']>=.95]
  same=[end.get((r['k'],r['s'])) for r in G];sm=[z for z in same if z]
  print(f"  RB CLOCK {h:5} h: ready {100*len({r['k'] for r in R})/full:.0f}% of bets, games with 10+ ready {len([g for g,n in collections.Counter(r['g'] for r in R if r['s']=='o').items() if n>9])} | picky {len(G)} hit {100*st.mean(r['y'] for r in G) if G else 0:.1f} said {100*st.mean(r['f'] for r in G) if G else 0:.1f} back {bk_(G):.2f} {day_ci(G)} | still that good at kickoff {100*sum(z['l']==r['l'] and z['raw']>=.97 for r,z in zip(G,same) if z)/max(1,len(G)):.0f}%, number moved our way {100*sum((z['l']>r['l']) if r['s']=='o' else z['l']<r['l'] for r,z in zip(G,same) if z)/max(1,len(sm)):.0f}% against {100*sum((z['l']<r['l']) if r['s']=='o' else z['l']>r['l'] for r,z in zip(G,same) if z)/max(1,len(sm)):.0f}% | overs .95+ {len(O)} back {bk_(O):.2f}")
# the same bets, taken early or late: does waiting cost the price?
for a,b in((24,2),(12,2),(6,1),(24,.5)):
  A={(r['k'],r['s']):r for r in SN[a] if KIND(r) and r['raw']>=.97};Z={(r['k'],r['s']):r for r in SN[b]};K=[k for k in A if k in Z];new=[r for r in SN[b] if KIND(r) and r['raw']>=.97 and (r['k'],r['s']) not in A]
  print(f"  RB WAIT {a} h then {b} h: {len(K)} good early, back if taken early {bk_([A[k] for k in K]):.2f}, same bets taken late {bk_([Z[k] for k in K]):.2f}, their price early {st.mean(A[k]['raw'] for k in K) if K else 0:.3f} late {st.mean(Z[k]['raw'] for k in K) if K else 0:.3f} | new good ones only late {len(new)} back {bk_(new):.2f}")
# who did not play: every Underdog player posted by then
pl={}
for gid,g in U.items():
  for p,mk,seg in g['r']:
    if '@' in mk or 'td' in mk or not seg:continue
    t=max(z[0] for z in seg);pl[gid,p]=max(pl.get((gid,p),0),t)
def did(gid,p):
  g=U[gid];d=str(pd.Timestamp(g['t']).tz_convert('America/New_York').date()) if pd.Timestamp(g['t']).tzinfo else g['t'][:10]
  for t in(TM.get(g['a'].split()[-1]),TM.get(g['h'].split()[-1])):
    w=WHO.get(('nfl',key(p),t))
    if w:return d in PLAY.get(('nfl',w[0]),{}) or any(abs((pd.Timestamp(z)-pd.Timestamp(d)).days)<=1 for z in PLAY.get(('nfl',w[0]),{}))
  return None
DD={k:did(*k) for k in pl};known={k:v for k,v in DD.items() if v is not None};last_={}
for gid,g in U.items():
  for p,mk,seg in g['r']:
    if '@' in mk or 'td' in mk or not seg:continue
    last_[gid,p]=min(last_.get((gid,p),999),min(z[0] for z in seg))
for h in(72,48,24,12,6,3,2):
  P=[k for k in known if pl[k]>=h];print(f"  RB OUT {h} h: players posted {len(P)}, did not play {100*sum(not known[k] for k in P)/max(1,len(P)):.1f}%")
# whole slips, one a day, built at each clock time before the first game (only games that day)
DAYS=collections.defaultdict(list);[DAYS[x['d']].append(k) for k,(x,_,_) in enumerate(E)]
def build_(P,z,ng):
  for cap in range(-(-z//ng),z+1):
    L=[]
    for r in P:
      if len(L)<z and all(q['p']!=r['p'] for q in L) and sum(q['g']==r['g'] for q in L)<cap and sum(q['mk']==r['mk'] for q in L)<2 and not(len(L)==z-1 and len({q['t'] for q in L+[r]})<2):L.append(r)
    if len(L)==z:return L
BP={2:3.5,3:6.5,4:12}
for z in(2,3,4):
  for h in(24,18,12,6,3,2,1,.5):
    o=[]
    for d,ks in DAYS.items():
      T=min(KO[E[k][0]['g']] for k in ks)-h*3600-1;P=sorted((r for k in ks for s in 'ou' for r in [rowof(k,T,s)] if r and KIND(r) and r['raw']>=.97),key=lambda r:-r['raw']);ng=len({E[k][0]['g'] for k in ks});L=build_(P,z,ng) if P else None
      if L and(z>2 or len({r['g'] for r in L})>1):o.append((all(r['y'] for r in L),BP[z]*math.prod(r['dec']/1.87 for r in L)*(.9 if len({r['g'] for r in L})<z else 1)))
    if o:print(f"  RB SLIPCLOCK {z} legs {h:4} h before the first game: {len(o)} days, hit {sum(a for a,_ in o)}, back {st.mean(a*b for a,b in o):.2f}")
