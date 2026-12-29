"""Morning against close and price movement, the simple list, Underdog's own month. Totals only. python diag2.py"""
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
print('LKD table,when,days,legs,said_pct,hit_pct,needed_pct,return_per_leg')
print('LKE table,when,legs,avg_fair_at_pick,avg_fair_at_close,avg_change_pts,moved_our_way_pct,moved_against_pct')
print('LKF table,when,slip_legs,days,winners,avg_return,avg_payout_x')
for w in('8','11','close'):
  TOP=[];SL2=collections.defaultdict(list);AP=[]
  for d,ks in DAY.items():
    T=T_at(d,ks,w);P=[r for k in ks if T(k)<=KO[E[k][0]['g']]-300 for s in 'ou' for r in[rowof(k,T(k),s)] if r and PKM(r)]
    u=set();q=[]
    for r in sorted(P,key=lambda r:-r['raw']):
      if r['p'] not in u:u.add(r['p']);q.append(r)
      if len(q)==5:break
    TOP+=q;ng=len({E[k][0]['g'] for k in ks});AP+=[r for r in P if r['raw']>=.97]
    if ng>1:
      for z in(3,4,5):
        L=build2(P,z,ng)
        if L:x=BP2[z]*math.prod(r['dec']/1.87 for r in L)*(.9 if len({r['g'] for r in L})<z else 1);SL2[z].append((int(all(r['y'] for r in L)),x,L))
  lab='closing (5 min before kickoff)' if w=='close' else w+' AM Central'
  for n,Q_ in(('best 5 a day',TOP),('all worth .97+',AP),('best 5, unders',[r for r in TOP if r['s']=='u']),('best 5, pass yards overs',[r for r in TOP if r['s']=='o']),('slip legs',[r for z in SL2.values() for _,_,L in z for r in L])):
    if not Q_:print(f'LKD {lab},{n},none');continue
    print(f"LKD {lab},{n},{len({r['d'] for r in Q_})},{len(Q_)},{100*st.mean(r['f'] for r in Q_):.1f},{100*st.mean(r['y'] for r in Q_):.1f},{100*st.mean(1.002/r['dec'] for r in Q_):.1f},{st.mean(r['y']*r['dec'] for r in Q_):.2f}")
    if w!='close':
      c=[]
      for r in Q_:
        a,b=fairat(r['k'],max(0,(KO[r['g']]-T_at(r['d'],0,w)(r['k']))/3600),r['l']),fairat(r['k'],.09,r['l'])
        if a is not None and b is not None:c.append((a,b) if r['s']=='o' else (1-a,1-b))
      if c:print(f"LKE {lab},{n},{len(c)},{100*st.mean(a for a,_ in c):.1f},{100*st.mean(b for _,b in c):.1f},{100*st.mean(b-a for a,b in c):+.2f},{100*st.mean(b-a>.002 for a,b in c):.0f},{100*st.mean(a-b>.002 for a,b in c):.0f}")
  for z,v in SL2.items():print(f"LKF {lab},{z},{len(v)},{sum(a for a,_,_ in v)},{st.mean(a*x for a,x,_ in v):.2f},{st.mean(x for _,x,_ in v):.1f}")
