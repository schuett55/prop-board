"""When to take the kickoff unders, and is it one sportsbook or the whole market (outside request, Dec 28, 2026, 11:37 PM). Underdog's own month. Totals only. python base4.py"""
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
print('LKT set,minutes,picks,book_chance,ud_own_chance,gap_pts,worth,needed,chance_at_kick_same_number,clv_pts,up_pct,down_pct,ud_number_down,ud_number_up,hit')
P={}
for nm,sl in(('9 slates with 3+ games',[s for s in SL if len(s[1])>=3]),('every kickoff group',SL)):
  for m in(75,45,25,10):
    q=picks(sl,m);P[nm,m]=q;c=[];g=[];lm=[]
    for r in q:
      hv,_,_=books(r['k'],.09,r['l']);u=udp(r['k'],r['h']);e=udp(r['k'],.05)
      if len(hv)>=3:c.append((r['f'],1-st.median(hv.values())))
      if u and u[1]:g.append((r['f'],u[1]))
      if e:lm.append(e[0]-r['l'])
    print(f"LKT {nm} ({len(sl)}),{m},{len(q)},{100*md([r['f'] for r in q]):.1f},{100*md([b for _,b in g]):.1f},{100*md([a-b for a,b in g]):+.1f},{md([r['raw'] for r in q]):.3f},{100*md([1.002/r['dec'] for r in q]):.1f},{100*md([b for _,b in c]):.1f},{100*md([b-a for a,b in c]):+.2f},{100*md([b-a>.002 for a,b in c]):.0f},{100*md([a-b>.002 for a,b in c]):.0f},{100*md([z<0 for z in lm]):.0f},{100*md([z>0 for z in lm]):.0f},{100*md([r['y'] for r in q]):.1f}")
print('LKT same picks followed from 75 minutes')
for nm in('9 slates with 3+ games','every kickoff group'):
  A={(r['k'],r['l']):r for r in P[nm,75]};B_={(r['k'],r['l']):r for r in P[nm,45]};C_={(r['k'],r['l']):r for r in P[nm,25]}
  print(f"LKT {nm}: at 75 {len(A)}, still good at 45 {len(A.keys()&B_.keys())}, still good at 25 {len(A.keys()&C_.keys())}, new at 45 {len(B_.keys()-A.keys())}, new at 25 {len(C_.keys()-A.keys()-B_.keys())} | hit: stayed good to 25 {100*md([A[x]['y'] for x in A.keys()&C_.keys()]):.1f}, faded by 25 {100*md([A[x]['y'] for x in A.keys()-C_.keys()]):.1f} ({len(A.keys()-C_.keys())}), new since 75 {100*md([C_[x]['y'] for x in C_.keys()-A.keys()]):.1f} ({len(C_.keys()-A.keys())})")
sl9=[s for s in SL if len(s[1])>=3];n=0;ch=[]
for s in sl9:
  L=[strict(picks([s],m),3) for m in(75,45,25)]
  if all(L):ks=[{(r['k'],r['l']) for r in x} for x in L];ch.append((len(ks[0]&ks[1]),len(ks[0]&ks[2]),len(ks[1]&ks[2])))
print('LKT legs shared by the three slips, of 3: 75 and 45',md([a for a,_,_ in ch]),'75 and 25',md([b for _,b,_ in ch]),'45 and 25',md([c for _,_,c in ch]))
# --- sportsbooks
print('LKB book,picks_priced,exact_number_pct,avg_vs_others_pts,avg_abs_gap,min_since_last_change,moves_last_75m_per_pick,others_follow_slope,follows_others_slope,brier_own,brier_others,edge_share_if_dropped')
Q=P['every kickoff group',75];ALLB=collections.defaultdict(list)
R_=[]
for r in Q:
  h0,ex,S=books(r['k'],r['h'],r['l']);h1,_,_=books(r['k'],.09,r['l']);R_.append((r,h0,ex,S,h1))
def slope(p):  # through zero
  d=sum(a*a for a,_ in p);return sum(a*b for a,b in p)/d if d else 0
