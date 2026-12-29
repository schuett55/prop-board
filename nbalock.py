"""The likely kind of daily pick (his words, Dec 29, 2026: "more of a lock type pick regardless of price but price does help"). Seven ways named before looking. Saved games, totals only."""
import io,contextlib,collections,random,statistics as st
src=open('nbastudy.py').read();src=src[:src.index("UQ=lambda s,c=lambda r:1:")]
with contextlib.redirect_stdout(io.StringIO()):exec(compile(src,'nbastudy','exec'))
rnd=random.Random(3);SMB={'bet99','tonybet','betonlineag','onexbet','stoiximan','superbet_ro'}
v9=lambda r,s:(r['f'] if s=='o' else 1-r['f'])*r[s];ch=lambda s,r:r['f'] if s=='o' else 1-r['f'];w_=lambda s,r:v9(r,s)
blow=lambda s,r:s=='o' and r['fav'] is not None and abs(r['fav'])>=12 and r.get('st')==3
WAY={'A over, 65%+, best price':('o',lambda s,r:ch(s,r)>=.65,w_),'B over, 60%+, best price':('o',lambda s,r:ch(s,r)>=.6,w_),'C over, likeliest worth .93+':('o',lambda s,r:w_(s,r)>=.93,ch),'D over, likeliest, price ignored':('o',lambda s,r:1,ch),'E either side, 65%+, best price':('ou',lambda s,r:ch(s,r)>=.65,w_),'F A without blowouts':('o',lambda s,r:ch(s,r)>=.65 and not blow(s,r),w_),'G B without blowouts':('o',lambda s,r:ch(s,r)>=.6 and not blow(s,r),w_)}
for src_,Q,k in(('SEASON',[r for r in E if r['b'] in SMB],1),("UNDERDOG",[r for r in X if r['f']],1.87/1.86)):
  D=collections.defaultdict(list);[D[r['d'],r.get('b','UD')].append(r) for r in Q];cut=sorted({d for d,_ in D});cut=cut[len(cut)//2]
  for n,(sd,ok,ky) in WAY.items():
    for top in(1,3):
      O=collections.defaultdict(list)
      for (d,b),q in D.items():
        sn=set()
        for s,r in sorted(((s,r) for r in q for s in sd if r[s] and 1.25<=r[s]*k<=1.96 and r['n']>=3 and ok(s,r)),key=lambda a:-ky(*a)):
          if r['p'] in sn:continue
          sn.add(r['p']);O[d].append((r['y'] if s=='o' else 1-r['y'],ch(s,r),r[s]))
          if len(sn)==top:break
      A=[a for q in O.values() for a in q]
      if not A:print('LKN',src_,n,'none');continue
      f=lambda q:st.mean(a[0]*a[2] for a in q);v=list(O.values());bs=sorted(f([a for q in rnd.choices(v,k=len(v)) for a in q]) for _ in range(600));e,l=[[a for d,q in O.items() for a in q if (d>=cut)==t] for t in(False,True)]
      print(f"LKN {src_} {n}, top {top}: days {len(O)} of {len({d for d,_ in D})}, picks {len(A)}, said {100*st.mean(a[1] for a in A):.1f} hit {100*st.mean(a[0] for a in A):.1f} needed {100*st.mean(1/a[2] for a in A):.1f} pays {st.mean(a[2] for a in A):.2f} back {f(A):.2f} [{bs[15]:.2f} {bs[-16]:.2f}] halves {f(e) if e else 0:.2f} {f(l) if l else 0:.2f}")
