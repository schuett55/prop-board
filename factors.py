"""Which factors help every kind of pick (his ask, Dec 28, 2026, 9:06 PM): more books, form, defense, chance, for Locks, the 3 to 5 leg slips and the Hail Mary. Totals only. python factors.py"""
import os,sys,subprocess,pickle,collections
H=os.path.dirname(os.path.abspath(__file__));os.chdir(H)
# 1. the Hail Mary's possible legs, by season: rulecheck's season loader with check.py's long shot part
S0=open(H+'/rulecheck.py').read();i=S0.index("T=open('twoleg.py').read()")
HM=S0[:i].replace("'rulecheck.py',str(Y)]","'hmexam_.py',str(Y)]")+'''
SRC=open('check.py').read();j=SRC.index("  D=DH\\n");SRC=SRC[:j]+"""  D=DH
  import pickle
  K_=('g','b','p','mk','d','dec','f','y','l','pos','t','rk','n','hh','h','own','gm','td','ru','raw','cold','tp')
  pickle.dump(({k:[{x:r.get(x) for x in K_} for r in v] for k,v in D.items()},{(k,z,s):[(r['y'],r['dec'],r['f'],r['td']) for r in L] for k,q in D.items() for z in(3,4,5) for s in(2,3) for L in hm(q,z,s)}),open(os.environ['HMX'],'wb'));print('  EX rows',sum(map(len,D.values())));sys.exit()
else:
  pass
"""
SRC=SRC.replace("def everything(tag):","def everything(tag):\\n  return\\ndef everything_old(tag):",1)
os.chdir(W);sys.argv=['check.py','season'];exec(compile(SRC,W+'/check.py','exec'),dict(__name__='__main__',__file__=W+'/check.py'))
'''
open(H+'/hmexam_.py','w').write(HM);HX={}
for y in(2024,2025,2026):
  f=f'/tmp/hm{y}.pkl';r=subprocess.run([sys.executable,'hmexam_.py',str(y)],env=dict(os.environ,HMX=f),capture_output=True,text=True)
  if os.path.exists(f):HX[y]=pickle.load(open(f,'rb'));print('EX Hail Mary',y,'days',len({k[0] for k in HX[y][0]}),'legs',sum(map(len,HX[y][0].values())))
  else:print('EX FAILED',y,r.stdout[-300:],r.stderr[-900:])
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

import random
rnd=random.Random(5);K_=lambda r:r['mk'][7:]
# what an Underdog slip really pays for a pick the books give this chance, from the month (slip x rebuilt with udmap.json)
B=(.5,.53,.56,.59,.62,.66,.72,.8,1.01);W={}
for s_ in 'ou':
  for a,b in zip(B,B[1:]):
    v=[r['f']*r['sx'] for r in Q if r.get('sx') and r['s']==s_ and a<=r['f']<b and r['n']>=3]
    W[s_,a]=st.median(v) if len(v)>=12 else None;print('LK UD PAYS',s_,a,'n',len(v),'chance x payout',round(st.median(v),3) if v else '-')
def pays(f,s_):
  a=max(x for x in B if x<=max(f,.5));w=W[s_,a] or W[s_,.56] or .895;return w/f
S={}
for y in(2024,2025,2026):
  z=collections.defaultdict(list)
  for r in pickle.load(open(f'/tmp/q{y}.pkl','rb'))[0]:
    if '@' not in r['mk'] and r['n']>=3 and r['f']>=.5:z[r['d'],r['g'],r['p'],r['mk'],r['s'],r['l']].append(r)
  S[y]=[dict(d=k[0],g=k[1],p=k[2],mk=k[3],s=k[4],l=k[5],f=st.mean(r['f'] for r in v),y=v[0]['y'],hh=v[0]['hh'],rk=v[0]['rk'],n=max(r['n'] for r in v),pos=v[0]['pos'],sd=max(r['f'] for r in v)-min(r['f'] for r in v)) for k,v in z.items()]
  for r in S[y]:r['x']=pays(r['f'],r['s'])
S['UD']=[dict(d=r['d'],g=r['g'],p=r['p'],mk=r['mk'],s=r['s'],l=r['l'],f=r['f'],y=r['y'],x=r['sx'],hh=r['hh'],rk=r['rk'],n=r['n'],pos=r['pos'],sd=0) for r in Q if r.get('sx') and r['n']>=3 and r['f']>=.5]
AP=[]
for r in R:
  if not r['fair'] or '@' in r['market'] or not r['market'].startswith('player_') or F(r['books'])<3 or r['res'] in('','void') or F(r['res'])==F(r['line']) or 'td' in r['market'] and 'pass' not in r['market']:continue
  for s_,c in(('o','om'),('u','um')):
    f=F(r['fair']) if s_=='o' else 1-F(r['fair'])
    if r[c] and f>=.5:AP.append(dict(d=r['date'],g=r['game'],p=r['player'],mk=r['market'],s=s_,l=F(r['line']),f=f,y=int((F(r['res'])>F(r['line']))==(s_=='o')),x=1.87*F(r[c]),hh=None,rk=int(F(r['rank'])) or None,n=F(r['books']),pos=r['pos'],sd=0))