for b in sorted({b for _,h0,*_ in R_ for b in h0}):
  A=[(r,h0,ex,S,h1) for r,h0,ex,S,h1 in R_ if b in h0 and len(h0)>=4]
  if len(A)<60:continue
  o0=[st.median(v for c,v in h0.items() if c!=b) for _,h0,*_ in A];gap=[(1-h0[b])-(1-o) for (_,h0,*_),o in zip(A,o0)]
  lead=[];foll=[]
  for (r,h0,ex,S,h1),o in zip(A,o0):
    if b in h1 and sum(c!=b for c in h1)>=3:o1=st.median(v for c,v in h1.items() if c!=b);lead.append((h0[b]-o,o1-o));foll.append((o-h0[b],h1[b]-h0[b]))
  x_=[E[r['k']][0] for r,*_ in A];mv=[sum(0.09<=s[0]<=r['h'] for s in BK[r['g'],NAMEK[r['g']].get(r['p']),r['mk']].get(b,[])) for r,*_ in A]
  keep=[(1-o)*r['dec']/1.87/.5373>=.97 for (r,*_),o in zip(A,o0)]
  print(f"LKB {b},{len(A)},{100*md([b in ex for _,_,ex,_,_ in A]):.0f},{100*md(gap):+.1f},{100*md([abs(g) for g in gap]):.1f},{st.median(S[b] for *_,S,_ in A):.0f},{md(mv):.1f},{slope(lead):+.2f},{slope(foll):+.2f},{md([((1-h0[b])-r['y'])**2 for r,h0,*_ in A]):.4f},{md([((1-o)-r['y'])**2 for (r,*_),o in zip(A,o0)]):.4f},{100*md(keep):.0f}")
print('LKW == one book or the whole market')
S1=[];
for r,h0,ex,S,h1 in R_:
  need=.97*.5373*1.87/r['dec'];v=[1-p for p in h0.values()];ag=sum(p>=need for p in v)/len(v);lo=min(st.median(x for j,x in enumerate(v) if j!=i) for i in range(len(v))) if len(v)>3 else None;S1.append((r,ag,lo is not None and lo>=need,len(v)))
print('LKW books a pick, middle',st.median(n for *_,n in S1),'| share of books that agree it is worth .97+, average',round(100*md([a for _,a,_,_ in S1])),'| still .97+ whichever ONE book is dropped',round(100*md([k for _,_,k,n in S1 if n>3])),'%')
for n,c in(('under 60% of books agree',lambda a:a<.6),('60 to 79%',lambda a:.6<=a<.8),('80%+ agree',lambda a:a>=.8)):
  q=[r for r,a,_,_ in S1 if c(a)];print(f"LKW {n}: {len(q)} picks, hit {100*md([r['y'] for r in q]):.1f}, needed {100*md([1.002/r['dec'] for r in q]):.1f}, back {md([r['y']*r['dec'] for r in q])/1.87*1.866:.2f}")
for n,k_ in(('safe from dropping one book',True),('leans on one book',False)):
  q=[r for r,_,k,m in S1 if m>3 and k==k_];print(f"LKW {n}: {len(q)} picks, hit {100*md([r['y'] for r in q]):.1f}, needed {100*md([1.002/r['dec'] for r in q]):.1f}, back {md([r['y']*r['dec'] for r in q])/1.87*1.866:.2f}")
u=[(r,udp(r['k'],r['h'])) for r,*_ in R_];so=[]
for (r,h0,ex,S,h1) in R_:
  x=E[r['k']][0];B=BK.get((x['g'],NAMEK[x['g']].get(x['p']),x['mk']),{});n=[at(v,r['h'])[1] for v in B.values() if at(v,r['h'])];so.append((r,'higher' if r['l']>st.median(n) else 'lower' if r['l']<st.median(n) else 'same'))
for w in('higher','same','lower'):
  q=[r for r,z in so if z==w];print(f"LKW Underdog's number {w} than the books' middle: {len(q)} picks, hit {100*md([r['y'] for r in q]):.1f}, needed {100*md([1.002/r['dec'] for r in q]):.1f}, back {md([r['y']*r['dec'] for r in q])/1.87*1.866:.2f}")
