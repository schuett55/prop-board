"""Outside audit of the kickoff alert: is the price still there, are sportsbooks a fair stand-in, do refunds explain the lean, are players dropped (Dec 29, 2026, 12:12 AM). Pass marks are in the file, committed before running. Totals only. python audit3.py"""
import os
HERE0=os.path.dirname(os.path.abspath(__file__));exec(open(HERE0+'/early.py').read().split('\nimport itertools')[0])

"""Morning against close, and did the price move our way: the simple list on Underdog's own month."""
BAD=lambda r:r['mk']=='player_receptions' and r['l']<1
PKM=lambda r:(r['s']=='u' and not BAD(r) or r['s']=='o' and r['mk']=='player_pass_yds') and r['dec']<=1.949
def fairat(k,h,l):  # the books' chance of the over on number l, h hours before kickoff
  x=E[k][0];B=BK.get((x['g'],NAMEK[x['g']].get(x['p']),x['mk']),{});N=collections.defaultdict(dict)
  for b,v in B.items():
    z=at(v,h)
    if z:N[z[1]][b]=z[2]
  hv=dict(N.get(l,{}));hv.update(moved('nfl',x['mk'],l,N,hv));return st.median(hv.values()) if len(hv)>=3 else None
DAY=collections.defaultdict(list);[DAY[x['d']].append(k) for k,(x,_,_) in enumerate(E)]
def build2(P,z,ng):
  P=sorted(P,key=lambda r:-r['raw'])
  for cap in range(-(-z//ng),z+1):
    L=[]
    for r in P:
      if len(L)<z and all(q['p']!=r['p'] for q in L) and sum(q['g']==r['g'] for q in L)<cap and sum(q['mk']==r['mk'] for q in L)<2 and not any(tied(q,r) for q in L) and not(len(L)==z-1 and len({q['t'] for q in L+[r]})<2):L.append(r)
    if len(L)==z:return L
BP2={3:6.5,4:12,5:20}
def T_at(d,ks,w):
  if w=='close':return lambda k:KO[E[k][0]['g']]-300
  hr=int(w);t=pd.Timestamp(d+f' {hr:02d}:00',tz='America/Chicago').timestamp();return lambda k:t

RUNC=lambda r:r['s']=='u' and r['dec']<=1.949 and r['raw']>=.97 and not BAD(r) and ('rush' in r['mk'] or 'recep' in r['mk'])
def strict(P,z):
  L=[]
  for r in sorted(P,key=lambda r:-r['raw']):
    if all(a['g']!=r['g'] and a['p']!=r['p'] for a in L) and sum(a['mk']==r['mk'] for a in L)<2:L.append(r)
    if len(L)==z:return L

GD=collections.defaultdict(list);[GD[E[k][0]['g']].append(k) for k in range(len(E))]
def books(k,h,l,stale=None):  # each sportsbook's chance of the over on number l, h hours before
  x=E[k][0];B=BK.get((x['g'],NAMEK[x['g']].get(x['p']),x['mk']),{});N=collections.defaultdict(dict);S={}
  for b,v in B.items():
    z=at(v,h)
    if z:N[z[1]][b]=z[2];S[b]=(z[0]-h)*60
  hv=dict(N.get(l,{}));ex=set(hv);hv.update(moved('nfl',x['mk'],l,N,hv));return hv,ex,S
def udp(k,h):  # Underdog's own no-cut chance of the under and its number then
  s=at(E[k][0]['seg'],h)
  if not s:return None
  us=E[k][0]['seg'];i=us.index(s);he=us[i+1][0] if i+1<len(us) else 0;o,u=(s[2],s[3]) if s[0]-h<h-he else (s[4],s[5]);return s[1],(ip(u)/(ip(o)+ip(u)) if o and u else None)
SL=[]
for d in DAY:
  gs=sorted({E[k][0]['g'] for k in DAY[d]},key=lambda g:KO[g]);grp=[]
  for g in gs:
    if grp and KO[g]-KO[grp[-1][0]]<=3000:grp[-1].append(g)
    else:grp.append([g])
  SL+=[(d,G) for G in grp]
def picks(sl,m):
  o=[]
  for d,G in sl:
    T=KO[G[0]]-60*m
    for g in G:
      for k in GD[g]:
        r=rowof(k,T,'u')
        if r and RUNC(r):o.append(dict(r,sl=G[0],h=(KO[g]-T)/3600))
  return o
def md(v):return st.mean(v) if v else float('nan')

# PASS MARKS, WRITTEN BEFORE RUNNING (Dec 29, 2026, 12:12 AM)
# 1a the price is still there: of picks good on the 40 minute board, 85%+ have the same number and no lower payout at 25 minutes, and money back at the 25 minute price is within .02
# 1b stand-ins are fair: on the same days, points over needed with sportsbooks standing in is at most 2.0 above Underdog's own
# 1c refunds explain the lean: DraftKings and Fanatics (refund overs on early exits) understate rushing and catching unders by 1.0+ points more than Novig, same bets
# 2a moved numbers: change the held label if picks still good at a NEW number are 5%+ of the 25 minute list and hit 57%+
# 2b names: no two players with lines the same week share a cleaned name. 2c second bets on one player that the buzz leaves out: say so in the buzz if they are 10%+ of the list
def back(q):return st.mean(r['y']*r['dec'] for r in q)/1.87*1.866 if q else float('nan')
SLX=SL
def at_m(m):return {(r['k']):r for r in picks(SLX,m)}
def pr(k,h):
  s=at(E[k][0]['seg'],h)
  if not s:return None
  g=E[k][0]['seg'];i=g.index(s);he=g[i+1][0] if i+1<len(g) else 0;o,u=(s[2],s[3]) if s[0]-h<h-he else (s[4],s[5]);return (s[1],1.87*slipx(o,u)[1]) if o and u and slipx(o,u)[1] else None
P40=at_m(40);same=low=mv=gone=0;p25=[];b25=[]
for k,r in P40.items():
  z=pr(k,max(.06,r['h']-15/60))
  if z is None:gone+=1;continue
  if z[0]!=r['l']:mv+=1;continue
  if z[1]<r['dec']-.005:low+=1
  else:same+=1
  p25.append(r['y']*z[1]/1.87*1.866);b25.append(r['y']*r['dec']/1.87*1.866)
n=len(P40);print(f"LKA 1a picks on the 40 minute board {n}: 15 minutes later same number and price {100*same/n:.0f}%, same number lower payout {100*low/n:.0f}%, number moved {100*mv/n:.0f}%, off the board {100*gone/n:.0f}% | same bets back at the board price {st.mean(b25):.3f}, at the later price {st.mean(p25):.3f} | {'PASS' if same/n>=.85 and abs(st.mean(p25)-st.mean(b25))<=.02 else 'FAIL'}")
P25=at_m(25);nw=[r for k,r in P25.items() if k in P40 and P40[k]['l']!=r['l']];sm=[r for k,r in P25.items() if k in P40 and P40[k]['l']==r['l']];nn=[r for k,r in P25.items() if k not in P40]
P75=at_m(75);shift=[r for k,r in P25.items() if k in P75 and P75[k]['l']!=r['l']];hit=lambda q:100*st.mean(r['y'] for r in q) if q else float('nan')
print(f"LKA 2a good at 75 and at 25: same number {sum(1 for k,r in P25.items() if k in P75 and P75[k]['l']==r['l'])}, new number {len(shift)} ({100*len(shift)/len(P25):.1f}% of the list) hit {hit(shift):.0f}, number went up {sum(r['l']>P75[r['k']]['l'] for r in shift)} | {'CHANGE THE LABEL' if len(shift)/len(P25)>=.05 and hit(shift)>=57 else 'LEAVE IT'}")
kp=collections.defaultdict(list)
for r in P25.values():kp[r['g'],r['p']].append(r)
first=[max(v,key=lambda r:r['raw']) for v in kp.values()];rest=[r for v in kp.values() for r in v if r is not max(v,key=lambda r:r['raw'])]
print(f"LKA 2c 25 minute list {len(P25)} bets on {len(kp)} players: left out of the buzz as a second bet {len(rest)} ({100*len(rest)/len(P25):.0f}%) hit {hit(rest):.0f}, back {back(rest):.2f} | kept {len(first)} hit {hit(first):.0f}, back {back(first):.2f} | {'SAY SO' if len(rest)/len(P25)>=.10 else 'LEAVE IT'}")
# 1b stand-ins on the same days: each sportsbook's own closing price treated as Underdog's, the rest as the market
def side_(p):  # what a slip pays at a book's no-cut chance, as if Underdog priced it that way
  return 1.87 if abs(p-.5)<=.0225 else None
U1=collections.defaultdict(list)
for k,(x,_,_) in enumerate(E):
  if not('rush' in x['mk'] or 'recep' in x['mk']):continue
  B=BK.get((x['g'],NAMEK[x['g']].get(x['p']),x['mk']),{})
  N=collections.defaultdict(dict)
  for b,v in B.items():
    z=at(v,.09)
    if z:N[z[1]][b]=z[2]
  for l,v in N.items():
    if x['a']==l or x['mk']=='player_receptions' and l<1 or not l%1:continue
    for b,q in v.items():
      oth={c:p for c,p in v.items() if c!=b};M2={L2:{c:p for c,p in w.items() if c!=b} for L2,w in N.items()};hv=dict(oth);hv.update(moved('nfl',x['mk'],l,collections.defaultdict(dict,M2),hv))
      if len(hv)<3:continue
      u=1-q;c=.0225;o_=lambda p:-round(100*p/(1-p)) if p>=.5 else round(100*(1-p)/p);pay_=1.87*slipx(o_(min(.95,(1-u)*1.047)),o_(min(.95,u*1.047)))[1] if .3<u<.7 else 0
      f=1-st.median(hv.values())
      if pay_ and pay_<1.95 and f*pay_/1.87/.5373>=.97:U1[k,l].append((int(x['a']<l),1/(pay_/1.87*1.866)))
q=[(v[0][0],st.mean(a[1] for a in v)) for v in U1.values()];ud=[(r['y'],1.002/r['dec']) for r in at_m(5).values()]
ga=100*(st.mean(a for a,_ in q)-st.mean(b for _,b in q));gb=100*(st.mean(a for a,_ in ud)-st.mean(b for _,b in ud))
print(f"LKA 1b same month at kickoff: sportsbooks standing in {len(q)} bets hit {100*st.mean(a for a,_ in q):.1f} needed {100*st.mean(b for _,b in q):.1f} over {ga:+.1f} | Underdog's own prices {len(ud)} hit {100*st.mean(a for a,_ in ud):.1f} needed {100*st.mean(b for _,b in ud):.1f} over {gb:+.1f} | {'PASS' if ga-gb<=2 else 'FAIL'}")
# 1c refund books against Novig, every rushing and catching line both priced at kickoff on the same number
def gap(A,Bk):
  o=[]
  for k,(x,_,_) in enumerate(E):
    if not('rush' in x['mk'] or 'recep' in x['mk']):continue
    B=BK.get((x['g'],NAMEK[x['g']].get(x['p']),x['mk']),{})
    if A not in B or Bk not in B:continue
    a,b=at(B[A],.09),at(B[Bk],.09)
    if a and b and a[1]==b[1] and x['a']!=a[1]:o.append((x['g'],int(x['a']<a[1]),1-a[2],1-b[2]))
  return o
al=[]
for A in('draftkings','fanatics','fanduel','betmgm','hardrock','bovada','thescorebet'):
  o=gap(A,'novig')
  if len(o)<100:print('LKA 1c',A,len(o),'too few');continue
  G_=collections.defaultdict(list);[G_[g].append(a-b) for g,_,a,b in o];v=list(G_.values());bs=sorted((lambda c:sum(map(sum,c))/sum(map(len,c)))(random.choices(v,k=len(v))) for _ in range(500));print(f"LKA 1c {A} and novig on the same number: {len(o)} bets, under hit {100*st.mean(h for _,h,_,_ in o):.1f}, {A} said {100*st.mean(a for *_,a,_ in o):.1f}, novig said {100*st.mean(b for *_,b in o):.1f}, apart {100*st.mean(a-b for *_,a,b in o):+.2f} [{100*bs[12]:+.2f} {100*bs[-13]:+.2f}]")
  if A in('draftkings','fanatics'):al+=o
print(f"LKA 1c refund books together: understate the under by {100*st.mean(b-a for *_,a,b in al):+.2f} points more than Novig | {'PASS' if st.mean(b-a for *_,a,b in al)>=.01 else 'FAIL'}")
# 2b names
ro=pd.read_parquet('https://github.com/nflverse/nflverse-data/releases/download/weekly_rosters/roster_weekly_2026.parquet');ro=ro[ro.position.isin(['QB','RB','FB','WR','TE'])&(ro.status=='ACT')];c=collections.defaultdict(set);[c[r.week,key(r.full_name)].add((r.gsis_id,r.team)) for r in ro.itertuples()];d={k[1] for k,v in c.items() if len({x[0] for x in v})>1}
wl={(g,k_) for g,m in NAMEK.items() for k_ in m.values()};print('LKA 2b cleaned names shared by two active skill players the same week:',len(d),'| of those with a line on Underdog last month:',len({k_ for _,k_ in wl if k_ in d}),'|','PASS' if not {k_ for _,k_ in wl if k_ in d} else 'LOOK')
