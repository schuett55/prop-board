"""One pick a day (his ask, Dec 29, 2026): five ways to choose it, named before looking. Saved NBA games only, totals only."""
import io,contextlib,collections,random,math,statistics as st
src=open('nbastudy.py').read();src=src[:src.index("UQ=lambda s,c=lambda r:1:")]
with contextlib.redirect_stdout(io.StringIO()):exec(compile(src,'nbastudy','exec'))
rnd=random.Random(3);SMB={'bet99','tonybet','betonlineag','onexbet','stoiximan','superbet_ro'}
v9=lambda r,s:(r['f'] if s=='o' else 1-r['f'])*r[s]
def app(s,r):k=1 if s=='o' else -1;return v9(r,s)+.037*k*(0 if not r['rk'] else (31-2*r['rk'])/29)+.04*k*((r['h'] if r['h'] is not None else .5)-.5)
ch=lambda s,r:r['f'] if s=='o' else 1-r['f']
blow=lambda s,r:s=='o' and r['fav'] is not None and abs(r['fav'])>=12 and r.get('st')==3
WAY={'1 best price, either side':('ou',lambda s,r:r['n']>=3,lambda s,r:v9(r,s)),'2 best price, unders':('u',lambda s,r:r['n']>=3,lambda s,r:v9(r,s)),'3 best price, unders, 5+ books':('u',lambda s,r:r['n']>=5,lambda s,r:v9(r,s)),'4 likeliest one at a good price (.97+)':('ou',lambda s,r:r['n']>=3 and v9(r,s)>=.97,ch),"5 the app's own top pick":('ou',lambda s,r:r['n']>=3,app),'7 likeliest .97+, no starter overs with a 12+ spread':('ou',lambda s,r:r['n']>=3 and v9(r,s)>=.97 and not blow(s,r),ch),'6 best price, overs':('o',lambda s,r:r['n']>=3,lambda s,r:v9(r,s))}
for src_,Q in(('SEASON',[r for r in E if r['b'] in SMB]),("UNDERDOG",[r for r in X if r['f']])):
  D=collections.defaultdict(list);[D[r['d'],r.get('b','UD')].append(r) for r in Q];cut=sorted({d for d,_ in D});cut=cut[len(cut)//2]
  for n,(sd,ok,key_) in WAY.items():
    for top in(1,3,5):
      O=collections.defaultdict(list)
      for (d,b),q in D.items():
        w=sorted(((s,r) for r in q for s in sd if r[s] and r[s]*(1 if src_=='SEASON' else 1.87/1.86)<=1.96 and ok(s,r)),key=lambda a:-key_(*a));sn=set()
        for s,r in w:
          if r['p'] in sn:continue
          sn.add(r['p']);O[d].append((r['y'] if s=='o' else 1-r['y'],ch(s,r),r[s],s=='u'))
          if len(sn)==top:break
      A=[a for q in O.values() for a in q]
      if not A:continue
      f=lambda q:st.mean(a[0]*a[2] for a in q);v=list(O.values());bs=sorted(f([a for q in rnd.choices(v,k=len(v)) for a in q]) for _ in range(600));e,l=[[a for d,q in O.items() for a in q if (d>=cut)==t] for t in(False,True)]
      print(f"LKN {src_} {n}, top {top}: days {len(O)}, picks {len(A)}, said {100*st.mean(a[1] for a in A):.1f} hit {100*st.mean(a[0] for a in A):.1f} needed {100*st.mean(1/a[2] for a in A):.1f} back {f(A):.2f} [{bs[15]:.2f} {bs[-16]:.2f}] halves {f(e) if e else 0:.2f} {f(l) if l else 0:.2f}, unders {100*st.mean(a[3] for a in A):.0f}%")

# the picks the rule would drop: how often way 4 landed on one, and how they did
for src_,Q in(('SEASON',[r for r in E if r['b'] in SMB]),("UNDERDOG",[r for r in X if r['f']])):
  D=collections.defaultdict(list);[D[r['d'],r.get('b','UD')].append(r) for r in Q];a=[]
  for q in D.values():
    w=max(((s,r) for r in q for s in 'ou' if r[s] and r[s]*(1 if src_=='SEASON' else 1.87/1.86)<=1.96 and r['n']>=3 and v9(r,s)>=.97),key=lambda z:ch(*z),default=None)
    if w and blow(*w):a.append((w[1]['y'],ch(*w),w[1]['o'],w[1]['d']))
  print('LKN',src_,'way 4 landed on a dropped one',len(a),'of',len(D),'days',len({x[3] for x in a}),f"said {100*st.mean(x[1] for x in a):.1f} hit {100*st.mean(x[0] for x in a):.1f} needed {100*st.mean(1/x[2] for x in a):.1f}" if a else '')
  B=[r for r in Q if r['o'] and r['n']>=3 and v9(r,'o')>=.97 and blow('o',r)];print('LKN',src_,'every such over worth .97+',len(B),f"said {100*st.mean(r['f'] for r in B):.1f} hit {100*st.mean(r['y'] for r in B):.1f} needed {100*st.mean(1/r['o'] for r in B):.1f} days {len({r['d'] for r in B})}" if B else '')
