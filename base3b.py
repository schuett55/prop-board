"""The agreed baseline on Underdog's own month, minutes before kickoff. Totals only. python base3b.py"""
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
for mins in(75,45,25):
  R=[];ways=collections.defaultdict(list)
  for d in DAY:
    gs=sorted({E[k][0]['g'] for k in DAY[d]},key=lambda g:KO[g]);grp=[]
    for g in gs:
      if grp and KO[g]-KO[grp[-1][0]]<=3000:grp[-1].append(g)
      else:grp.append([g])
    for G in grp:
      T=KO[G[0]]-60*mins;now=[r for g in G for k in GD[g] for r in[rowof(k,T,'u')] if r and RUNC(r)];later=[r for g in gs if KO[g]>=KO[G[0]] for k in GD[g] for r in[rowof(k,T,'u')] if r and RUNC(r)]
      R+=now
      for z in(2,3):
        for w,P,n in(('same kickoff time',now,len(G)),('all games left that day',later,sum(KO[g]>=KO[G[0]] for g in gs))):
          if n>=z:
            L=strict(P,z);ways[w,z].append(None if not L else (int(all(r['y'] for r in L)),{2:3.5,3:6.5}[z]*math.prod(r['dec']/1.87 for r in L)))
  c=[(1-a,1-b) for r in R for a,b in[(fairat(r['k'],mins/60,r['l']),fairat(r['k'],.09,r['l']))] if a is not None and b is not None]
  print(f"LKG {mins} min before: picks {len(R)} players {len({(r['g'],r['p']) for r in R})} said {100*st.mean(r['f'] for r in R):.1f} hit {100*st.mean(r['y'] for r in R):.1f} needed {100*st.mean(1.002/r['dec'] for r in R):.1f} back {st.mean(r['y']*r['dec'] for r in R)/1.87*1.866:.2f} | chance at pick {100*st.mean(a for a,_ in c):.1f} at kickoff {100*st.mean(b for _,b in c):.1f} moved our way {100*st.mean(b-a>.002 for a,b in c):.0f}% against {100*st.mean(a-b>.002 for a,b in c):.0f}%")
  for (w,z),v in sorted(ways.items()):
    q=[a for a in v if a];print(f"LKG   {z} legs, {w}: chances {len(v)}, slip there {len(q)}, won {sum(a for a,_ in q)}, back {st.mean(a*x for a,x in q) if q else 0:.2f}, pays {st.mean(x for _,x in q) if q else 0:.1f}")
