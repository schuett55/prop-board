"""Which unders carry the lean, every bet once, 2024 to 2026 (outside request, Dec 28, 2026, 11:22 PM). Totals only. python kinds3.py"""
import os,sys,io,json,csv,zipfile,subprocess,pickle,collections,statistics as st
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);os.chdir(H)
import hist,offs
hist.main();offs.pull()
s=open('check.py').read();a="n=len(h),ru=mk in RU";i=s.rindex(a);s=s[:i]+"sx=SLIPX(x['seg'][-1],s),ex=len(N.get(l,{})),st=x['seg'][-1][0],bs=min([v[-1][0] for p_,m_,b_,v in BKS.get(x['g'],[]) if v and m_==mk and key(p_)==NAMEK[x['g']].get(x['p'])] or [-1]),"+s[i:];s=s.replace("\nelse:\n",'''
else:
  UM_={k:sorted((ip(int(a)),v) for a,v in m.items()) for k,m in json.load(open('udmap.json')).items()}
  def SLIPX(g,s):
    if g[4] is None or g[5] is None:return None
    q=ip(g[4])/(ip(g[4])+ip(g[5]))
    if abs(q-.5)<=.0225:return 1.87
    pr=ip(g[4] if s=='o' else g[5]);return 1.87*min(UM_[s],key=lambda z:abs(z[0]-pr))[1]
''',1);open('check.py','w').write(s)
R6=open('rebuild6.py').read();h=R6[R6.index("HOOK='''")+8:];h=h[:h.index("'''")].replace("'ea','d')","'ea','d','ex','st','bs','sx')")
for y in(2024,2025,2026):
  open('/tmp/exphook.py','w').write(h)
  r=subprocess.run([sys.executable,'rulecheck.py',str(y)],env=dict(os.environ,EXP=f'/tmp/q{y}.pkl'),capture_output=True,text=True);print('LK',y,'ok' if os.path.exists(f'/tmp/q{y}.pkl') else 'FAILED '+r.stderr[-500:])
T=open('twoleg.py').read();a="""  VER=[('now',{})""";assert T.count(a)==1
open('month_.py','w').write("import sys,os\n"+T.replace(a,"  import os\n"+'\n'.join('  '+l if l else l for l in h.split('\n'))+"\n"+a))
r=subprocess.run([sys.executable,'month_.py','month'],env=dict(os.environ,EXP='/tmp/qm.pkl'),capture_output=True,text=True);print('LK month','ok' if os.path.exists('/tmp/qm.pkl') else 'FAILED '+r.stderr[-900:])
Q=[r for r in pickle.load(open('/tmp/qm.pkl','rb'))[0] if '@' not in r['mk']]
NO=('player_receptions','player_pass_interceptions');ok=lambda r:r['f']>=.56 and r['raw']>=.93 and r['mk'] not in NO
from common import unlock
subprocess.run(['git','fetch','-q','--depth','1','origin','history'],check=True)
z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(subprocess.run(['git','show','FETCH_HEAD:history.json'],check=True,capture_output=True).stdout))))
R=[r for n in z.namelist() if n.startswith('log/lines-') for r in csv.DictReader(io.StringIO(z.read(n).decode())) if r['sport']=='nfl' and r['line']];A={(r['date'],r['pid'],r['market']):r for r in R}
F=lambda v:float(v or 0)


