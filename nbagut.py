"""Is the chat's gut right? (his ask, Dec 29, 2026, 10:25 AM). Replays the app's NBA slips, swaps the legs the chat would swap, five reasons named before looking. Saved games only, totals only, changes nothing."""
import io,contextlib,collections,random,math,statistics as st
src=open('nbastudy.py').read();src=src[:src.index("UQ=lambda s,c=lambda r:1:")]
with contextlib.redirect_stdout(io.StringIO()):exec(compile(src,'nbastudy','exec'))
rnd=random.Random(11)
def miss(r):  # same as the red Careful note: missed the last 2+, or 3+ of the team's last 10
  P=[z for z in PLAY['nba',r['p']] if z<r['d']];T=sorted(z for z in TG[r['tm']] if z<r['d'])[-10:]
  if len(P)<5 or len(T)<8:return False
  g=[z not in PLAY['nba',r['p']] for z in T];return all(g[-2:]) or sum(g)>=3
def prep(Q):
  for r in Q:r['ms']=miss(r);r['ezz']=0 if not r['rk'] else (31-2*r['rk'])/29
prep(X);prep(E)
G1=lambda s,r:s=='o' and r['fav'] is not None and abs(r['fav'])>=12 and r.get('st')==3
G2=lambda s,r:s=='o' and r['ms']
G3=lambda s,r:s=='o' and r['avg'] is not None and .95*r['l']<=r['avg']<=1.05*r['l']
G4=lambda s,r:s=='u' and 'mn' in r and r['m3']>=1.2*r['mn']
G5=lambda s,r:r['n']==3
GUT={'1 blowout, starter over':G1,'2 red Careful, over':G2,'3 average right at his number, over':G3,'4 under, minutes just jumped':G4,'5 only 3 books':G5,'1 or 2 (what I did with Caruso)':lambda s,r:G1(s,r) or G2(s,r),'any of the five':lambda s,r:any(g(s,r) for g in(G1,G2,G3,G4,G5))}
SMB={'bet99','tonybet','betonlineag','onexbet','stoiximan','superbet_ro'};BP={3:6.5/1.87**3,4:12/1.87**4,5:20/1.87**5};BV=1/.5373/1.87
v9=lambda r,s:(r['f'] if s=='o' else 1-r['f'])*r[s]
def sc(s,r):k=1 if s=='o' else -1;return v9(r,s)+.037*k*r['ezz']+.04*k*((r['h'] if r['h'] is not None else .5)-.5)
Y=lambda s,r:r['y'] if s=='o' else 1-r['y']
okk=lambda L,r:all(x['p']!=r['p'] and x['g']!=r['g'] for _,x in L) and sum(x['mk']==r['mk'] for _,x in L)<2
def pct(b):b=sorted(b);return b[int(.025*len(b))],b[int(.975*len(b))-1]
def boot_(pairs):  # {day:[numbers]} mean over all, days redrawn
  v=[(sum(q),len(q)) for q in pairs.values()];return pct([(lambda z:sum(a for a,_ in z)/sum(b for _,b in z))(rnd.choices(v,k=len(v))) for _ in range(800)])
