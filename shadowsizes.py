"""Which sizes and which goal for the shadow board, on three seasons (his ask, Dec 29, 2026). Sportsbook closing prices stand in for Underdog's, chance x payout as an Underdog slip pays. Totals only. python shadowsizes.py"""
import os,math,collections,statistics as st,random,time
src=open('base3.py').read();src=src[:src.index("RC=lambda r:not OVR(r) and kind(r)")];exec(compile(src,'base3','exec'))
import shadow as S
from concurrent.futures import ProcessPoolExecutor
def conv(r):return dict(p=r['p'],pid=r['p'],t=r['t'],g=r['g'],m=r['mk'],mk=r['mk'],l=float(r['l']),s=r['s'],x=r['x']/1.87,f=r['f'],n=r['n'],y=r['y'],gdp=False,gds=False,gdm=False,**({'tp':1} if r.get('tp') or r.get('few') else {}))
JOB=[]
for y,v in D_.items():
  B=collections.defaultdict(list);GG=collections.defaultdict(set)
  for r in v:B[r['d'],r['b']].append(conv(r));GG[r['d']].add(r['g'])
  for d in GG:
    if len(GG[d])<3:continue
    for b in sorted((b for dd,b in B if dd==d),key=lambda b:-len(B[d,b]))[:3]:JOB.append((y,d,b,S.mark(B[d,b])))
CF={'2+3+4, most EV (as built)':dict(z=(2,3,4),s='ev',m=None),'3+4, most EV':dict(z=(3,4),s='ev',m=None),'2+3+4, EV for the swing':dict(z=(2,3,4),s='risk',m=None),'3+4, EV for the swing':dict(z=(3,4),s='risk',m=None),'3+4, swing, 6 longest at most':dict(z=(3,4),s='risk',m=6),'3+4, swing, no longest':dict(z=(3,4),s='risk',m=0),'3 only, swing':dict(z=(3,),s='risk',m=None)}
def one(j):
  y,d,b,L=j;o={}
  for n,c in CF.items():
    S.SIZES,S.SCORE,S.LMAX=c['z'],c['s'],c['m'];C,P=S.optimize(L);o[n]=[(len(x),all(l['y'] for l in x),S.quoted(x),S.prod(l['f'] for l in x),sum(l['y'] for l in x),sum(l['mk'] in S.LONG for l in x),sum(l['s']=='u' for l in x)) for x in C]
    if n.endswith('(as built)'):pl=(len(P),sum(l['mk'] in S.LONG for l in P),sum(S.worth(l)>1 for l in P))
  return y,d,b,o,pl
if __name__=='__main__':
  t=time.time();print('LK boards to rebuild',len(JOB),dict(collections.Counter(j[0] for j in JOB)))
  with ProcessPoolExecutor(4) as P:R=list(P.map(one,JOB,chunksize=2))
  print('LK minutes',round((time.time()-t)/60,1));rnd=random.Random(3)
  print('LK POOL of 22: longest lines on average',round(st.mean(r[4][1] for r in R),1),'worth over 1 in it',round(st.mean(r[4][2] for r in R),1))
  for n in CF:
    day=collections.defaultdict(list)
    for y,d,b,o,_ in R:day[y,d].append(o[n])
    for ys,lab in((None,'all'),((2024,),2024),((2025,),2025),((2026,),2026),(('UD',),'Underdog month')):
      D=[v for (y,d),v in day.items() if (y in ys if ys else y!='UD')]
      if len(D)<4:continue
      X=[s for v in D for q in v for s in q];net=[st.mean(sum(s[2]*s[1]-1 for s in q) for q in v) for v in D];stake=[st.mean(len(q) for q in v) for v in D];bk=lambda i:1+sum(net[k] for k in i)/max(1e-9,sum(stake[k] for k in i));bs=sorted(bk([rnd.randrange(len(D)) for _ in D]) for _ in range(2000));z=collections.Counter(s[0] for s in X)
      print(f"LK {n} | {lab}: days {len(D)}, with a slip {100*sum(a>0 for a in stake)/len(D):.0f}%, slips a day {st.mean(stake):.1f}, won {100*st.mean(s[1] for s in X):.1f}% expected {100*st.mean(s[3] for s in X):.1f}%, back {bk(range(len(D))):.2f} [{bs[50]:.2f} {bs[-51]:.2f}], day swing ${2*st.pstdev(net):.1f}, days with no win {100*st.mean(st.mean(not any(s[1] for s in q) for q in v if q) if any(v) else 1 for v in D):.0f}%, sizes {dict(sorted(z.items()))}, leg hit {100*sum(s[4] for s in X)/max(1,sum(s[0] for s in X)):.1f}, longest {100*sum(s[5] for s in X)/max(1,sum(s[0] for s in X)):.0f}%, unders {100*sum(s[6] for s in X)/max(1,sum(s[0] for s in X)):.0f}%" if X else f'LK {n} | {lab}: none')
  A=[l for j in JOB if j[0]!='UD' for l in j[3] if l['n']>=3 and 'interceptions' not in l['mk'] and l['x']*1.87<=1.951 and not(l['s']=='u' and l['l']<1)]
  for n,c in(('worth 1.00+ not longest',lambda l:l['mk'] not in S.LONG and 1<=S.worth(l)),('worth 1.00+ longest',lambda l:l['mk'] in S.LONG and 1<=S.worth(l)),('worth .97 to 1.00 not longest',lambda l:l['mk'] not in S.LONG and .97<=S.worth(l)<1),('worth .97 to 1.00 longest',lambda l:l['mk'] in S.LONG and .97<=S.worth(l)<1),('worth 1.00+ overs',lambda l:l['s']=='o' and 1<=S.worth(l)),('worth 1.00+ unders',lambda l:l['s']=='u' and 1<=S.worth(l)),('worth 1.05 to 1.10',lambda l:1.05<=S.worth(l)<1.1),('worth 1.10 to 1.15',lambda l:1.1<=S.worth(l)<1.15),('worth 1.15+',lambda l:S.worth(l)>=1.15)):
    G=collections.defaultdict(list);[G[S.lid(l),l['g']].append(l) for l in A if c(l)];q=[(st.mean(l['y'] for l in v),st.mean(l['f'] for l in v),st.mean(1/(1.861*l['x']) for l in v)) for v in G.values()]
    if len(q)>9:print(f"LK LEGS {n}: {len(q)} hit {100*st.mean(a[0] for a in q):.1f} said {100*st.mean(a[1] for a in q):.1f} needed {100*st.mean(a[2] for a in q):.1f}")