S['APP']=AP
KIND={'unders, no catches or ints':lambda r:r['s']=='u' and r['mk'] not in NO,'all unders':lambda r:r['s']=='u','overs':lambda r:r['s']=='o','any side':lambda r:True,'rushing unders':lambda r:r['s']=='u' and 'rush' in r['mk'] and 'reception' not in r['mk'],'receiving yards unders':lambda r:r['s']=='u' and r['mk'] in('player_reception_yds','player_reception_longest'),'catches unders':lambda r:r['s']=='u' and r['mk']=='player_receptions','unders + pass yards overs':lambda r:(r['s']=='u' and r['mk'] not in NO) or (r['s']=='o' and r['mk']=='player_pass_yds')}
def leg(n,c):
  o=[]
  for te in(2024,2025,2026,'UD','APP'):
    q=[r for r in S[te] if c(r)];o.append(f"{te} {len(q)} said {100*st.mean(r['f'] for r in q):.0f} hit {100*st.mean(r['y'] for r in q):.0f} back {st.mean(r['y']*r['x'] for r in q):.2f}" if q else f'{te} 0')
  print('LK LEG',n,'|',' | '.join(o))
def pr(n,k,least,mode='likely',cap=9):
  out=[];A=[]
  for te in(2024,2025,2026,'UD','APP'):
    G=collections.defaultdict(set);D=collections.defaultdict(list)
    for r in S[te]:
      G[r['d']].add(r['g'])
      if k(r) and r['f']>=.53 and r['x']>1.05:D[r['d']].append(r)
    days=[d for d in G if len(G[d])>1];P=[]
    for d in days:
      L=sorted(D[d],key=lambda r:(-r['f'],r['p'],r['mk']))[:60];best=None
      for i,a in enumerate(L):
        for b in L[i+1:]:
          if a['g']!=b['g'] and a['p']!=b['p'] and least<=a['x']*b['x']<=cap:
            v=a['f']*b['f'] if mode=='likely' else a['f']*b['f']*a['x']*b['x']
            if best is None or v>best[0]+1e-12:best=(v,a,b)
      if best:P.append((a_:=best[1],b_:=best[2],a_['f']*b_['f'],a_['x']*b_['x'],a_['y']*b_['y']))
    if P:out.append(f"{te} {len(P)} of {len(days)} won {100*st.mean(p[4] for p in P):.0f} back {st.mean(p[4]*p[3] for p in P):.2f}")
    else:out.append(f'{te} 0 of {len(days)}')
    if te in(2024,2025,2026):A+=P
  if A:
    w=[p[4]*p[3] for p in A];b=sorted(st.mean(rnd.choices(w,k=len(w))) for _ in range(500))
    print(f"LK TWO {n} {mode} {least}-{cap}: {len(A)} days won {100*st.mean(p[4] for p in A):.1f} said {100*st.mean(p[2] for p in A):.1f} pays {st.mean(p[3] for p in A):.2f} back {st.mean(w):.2f} [{b[25]:.2f} {b[-26]:.2f}] | "+' | '.join(out))


# 1. books
import study_part as SP_
import bookadd
bookadd.report(SP_.L,'NFL')
# 2. Locks with the four changes
OKK=('player_receptions','player_reception_yds','player_reception_longest','player_rush_yds','player_rush_attempts','player_rush_longest','player_rush_reception_yds');U=lambda r:r['s']=='u'
A4=lambda r:U(r) and r['mk'] in OKK and r['l']>.5
pr('LOCKS now, tested kinds, no .5',A4,1.8,'likely',2.2)
for n_ in(4,5,6,7):pr(f'LOCKS and {n_}+ books',lambda r:A4(r) and r['n']>=n_,1.8,'likely',2.2)
pr('LOCKS 5+ books and .5 lines',lambda r:U(r) and r['mk'] in OKK and r['n']>=5,1.8,'likely',2.2)
pr('LOCKS 5+, 1.7 to 2.3',lambda r:A4(r) and r['n']>=5,1.7,'likely',2.3);pr('LOCKS 5+, 1.8 to 2.4',lambda r:A4(r) and r['n']>=5,1.8,'likely',2.4)
# 3. the factors, on legs like the main slips use: near even, any season's sportsbook price
RAW={}
for y in(2024,2025,2026):
  z=collections.defaultdict(list)
  for r in pickle.load(open(f'/tmp/q{y}.pkl','rb'))[0]:
    if '@' not in r['mk'] and r['n']>=3 and r['raw']>=.95:z[r['g'],r['p'],r['mk'],r['s']].append(r)
  RAW[y]=[dict(v[0],f=st.mean(r['f'] for r in v),y=st.mean(r['y'] for r in v),bk=st.mean(r['y']*r['dec'] for r in v),n=max(r['n'] for r in v)) for v in z.values()]
