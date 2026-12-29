"""Locks with easier numbers (his ask, Dec 28, 2026, 8:11 PM: what can we test now). The easier numbers are ones sportsbooks really posted, chance from 3+ of them on that exact number, results real. Underdog's price is a guess: .93 / that chance (and .90 to be careful). Totals only. python locksalt.py"""
import os,sys,subprocess,pickle,collections,math,random,statistics as st
open('/tmp/lahook.py','w').write('''
import pickle,collections,statistics as st
RAW=(globals().get('G0') or dict(S=S))['S'];ALT=collections.defaultdict(lambda:collections.defaultdict(dict))
for gid,g in RAW['g'].items():
  if not g.get('r') or 'a' not in g:continue
  A_,H_t=TM.get(g['a'].split()[-1]),TM.get(g['h'].split()[-1]);one=[]
  for b,mk,p,pt,o,u in g['r']:
    if '@' in mk or 'td' in mk or pt is None or not pt%1 or b=='underdog' or o is None:continue
    w=WHO.get(('nfl',key(p),A_)) or WHO.get(('nfl',key(p),H_t))
    if not w:continue
    c=GR.get(b,b)
    if u is not None and 1<=ip(o)+ip(u)<1.2:ALT[gid,w[0],mk.rstrip('+')][pt].setdefault(c,ip(o)/(ip(o)+ip(u)))
    elif u is None:one.append((w[0],mk.rstrip('+'),pt,c,ip(o)*(.875 if b=='betmgm' else .92)))
  for p_,mk,pt,c,q in one:ALT[gid,p_,mk][pt].setdefault(c,q)
OUT=[]
for q_ in D.values():
  for r in q_:
    if '@' in r['mk'] or 'td' in r['mk']:continue
    v=STAT.get(('nfl',r['mk'],r['p']),{}).get(r['d'],0);A=[]
    for n,h_ in ALT.get((r['g'],r['p'],r['mk']),{}).items():
      h=[x for b,x in h_.items() if b!=r['b']]
      if len(h)<3 or (n<=r['l'] if r['s']=='u' else n>=r['l']):continue
      if r['mk'] in('player_rush_yds','player_reception_yds') and not(n==24.5 or n%10==9.5):continue
      f=st.median(h);A.append((n,1-f if r['s']=='u' else f,int((v<n) if r['s']=='u' else (v>n))))
    OUT.append(dict(g=r['g'],b=r['b'],p=r['p'],mk=r['mk'],s=r['s'],l=r['l'],f=r['f'],dec=r['dec'],y=r['y'],raw=r['raw'],d=r['d'],t=r['t'],A=sorted(A,key=lambda a:abs(a[0]-r['l']))))
pickle.dump(OUT,open(os.environ['EXP'],'wb'));print('exported',len(OUT));sys.exit()
''')
L1="exec(open('/tmp/lahook.py').read(),{**globals(),**locals()})\n";open('/tmp/exphook.py','w').write(L1);S={}
for y in(2024,2025,2026):
  r=subprocess.run([sys.executable,'rulecheck.py',str(y)],env=dict(os.environ,EXP=f'/tmp/a{y}.pkl'),capture_output=True,text=True)
  if os.path.exists(f'/tmp/a{y}.pkl'):S[y]=pickle.load(open(f'/tmp/a{y}.pkl','rb'))
  else:print('LA FAILED',y,r.stderr[-700:])
T=open('twoleg.py').read();a="""  VER=[('now',{})""";open('month_.py','w').write("import sys,os\n"+T.replace(a,"  import os\n  "+L1+a))
r=subprocess.run([sys.executable,'month_.py','month'],env=dict(os.environ,EXP='/tmp/am.pkl'),capture_output=True,text=True)
if os.path.exists('/tmp/am.pkl'):S['UD']=pickle.load(open('/tmp/am.pkl','rb'))
else:print('LA FAILED month',r.stderr[-700:])
rnd=random.Random(5);NG={}
for te,R in S.items():
  g=collections.defaultdict(set);[g[r['d']].add(r['g']) for r in R];NG[te]=g
  U=[r for r in R if r['s']=='u'];print('LA',te,'unders',len(U),'with an easier number at 3+ books',sum(bool(r['A']) for r in U))
