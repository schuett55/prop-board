"""Name a payout, 4x to 15x, leg count locked: any prop, any number, best chance that reaches it. His ask, Dec 28, 2026. Totals only. python dial2.py season|month"""
import os
T=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'scrub.py')).read()
def rep(a,b):
  global T
  assert T.count(a)==1,a;T=T.replace(a,b)
i=T.index("  print('  PAIR',tag");j=T.index("  sys.exit()\n")
T=T[:i]+"@@BODY@@"+T[j:]
rep("=(r['l'],real(r))","=(r['l'],real(r),r['d'])")
rep("def gain(m,l,d):","def gain(m,l,d,h):");rep("c=(m,l,d)","c=(m,l,d,h)")
rep("B=BM.get(m,[]);","B=[x for x in BM.get(m,[]) if (x[2]<MID)!=h];")
rep("for a,v in q) if","for a,v,_ in q) if")
rep("gain(r['mk'],r['l'],r['l']-n)","gain(r['mk'],r['l'],r['l']-n,r['d']<MID)")
rep("(.865 if any(h in r['mk'] for h in HARD) else .93)/f","((.865 if any(h in r['mk'] for h in HARD) else .93)-CUT)/f")
rep("  W_=.02\n","  W_=.02\n  CUT=0\n")
BODY='''  TG=(4,6,8,10,12,15);PF={2:1.0,3:.994,4:.981,5:.875}
  def sall(P,cap=60):  # one pass, every payout and 2 to 5 legs: target -> best slip
    out={};ng=len({r['g'] for r in P})
    for kf,zs in((lambda r:r['g'],[z for z in(2,3,4,5) if z<=ng]),(lambda r:(r['g'],r['t']),[z for z in(2,3,4,5) if z>ng])):
      if not zs:continue
      by=collections.defaultdict(list)
      for r in P:
        for o in OPT(r):by[kf(r)].append((o,r))
      nb=int(math.log(29)/.02)+2;A=np.full((6,nb),-1e9);A[0,0]=0;back=[]
      for g,O in by.items():
        O=sorted(O,key=lambda x:-x[0][0]*x[0][1])[:cap];N=A.copy();ch=np.full((6,nb),-1)
        for i,(o,r) in enumerate(O):
          s=int(round(math.log(o[1])/.02))
          if s<=0 or s>=nb:continue
          c=A[:-1,:nb-s]+math.log(o[0]);t=N[1:,s:];m=c>t;t[m]=c[m];ch[1:,s:][m]=i
        back.append((O,ch));A=N
      for t in TG:
        for z in zs:
          lo=math.ceil(math.log(t/PF[z])/.02);hi=int(math.log(t*1.25/PF[z])/.02)+1;row=A[z,lo:min(hi,nb)]
          if not len(row) or row.max()<-1e8:continue
          k=int(row.argmax())+lo;v=float(row.max());q=z
          t_=(z,t)
          L=[]
          for O,ch in back[::-1]:
            i=ch[q,k]
            if i>=0:
              o,r=O[i];L.append((o,r));q-=1;k-=int(round(math.log(o[1])/.02))
              if q==0:break
          if q==0:out[t_]=(v,L)
    return {t:v[1] for t,v in out.items()}
  def report(tag,D,pools):
    for oo in(1,0):
      for nm,pf in pools:
        if nm=='ours + any under' and oo:continue
        R=collections.defaultdict(lambda:collections.defaultdict(list));gm=collections.defaultdict(set)
        for k,q in D.items():
          gm[k[0]]|={r['g'] for r in q}
          for t,L in sall(pf(k,q,oo)).items():R[t][k[0]].append((int(all(o[2] for o,_ in L)),PF[len(L)]*math.prod(o[1] for o,_ in L),len(L),math.exp(sum(math.log(o[0]) for o,_ in L)),st.mean(o[3]==0 for o,_ in L)))
        for t in [(z,t) for z in(2,3,4,5) for t in TG]:
          B=R[t];ds=sorted(B)
          if len(ds)<8:continue
          m=lambda f,z=None:st.mean(st.mean(f(x) for x in B[d]) for d in (z or ds));bk=lambda z:f"{m(lambda x:x[0]*x[1],z):.2f}" if len(z)>=4 else 'few';h=len(ds)//2
          print(f"  PAIR {tag} {'OVERS' if oo else 'BOTH '} {nm:17} {t[0]} LEGS {t[1]:2}x days {len(ds)} legs {m(lambda x:x[2]):.1f} pays {m(lambda x:x[1]):4.1f} said {100*m(lambda x:x[3]):.0f} won {100*m(lambda x:x[0]):4.1f}% back {bk(ds)} halves {bk(ds[:h])} {bk(ds[h:])} | busy {bk([d for d in ds if len(gm[d])>=8])} fewer {bk([d for d in ds if len(gm[d])<8])} | regular {100*m(lambda x:x[4]):.0f}%")
  OPT=lambda r:opts(r,'both')
  allp=lambda k,q,oo:[dict(r,v=r['raw']) for r in q if OV(r) or not oo]+[dict(r,v=r['raw']) for r in TDS.get(k,[])]
  report(tag,D,(('ours',lambda k,q,oo:pool2(k,q,oo,'rules')),('ours + any under',lambda k,q,oo:pool2(k,q,oo,'all'))))
'''
T=T.replace("@@BODY@@",BODY)
exec(compile(T,'scrub.py','exec'))