def fac(tag,n,D,least=40):
  A=[r for v in D.values() for r in v]
  if len(A)<least:return
  G=collections.defaultdict(list);[G[r['g']].append((r['y']-r['f'],r['bk'])) for r in A];c=[(sum(a for a,_ in v),sum(b for _,b in v),len(v)) for v in G.values()];bs=[rnd.choices(c,k=len(c)) for _ in range(200)];b=sorted(sum(x[0] for x in s)/sum(x[2] for x in s) for s in bs)
  print(f"LK FAC {tag} {n}: {len(A)} said {100*st.mean(r['f'] for r in A):.1f} hit {100*st.mean(r['y'] for r in A):.1f} gap {100*st.mean(r['y']-r['f'] for r in A):+.1f} [{100*b[5]:+.1f} {100*b[-6]:+.1f}] back {st.mean(r['bk'] for r in A):.2f} | "+' '.join(f"{y} {100*st.mean(r['y']-r['f'] for r in v):+.1f} {st.mean(r['bk'] for r in v):.2f} ({len(v)})" if len(v)>14 else f'{y} few' for y,v in D.items()))
FQ=(('all',lambda r:True),('3 or 4 books',lambda r:r['n']<5),('5 or 6 books',lambda r:5<=r['n']<7),('7+ books',lambda r:r['n']>=7),('his side in 7+ of 10',lambda r:r['hh'] is not None and (r['hh'] if r['s']=='o' else 1-r['hh'])>=.7),('4 to 6 of 10',lambda r:r['hh'] is not None and .4<=(r['hh'] if r['s']=='o' else 1-r['hh'])<.7),('3 or fewer of 10',lambda r:r['hh'] is not None and (r['hh'] if r['s']=='o' else 1-r['hh'])<.4),('matchup helps',lambda r:r['rk'] and (r['rk']<=8 if r['s']=='o' else r['rk']>=25)),('matchup hurts',lambda r:r['rk'] and (r['rk']>=25 if r['s']=='o' else r['rk']<=8)),('worth .95 to .97',lambda r:r['raw']<.97),('worth .97 to 1.0',lambda r:.97<=r['raw']<1),('worth 1.0+',lambda r:r['raw']>=1),('chance under 48',lambda r:r['f']<.48),('chance 48 to 54',lambda r:.48<=r['f']<.54),('chance 54+',lambda r:r['f']>=.54),('interceptions',lambda r:'interception' in r['mk']),('not interceptions',lambda r:'interception' not in r['mk']))
for sd,nm in(('u','UNDERS'),('o','OVERS')):
  for n,c in FQ:fac('MAIN '+nm,n,{y:[r for r in v if r['s']==sd and c(r)] for y,v in RAW.items()})
# 4. the Hail Mary's legs
HMR={}
for y,(D_,_) in HX.items():
  z=collections.defaultdict(list)
  for q in D_.values():
    for r in q:z[r['g'],r['p'],r['mk'],r['l']].append(r)
  HMR[y]=[dict(v[0],y=st.mean(r['y'] for r in v),f=st.mean(r['f'] for r in v),bk=st.mean(r['y']*r['dec'] for r in v),n=max(r['n'] for r in v)) for v in z.values()]
FH=(('all',lambda r:True),('3 or 4 books',lambda r:r['n']<5),('5 or 6 books',lambda r:5<=r['n']<7),('7+ books',lambda r:r['n']>=7),('hit in 7+ of 10',lambda r:r['hh']>=.7),('hit in 5 or 6',lambda r:.5<=r['hh']<.7),('hit in 3 or 4',lambda r:.3<=r['hh']<.5),('hit in 2 or fewer',lambda r:r['hh']<.3),('soft defense',lambda r:r['rk'] and r['rk']<=8),('tough defense',lambda r:r['rk'] and r['rk']>=25),('no reason',lambda r:r['own']+r['gm']==0),('one reason',lambda r:r['own']+r['gm']==1),('two or more',lambda r:r['own']+r['gm']>=2),('worth under .9',lambda r:r['raw']<.9),('worth .9 to .95',lambda r:.9<=r['raw']<.95),('worth .95 to 1.0',lambda r:.95<=r['raw']<1),('worth 1.0+',lambda r:r['raw']>=1),('chance 40 to 45',lambda r:r['f']<.45),('chance 45 to 50',lambda r:.45<=r['f']<.5))
for t,nm in((False,'OVERS'),(True,'TDS')):
  for n,c in FH:fac('HM '+nm,n,{y:[r for r in v if bool(r['td'])==t and c(r)] for y,v in HMR.items()})
for m in sorted({r['mk'] for v in HMR.values() for r in v if not r['td']}):fac('HM KIND',m[7:],{y:[r for r in v if r['mk']==m] for y,v in HMR.items()})