for src_,Q,k in(('SEASON, stand-in prices',[r for r in E if r['b'] in SMB and r['n']>=3],1),("UNDERDOG'S MONTH",[r for r in X if r['f'] and r['n']>=3],1/BV)):
  D=collections.defaultdict(list);[D[r['d'],r.get('b','UD')].append(r) for r in Q];days=sorted({d for d,_ in D});cut=days[len(days)//2]
  for kind,sd in(('Overs only','o'),('Overs + unders','ou')):
    BD={c:sorted([(s,r) for r in v for s in sd if r[s]],key=lambda z:-sc(*z)) for c,v in D.items()};SL=[]
    for c,q in BD.items():
      if len({r['g'] for _,r in q})<3:continue
      for z in(3,4,5):
        us=collections.Counter()
        for t in range(7):
          w=sorted(q[:150],key=lambda a:-(sc(*a)-.03*us[a[1]['p']]));L=[]
          for s,r in w:
            if okk(L,r):L.append((s,r))
            if len(L)==z:break
          if len(L)<z:break
          for _,x in L:us[x['p']]+=1
          SL.append((c,z,t,L))
    pays=lambda L,z:math.prod(x[s] for s,x in L)*BP[z]*k**z
    print(f"\nLKN ==== {src_}, {kind}: {len(SL)} slips, {len({c[0] for c,*_ in SL})} days (main slip + shuffles, 3 to 5 legs)")
    for z in(3,4,5):
      q=[s for s in SL if s[1]==z];q0=[s for s in q if s[2]==0]
      if q:print(f"LKN app as it is, {z} legs: won {100*st.mean(all(Y(*a) for a in s[3]) for s in q):.1f}% back {st.mean(all(Y(*a) for a in s[3])*pays(s[3],z) for s in q):.2f} | main slip only {len(q0)} won {100*st.mean(all(Y(*a) for a in s[3]) for s in q0):.1f}% back {st.mean(all(Y(*a) for a in s[3])*pays(s[3],z) for s in q0):.2f}")
    for n,g in GUT.items():
      if sd=='o' and n.startswith('4'):continue
      OUT,INN=[],[];dl=collections.defaultdict(list);dw=collections.defaultdict(list);ch=0;a3=[];LEG=collections.defaultdict(list);hv=[[],[]]
      for c,z,t,L in SL:
        bad=[i for i,a in enumerate(L) if g(*a)]
        if not bad:continue
        M=list(L);done=True
        for i in bad:
          rest=[a for j,a in enumerate(M) if j!=i];alt=next(((s,r) for s,r in BD[c] if not g(s,r) and okk(rest,r) and all(r['p']!=x['p'] for _,x in L)),None)
          if alt is None:done=False;break
          M[i]=alt
        if not done:continue
        ch+=1;wa,wb=all(Y(*a) for a in L),all(Y(*a) for a in M);pa,pb=wa*pays(L,z),wb*pays(M,z);dl[c[0]].append(pb-pa);dw[c[0]].append(wb-wa);a3.append((wa,wb,pa,pb))
        for i in bad:OUT.append((c,L[i]));INN.append((c,M[i]));LEG[c[0]].append(Y(*M[i])-Y(*L[i]));hv[c[0]>=cut].append(Y(*M[i])-Y(*L[i]))
      if ch<20:print(f'LKN {n}: only {ch} slips changed');continue
      u=lambda A:list({(c[0],a[1]['p'],a[1]['mk'],a[0]):a for c,a in A}.values());o,i_=u(OUT),u(INN);h=lambda A:f"said {100*st.mean(r['f'] if s=='o' else 1-r['f'] for s,r in A):.1f} hit {100*st.mean(Y(s,r) for s,r in A):.1f} ({len(A)} different)";l,hi=boot_(LEG);l2,h2=boot_(dl)
      print(f"LKN {n}: changed {ch} of {len(SL)} slips on {len(dl)} days | took off {h(o)}, put on {h(i_)} | per swap {100*st.mean(x for q in LEG.values() for x in q):+.1f} points [{100*l:+.1f} {100*hi:+.1f}], early {100*st.mean(hv[0]) if hv[0] else 0:+.1f} late {100*st.mean(hv[1]) if hv[1] else 0:+.1f} | those slips won {100*st.mean(a[0] for a in a3):.1f}% before, {100*st.mean(a[1] for a in a3):.1f}% after, back {st.mean(a[2] for a in a3):.2f} to {st.mean(a[3] for a in a3):.2f}, change [{l2:+.2f} {h2:+.2f}]")
  print(f"LKN -- EVERY LINE on {src_}, once each")
  for n,g in GUT.items():
    for s in 'ou':
      A=collections.defaultdict(list);[A[r['g'],r['p'],r['mk']].append(r) for r in Q if r[s] and g(s,r)]
      if len(A)<60:continue
      B=[(v[0],st.mean(r['f'] if s=='o' else 1-r['f'] for r in v),st.mean(Y(s,r) for r in v),st.mean(1/(r[s]*k*1.861/1.87) if k!=1 else 1/r[s] for r in v)) for v in A.values()];gg=collections.defaultdict(list);[gg[b[0]['d']].append(b[2]-b[1]) for b in B];l,hi=boot_(gg);print(f"LKN {n} {'over' if s=='o' else 'under'}: {len(B)} said {100*st.mean(b[1] for b in B):.1f} hit {100*st.mean(b[2] for b in B):.1f} needed {100*st.mean(b[3] for b in B):.1f}, gap [{100*l:+.1f} {100*hi:+.1f}]")
# the slips the app really saved and graded
import nba_opt as S
SV,_=S.gethist();SV=[s for s in SV if s['sport']=='nba'];K=lambda n:'Main slip' if n<6 else 'Buzzer Beater' if n in(9,94,95) else 'Price + Hot' if 100<n<110 else 'Game + Players' if 200<n<210 else 'Shuffle' if 300<n<310 else 'other'
SPR={}
for d,a,hh,hs,t in GM.values():
  if hs is not None:SPR[a,d]=SPR[hh,d]=hs
def flag(d,l):
  k_=key(l['p']);P=PLAY.get(('nba',k_),{})
  if d not in P:return None
  D_=[z for z in sorted(P) if z<d];tm=P[d][3];f=set();ln=float(l['l'])
  if l['s']!='o':return f
  V=STAT.get(('nba',l['mk'],k_),{});L=[V.get(z,0) for z in D_][-10:];sp=SPR.get((tm,d))
  if sp is not None and abs(sp)>=12 and len(D_)>=3 and all(IN[k_,z]['s'] for z in D_[-3:]):f.add(1)
  if miss(dict(p=k_,d=d,tm=tm)):f.add(2)
  if len(L)>=5 and .95*ln<=st.mean(L)<=1.05*ln:f.add(3)
  return f
print('\nLKN ==== SLIPS THE APP REALLY SAVED, dates',sorted({s['date'] for s in SV if s['res']}),'spreads saved for',sorted({d for _,d in SPR})[-3:])
UU={}
for g in('Main slip','Buzzer Beater','Price + Hot','Game + Players','Shuffle'):
  q=[s for s in SV if K(s['size'])==g and s['res'] in('won','lost')];A=[(s,[(l,flag(s['date'],l)) for l in s['legs'] if l.get('r') in('won','lost') and l.get('l') is not None]) for s in q]
  if not A:print('LKN',g,'none graded');continue
  for s,L in A:
    for l,f in L:
      if f is not None:UU[s['date'],l['p'],l['mk'],l['l'],l['s']]=(l,f)
  fl=[x for x in A if any(f and f&{1,2} for _,f in x[1])];cl=[x for x in A if x not in fl];w=lambda z:f"{sum(s['res']=='won' for s,_ in z)} of {len(z)} (expected {sum(s['prob'] for s,_ in z):.1f})";print(f"LKN {g}: won {w(A)}; with a leg I'd have swapped (1 or 2) {w(fl)}; without {w(cl)}")
for n,c in(('all',lambda f:1),('1 blowout',lambda f:1 in f),('2 Careful',lambda f:2 in f),('1 or 2',lambda f:f&{1,2}),('3 average at number',lambda f:3 in f),('none of them',lambda f:not f)):
  q=[l for l,f in UU.values() if c(f)]
  if q:print(f"LKN saved legs, once each, {n}: {len(q)} said {100*st.mean(l['f'] for l in q):.1f} hit {100*st.mean(l['r']=='won' for l in q):.1f}")