gd=lambda r:r['s']=='u' and r['mk'] not in('player_receptions','player_pass_interceptions')
print('LA 1 EASIER NUMBERS ONE BY ONE, does the books\' chance hold')
def leg(n,rule,lo,hi):
  o=[]
  for te,R in S.items():
    z=collections.defaultdict(list)
    for r in R:
      if rule(r):
        for m,f,y in r['A']:
          if lo<=f<hi:z[r['g'],r['p'],r['mk'],m].append((f,y))
    v=[(st.mean(a for a,_ in x),x[0][1]) for x in z.values()]
    o.append(f"{te} ({len(v)}) said {100*st.mean(a for a,_ in v):.1f} hit {100*st.mean(b for _,b in v):.1f} back at .93 {st.mean(b*.93/a for a,b in v):.2f}" if len(v)>24 else f'{te} few ({len(v)})')
  print(f'  LA LEG {n:34} {lo} to {hi} |',' | '.join(o))
for lo,hi in((.58,.65),(.65,.72),(.72,.8),(.8,.9)):
  leg('good unders, any price',gd,lo,hi);leg('good unders, regular worth .97+',lambda r:gd(r) and r['raw']>=.97,lo,hi);leg('good unders, regular under .93',lambda r:gd(r) and r['raw']<.93,lo,hi);leg('rushing unders',lambda r:gd(r) and 'rush' in r['mk'],lo,hi);leg('receiving yards unders',lambda r:gd(r) and 'reception_yds' in r['mk'],lo,hi);leg('overs',lambda r:r['s']=='o',lo,hi)
print('LA 2 THE PAIR, every app day once, 2+ games')
def pair(n,cand,PRC=.93):  # cand(r) -> (score, chance, price or None, hit) or None
  o=[];AL=[]
  for te,R in S.items():
    P=collections.defaultdict(list)
    for r in R:
      if len(NG[te][r['d']])>1:
        c=cand(r)
        if c:P[r['d'],r['b']].append((c[0],rnd.random(),c,r))
    v=[]
    for k,X in P.items():
      X.sort(key=lambda x:(-x[0],x[1]));a=X[0];b=next((x for x in X if x[3]['g']!=a[3]['g'] and x[3]['p']!=a[3]['p']),None)
      if b:pr=[c[2] or PRC/c[1] for c in(a[2],b[2])];v.append((k[0],a[2][3]*b[2][3],pr[0]*pr[1],a[2][1]*b[2][1]))
    if te!='UD':AL+=[(te,)+x for x in v]
    tot=len({(r['d'],r['b']) for r in R if len(NG[te][r['d']])>1});o.append(f"{te} shows {100*len(v)/max(1,tot):.0f}% won {100*st.mean(x[1] for x in v):.0f} pays {st.mean(x[2] for x in v):.2f} back {st.mean(x[1]*x[2] for x in v):.2f} ({len(v)})" if len(v)>3 else f'{te} few ({len(v)})')
  if len(AL)<10:return print('  LA PAIR',n,'few',' | '.join(o))
  C=collections.defaultdict(list);[C[x[0],x[1]].append(x[2]*x[3]) for x in AL];c=[(sum(v),len(v)) for v in C.values()];b=sorted((lambda s:sum(p for p,_ in s)/sum(q for _,q in s))(rnd.choices(c,k=len(c))) for _ in range(400))
  print(f"  LA PAIR {n:46} all 3: won {100*st.mean(x[2] for x in AL):.1f} said {100*st.mean(x[4] for x in AL):.1f} pays {st.mean(x[3] for x in AL):.2f}x back {st.mean(x[2]*x[3] for x in AL):.2f} [{b[20]:.2f} {b[-21]:.2f}] days {len(C)} | ",' | '.join(o))
pair('regular number, likeliest first',lambda r:(r['f'],r['f'],r['dec'],r['y']) if gd(r) and r['f']>=.56 and r['raw']>=.93 else None)
def near(r,lo,hi):
  A=[a for a in r['A'] if lo<=a[1]<hi];return min(A,key=lambda a:abs(a[1]-(lo+hi)/2)) if A else None
for lo,hi in((.6,.68),(.64,.72),(.68,.76),(.72,.82)):
  for nm,rule in(('any good under',lambda r:gd(r)),('regular worth .97+',lambda r:gd(r) and r['raw']>=.97),('regular worth .97+, rushing',lambda r:gd(r) and r['raw']>=.97 and 'rush' in r['mk'])):
    for p in(.93,.90) if nm!='any good under' else (.93,):
      def c(r):
        if not rule(r):return None
        a=near(r,lo,hi);return a and (r['raw'],a[1],None,a[2])
      pair(f'easier {lo} to {hi}, {nm}, at {p}',c,p)