import random,math,re,unicodedata
import pandas as pd
rnd=random.Random(5);NV='https://github.com/nflverse/nflverse-data/releases/download/';OVR=lambda r:r['s']=='o'
PASSM={'player_pass_yds','player_pass_attempts','player_pass_completions','player_pass_tds','player_longest_completion','player_pass_interceptions'};CATM={'player_reception_yds','player_receptions','player_reception_longest'}
def slip(P,z,floor=0):  # app's shape: one a player, spread over games, two of a kind, two teams, no passer with his own catcher
  P=sorted((r for r in P if r[0]>=floor),key=lambda r:-r[0]);ng=len({r[1]['g'] for r in P}) or 1
  for cap in range(-(-z//ng),z+1):
    L=[]
    for v,r in P:
      if any(q['p']==r['p'] for q in L) or sum(q['g']==r['g'] for q in L)>=cap or sum(q['mk']==r['mk'] for q in L)>1:continue
      if any(q['t']==r['t'] and (q['mk'] in PASSM and r['mk'] in CATM or r['mk'] in PASSM and q['mk'] in CATM) for q in L):continue
      if len(L)==z-1 and len({q['t'] for q in L+[r]})<2:continue
      L.append(r)
      if len(L)==z:return L
  return None
PF={2:1.0,3:.994,4:.981,5:.875};rnd=random.Random(4)

# what an Underdog slip pays when a book's price is Underdog's: 1.87x while its own chance is within 2.25 points of 50, else udmap.json
UM={k:sorted((ip(int(a)),v) for a,v in m.items()) for k,m in json.load(open('udmap.json')).items()} if 'ip' in globals() else None
_ip=lambda a:100/(a+100) if a>0 else -a/(-a+100)
UM={k:sorted((_ip(int(a)),v) for a,v in m.items()) for k,m in json.load(open('udmap.json')).items()}
def X(dec,s):
  p=1/dec
  if abs(p/1.047-.5)<=.0225:return 1.87
  z=sorted(UM[s],key=lambda t:abs(t[0]-p))[:5];return 1.87*st.median(v for _,v in z)
D_={}
for y in(2024,2025,2026):
  D_[y]=[dict(r,x=X(r['dec'],r['s'])) for r in pickle.load(open(f'/tmp/q{y}.pkl','rb'))[0] if '@' not in r['mk'] and r['n']>=3]
D_['UD']=[dict(r,x=r['sx']) for r in Q if r.get('sx') and r['n']>=3]
for v in D_.values():
  for r in v:r['w']=r['f']*r['x']/1.87/.5373


# The outside review's questions 1 and 2 for football (Dec 29, 2026), same measures as three.py. The app's rules, close to: price, its rushing and cold rules, no matchup nudge.
rnd=random.Random(12);PZ={3:6.5,4:12,5:20}
def ci(G):
  z=[(sum(v),len(v)) for v in G.values() if v];b=sorted((lambda k:sum(a for a,_ in k)/sum(n for _,n in k))(rnd.choices(z,k=len(z))) for _ in range(500));return b[12],b[-13]
BADO=lambda r:r['s']=='o' and (r['ru'] or r['cold'] or r['tp'] or r['few'])
RLS={'Overs + unders':lambda r:(r['s']=='o' and not BADO(r) and r['x']<=1.951) or (r['s']=='u' and (r['ru'] or r['cu'])),'Overs only':lambda r:r['s']=='o' and not BADO(r) and r['x']<=1.951}
SCO=lambda r:r['w']+(.07 if r['s']=='u' else 0)
ORD=[(z,t) for t in range(3) for z in(3,4,5)]
def one_(P,z,ng):
  for cap in range(-(-z//ng),z+1):
    L=[]
    for r in P:
      if any(q['p']==r['p'] for q in L) or sum(q['g']==r['g'] for q in L)>=cap or sum(q['mk']==r['mk'] for q in L)>1:continue
      if any(q['t']==r['t'] and (q['mk'] in PASSM and r['mk'] in CATM or r['mk'] in PASSM and q['mk'] in CATM) for q in L):continue
      if len(L)==z-1 and len({q['t'] for q in L+[r]})<2:continue
      L.append(r)
      if len(L)==z:return L
def night(q,cap):
  tot=collections.Counter();us=collections.defaultdict(collections.Counter);O=[];ng=len({r['g'] for r in q})
  for z,t in ORD:
    L=one_(sorted((r for r in q[:200] if tot[r['p']]<cap),key=lambda r:-(SCO(r)-.03*us[z][r['p']])),z,ng)
    if not L:continue
    for r in L:us[z][r['p']]+=1;tot[r['p']]+=1
    O.append((z,t,L))
  return O,tot


"""Would a Hit chance / Payout builder be honest? Replays the sample's search on past nights. Named before looking: 1 are likely picks as likely as said, by band, 2 do the legs the search picks fall short of equal legs it left (selection bias), 3 slips: said against hit, at each target. Saved games only, totals only."""
import math,collections,random,statistics as st
RN=random.Random(8);PAY={3:6.5,4:12,5:20}
def rg(G):
  v=[(sum(x),len(x)) for x in G.values() if x];b=sorted((lambda k:sum(a for a,_ in k)/sum(n for _,n in k))(RN.choices(v,k=len(v))) for _ in range(500));return 100*b[12],100*b[487]
def gap(tag,q,mn=60):
  if len(q)<mn:return print('BT',tag,len(q),'too few')
  G=collections.defaultdict(list);[G[r['d']].append(r['y']-r['f']) for r in q];l,h=rg(G);print(f"BT {tag}: {len(q)}, {len(G)} days, said {100*st.mean(r['f'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f}, off by {100*st.mean(r['y']-r['f'] for r in q):+.1f} [{l:+.1f} {h:+.1f}], back {st.mean(r['y']*r['x'] for r in q)*.5373*1.0/.5373*1.0:.2f}")
def uniq(R):
  o={}
  for r in R:o.setdefault((r['d'],r['g'],r['p'],r['mk'],r['s']),r)
  return list(o.values())
def bands(tag,R):
  U=uniq(R)
  for s,n in(('ou','all'),('o','overs'),('u','unders')):
    for a,b in((.45,.5),(.5,.55),(.55,.6),(.6,.65),(.65,.7),(.7,.75),(.75,.8),(.8,.95),(.65,.95)):gap(f'1 {tag} {n} {100*a:.0f} to {100*b:.0f}%',[r for r in U if r['s'] in s and a<=r['f']<b])
def search(P,z,by,j):  # one pick a game. by h: chance fixed, best payout. by p: payout fixed, best chance
  A=(lambda r:-math.log(r['f'])) if by=='h' else (lambda r:math.log(r['x']/1.87)+2);C=(lambda r:math.log(r['x']/1.87)) if by=='h' else (lambda r:math.log(r['f']));Q=.02;D=[{} for _ in range(z+1)];D[0][0]=(0,0,())
  G=collections.defaultdict(dict)
  for r in P:
    k=round(A(r)/Q);c=C(r)+(RN.random()*.06 if j else 0)
    if k not in G[r['g']] or c>G[r['g']][k][0]:G[r['g']][k]=(c,A(r),r)
  for g in G.values():
    for n in range(z,0,-1):
      for a,c,L in list(D[n-1].values()):
        for cc,aa,r in g.values():
          q=round((a+aa)/Q);w=c+cc
          if q not in D[n] or w>D[n][q][1]:D[n][q]=(a+aa,w,L+(r,))
  return [v[2] for v in D[z].values()]
f_=lambda L:math.prod(r['f'] for r in L);x_=lambda L:math.prod(r['x']/1.87 for r in L)
def replay(tag,R,overs):
  BY=collections.defaultdict(list);[BY[r['d'],r.get('b')].append(r) for r in R if .3<=r['f']<=.95 and (not overs or r['s']=='o')];BY={k:v for k,v in BY.items() if len({r['g'] for r in v})>=3}
  tag+=' overs only' if overs else ' both sides'
  for z in(3,4,5):
    for by,TT in(('h',(.1,.2,.3,.4)),('p',(3,5,7,10,15))):
      S={t:[] for t in TT}
      for (d,b),q in BY.items():
        for j in range(3):
          Z=search(q,z,by,j)
          for t in TT:
            v=min(Z,key=lambda L:abs(math.log((f_(L) if by=='h' else PAY[z]*x_(L))/t)),default=None)
            if v and abs(math.log((f_(v) if by=='h' else PAY[z]*x_(v))/t))<.06:S[t].append((d,v))
      for t,v in S.items():
        if len(v)<30:continue
        win=[all(r['y'] for r in L) for _,L in v];G=collections.defaultdict(list);[G[d].append(w-f_(L)) for (d,L),w in zip(v,win)];l,h=rg(G);LG=[r for _,L in v for r in L];p=[PAY[z]*x_(L) for _,L in v]
        print(f"BT 3 {tag}, {z} legs, {'chance' if by=='h' else 'payout'} {t}: {len(v)} slips {len(G)} days, said {100*st.mean(f_(L) for _,L in v):.1f} hit {100*st.mean(win):.1f} [{l:+.1f} {h:+.1f}], pays {st.mean(p):.2f}x, back said {st.mean(f_(L)*a for (_,L),a in zip(v,p)):.2f} real {st.mean(w*a for w,a in zip(win,p)):.2f} | legs said {100*st.mean(r['f'] for r in LG):.1f} hit {100*st.mean(r['y'] for r in LG):.1f}")
        if z==3:PK[tag]+=[(d,r) for d,L in v for r in L]
PK=collections.defaultdict(list)
def bias(R):
  for tag,v in PK.items():
    u=uniq([r for _,r in v]);ks={(r['d'],r['g'],r['p'],r['mk'],r['s']) for r in u};ov='overs only' in tag;o=[r for r in uniq(R) if (r['d'],r['g'],r['p'],r['mk'],r['s']) not in ks and (not ov or r['s']=='o')]
    for a,b in((.4,.5),(.5,.6),(.6,.95)):gap(f'2 {tag}, legs it picked, {100*a:.0f} to {100*b:.0f}%',[r for r in u if a<=r['f']<b]);gap(f'2 {tag}, legs it left, {100*a:.0f} to {100*b:.0f}%',[r for r in o if a<=r['f']<b])
def run(tag,R):
  global PK
  PK=collections.defaultdict(list);bands(tag,R);[replay(tag,R,o) for o in(0,1)];bias(R)

A3=[r for y in(2024,2025,2026) for r in D_[y]];print('BT row',sorted(A3[0]))
def small(tag,R):  # exact counts, however few
  U=uniq(R)
  for s,n in(('ou','all'),('o','overs'),('u','unders')):
    for a,b in((.6,.65),(.65,.7),(.7,.75),(.75,.8),(.8,.99)):
      q=[r for r in U if r['s'] in s and a<=r['f']<b]
      if not q:print('B4',tag,n,f'{100*a:.0f}-{100*b:.0f}: none');continue
      G=collections.defaultdict(list);[G[r['d']].append(r['y']-r['f']) for r in q];l,h=rg(G) if len(q)>=10 else (0,0);print(f"B4 {tag} {n} {100*a:.0f}-{100*b:.0f}: {sum(r['y'] for r in q)} of {len(q)} ({len({(r['d'],r['p']) for r in q})} players, {len(G)} days), said {100*st.mean(r['f'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f}, range on the miss [{l:+.1f} {h:+.1f}]")
def modes(tag,R):
  for ov in(0,1):
    BY=collections.defaultdict(list);[BY[r['d'],r.get('b')].append(r) for r in R if .3<=r['f']<=.95 and (not ov or r['s']=='o')];BY={k:v for k,v in BY.items() if len({r['g'] for r in v})>=3};T=collections.defaultdict(list)
    for (d,b),q in BY.items():
      for z in(3,4,5):
        for j in(0,1):
          H=search(q,z,'h',j);P=search(q,z,'p',j)
          for t in(.1,.15,.2,.25,.3,.35,.4,.5):
            v=min(H,key=lambda L:abs(math.log(f_(L)/t)),default=None)
            if v and abs(math.log(f_(v)/t))<.06:T['Hit chance',z].append((d,v))
          for t in(2.5,3,4,5,6.5,8,10,12):
            v=min(P,key=lambda L:abs(math.log(PAY[z]*x_(L)/t)),default=None)
            if v and abs(math.log(PAY[z]*x_(v)/t))<.06:T['Payout',z].append((d,v))
          w=sorted((r for r in q),key=lambda r:-r['f']*r['x']);L=[]
          for r in w:
            if len(L)<z and all(r['g']!=x['g'] for x in L):L.append(r)
          if len(L)==z and not j:T['Best price only',z].append((d,tuple(L)))
    nm=tag+(' overs only' if ov else ' both sides')
    for m in('Hit chance','Payout','Best price only'):
      al=[v for z in(3,4,5) for v in T[m,z]]
      if len(al)<40:print('B5',nm,m,'few',len(al));continue
      lg=uniq([r for _,L in al for r in L]);G=collections.defaultdict(list);[G[r['d']].append(r['y']-r['f']) for r in lg];l,h=rg(G);print(f"B5 {nm}, {m}: {len(lg)} different legs, {len(G)} days, said {100*st.mean(r['f'] for r in lg):.1f} hit {100*st.mean(r['y'] for r in lg):.1f}, off by {100*st.mean(r['y']-r['f'] for r in lg):+.1f} [{l:+.1f} {h:+.1f}]")
      for a,b in((.04,.08),(.08,.13),(.13,.18),(.18,.24),(.24,.32),(.32,.45),(.45,.7)):
        q=[(d,L) for z in(3,4,5) for d,L in T[m,z] if a<=f_(L)<b]
        if len({d for d,_ in q})<12:continue
        G=collections.defaultdict(list);[G[d].append(all(r['y'] for r in L)-f_(L)) for d,L in q];l,h=rg(G);w=[all(r['y'] for r in L) for _,L in q];p=[PAY[len(L)]*x_(L) for _,L in q];print(f"B5   {nm}, {m}, slip chance {100*a:.0f}-{100*b:.0f}: {len(q)} slips {len(G)} days, said {100*st.mean(f_(L) for _,L in q):.1f} hit {100*st.mean(w):.1f}, miss [{l:+.1f} {h:+.1f}] | back per $1 said {st.mean(f_(L)*a for (_,L),a in zip(q,p)):.2f} real {st.mean(x*a for x,a in zip(w,p)):.2f}")
    al=uniq([r for v in BY.values() for r in v]);G=collections.defaultdict(list);[G[r['d']].append(r['y']-r['f']) for r in al];l,h=rg(G);print(f"B5 {nm}, every leg it could choose from: {len(al)}, said {100*st.mean(r['f'] for r in al):.1f} hit {100*st.mean(r['y'] for r in al):.1f}, off by {100*st.mean(r['y']-r['f'] for r in al):+.1f} [{l:+.1f} {h:+.1f}]")
def alts(tag,ROW):  # any number 3+ (or 2) sportsbooks priced both ways, one number a prop a band, nearest its middle
  for mn,lab in((3,'3+ books'),(2,'2 books')):
    for a,b in((.6,.65),(.65,.7),(.7,.75),(.75,.8),(.8,.97)):
      o={}
      for d,p,mk,s,f,n,y in ROW:
        if a<=f<b and (n>=3 if mn==3 else n==2):
          k=(d,p,mk,s)
          if k not in o or abs(f-(a+b)/2)<abs(o[k]['f']-(a+b)/2):o[k]=dict(d=d,f=f,y=y,s=s,p=p)
      for s,nm in(('ou','all'),('o','overs'),('u','unders')):
        q=[r for r in o.values() if r['s'] in s]
        if len(q)<10:print('B6',tag,lab,nm,f'{100*a:.0f}-{100*b:.0f}: {len(q)}');continue
        G=collections.defaultdict(list);[G[r['d']].append(r['y']-r['f']) for r in q];l,h=rg(G);print(f"B6 {tag}, {lab}, {nm} {100*a:.0f}-{100*b:.0f}: {len(q)}, {len({(r['d'],r['p']) for r in q})} players, {len(G)} days, said {100*st.mean(r['f'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f}, off by {100*st.mean(r['y']-r['f'] for r in q):+.1f} [{l:+.1f} {h:+.1f}]")
def rows_of(P,d,look):
  o=[]
  for (k,mk),B_ in P.items():
    a=look(k,mk,d)
    if a is None:continue
    N=collections.defaultdict(list)
    for b,v in B_.items():
      for pt,z in v.items():N[pt].append(z if isinstance(z,float) else z[0])
    for pt,v in N.items():
      if a==pt or len(v)<2:continue
      f=st.median(v);o+=[(d,k,mk,'o',f,len(v),int(a>pt)),(d,k,mk,'u',1-f,len(v),int(a<pt))]
  return o


U=uniq(A3);H=[r for r in U if r['f']>=.7];print('B7 70%+',len(H),'by season',dict(collections.Counter(r['d'][:7] for r in H)));print('B7 days',dict(collections.Counter(r['d'] for r in H)));print('B7 kinds',dict(collections.Counter((r['mk'].replace('player_',''),r['s']) for r in H)))
print('B7 books on it',dict(collections.Counter(r['n'] for r in H)),'on the exact number',dict(collections.Counter(r.get('ex') for r in H)),'games',len({r['g'] for r in H}),'most from one game',collections.Counter(r['g'] for r in H).most_common(3)[0][1])
for a,b in((.6,.65),(.65,.7),(.7,.99)):
  for y in('2024','2025','2026'):
    q=[r for r in U if a<=r['f']<b and (r['d'][:4]==y and r['d'][5:7]>'07' or r['d'][:4]==str(int(y)+1) and r['d'][5:7]<'03')]
    if q:print('B7',a,b,'season',y,len(q),'said',round(100*st.mean(r['f'] for r in q),1),'hit',round(100*st.mean(r['y'] for r in q),1),'days',len({r['d'] for r in q}))
print('B7 fields',{k:(v if isinstance(v,(int,float)) else type(v).__name__) for k,v in H[0].items() if k in('st','bs','ex','n')})
