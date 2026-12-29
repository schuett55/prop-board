"""Locks as he wants them (Dec 28, 2026, 8:52 PM): two players, bet $10 to $25, about double. The likeliest pair whose slip pays about 2x, on three seasons at what an Underdog slip pays, the real month, and the app's own saved board. Totals only. python locks2x.py"""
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
  S[y]=[dict(d=k[0],g=k[1],p=k[2],mk=k[3],s=k[4],l=k[5],f=st.mean(r['f'] for r in v),y=v[0]['y']) for k,v in z.items()]
  for r in S[y]:r['x']=pays(r['f'],r['s'])
S['UD']=[dict(d=r['d'],g=r['g'],p=r['p'],mk=r['mk'],s=r['s'],l=r['l'],f=r['f'],y=r['y'],x=r['sx']) for r in Q if r.get('sx') and r['n']>=3 and r['f']>=.5]
AP=[]
for r in R:
  if not r['fair'] or '@' in r['market'] or not r['market'].startswith('player_') or F(r['books'])<3 or r['res'] in('','void') or F(r['res'])==F(r['line']) or 'td' in r['market'] and 'pass' not in r['market']:continue
  for s_,c in(('o','om'),('u','um')):
    f=F(r['fair']) if s_=='o' else 1-F(r['fair'])
    if r[c] and f>=.5:AP.append(dict(d=r['date'],g=r['game'],p=r['player'],mk=r['market'],s=s_,l=F(r['line']),f=f,y=int((F(r['res'])>F(r['line']))==(s_=='o')),x=1.87*F(r[c])))
S['APP']=AP
KIND={'unders, no catches or ints':lambda r:r['s']=='u' and r['mk'] not in NO,'all unders':lambda r:r['s']=='u','overs':lambda r:r['s']=='o','any side':lambda r:True,'rushing unders':lambda r:r['s']=='u' and 'rush' in r['mk'] and 'reception' not in r['mk'],'receiving yards unders':lambda r:r['s']=='u' and r['mk'] in('player_reception_yds','player_reception_longest'),'catches unders':lambda r:r['s']=='u' and r['mk']=='player_receptions','unders + pass yards overs':lambda r:(r['s']=='u' and r['mk'] not in NO) or (r['s']=='o' and r['mk']=='player_pass_yds')}
def leg(n,c):
  o=[]
  for te in(2024,2025,2026,'UD','APP'):
    q=[r for r in S[te] if c(r)];o.append(f"{te} {len(q)} said {100*st.mean(r['f'] for r in q):.0f} hit {100*st.mean(r['y'] for r in q):.0f} back {st.mean(r['y']*r['x'] for r in q):.2f}" if q else f'{te} 0')
  print('LK LEG',n,'|',' | '.join(o))
for n,k in KIND.items():
  for a,b in((.56,.6),(.6,.65),(.65,.75)):leg(f'{n} {a} to {b}',lambda r:k(r) and a<=r['f']<b)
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
for n,k in KIND.items():
  for lo,hi in((1.8,2.2),(1.9,9),(2.2,2.8)):pr(n,k,lo,'likely',hi)
  pr(n,k,1.8,'value',2.4)
