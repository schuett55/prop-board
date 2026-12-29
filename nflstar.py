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
SETS={'3 SEASONS':[(str(y)+b_,r) for y in(2024,2025,2026) for r in D_[y] for b_ in(str(r['b']),)],"UNDERDOG'S MONTH":[('UD',r) for r in D_['UD']]}
for src_,V in SETS.items():
  for kind,ok_ in RLS.items():
    D=collections.defaultdict(list);[D[r['d'],b].append(r) for b,r in V if ok_(r)];BD={c:sorted(q,key=lambda r:-SCO(r)) for c,q in D.items() if len({r['g'] for r in q})>=5}
    pay=lambda L,z:math.prod(r['x']/1.87 for r in L)*PZ[z]
    for cap in(99,4,3,2,1):
      N=[];W=[];w_=[];P_=[];mx=[];sims=[];zero=[];ns=[];one=[];evs=[]
      for c,q in BD.items():
        O,tot=night(q,cap)
        if len(O)<9:continue
        mx.append(max(tot.values()));ret=[all(r['y'] for r in L)*pay(L,z) for z,t,L in O];N.append((c[0],st.mean(ret)));W+=[x>0 for x in ret];zero.append(not any(ret))
        for z,t,L in O:p=math.prod(r['f'] for r in L);P_.append(p);evs.append(p*pay(L,z));w_+=[r['w'] for r in L]
        U={(r['p'],r['mk'],r['s']):r['f'] for _,_,L in O for r in L};IX=[[(r['p'],r['mk'],r['s']) for r in L] for _,_,L in O];PY=[pay(L,z) for z,_,L in O]
        for _ in range(60):h={u:rnd.random()<p for u,p in U.items()};x=[all(h[i] for i in I)*y for I,y in zip(IX,PY)];sims.append(st.mean(x));ns.append(not any(x))
        lose=collections.Counter(r['p'] for _,_,L in O for r in L if not r['y']);one.append(max(lose.values(),default=0))
      if len(N)<5:print('THR1 NFL',src_,kind,'cap',cap,'too few',len(N));continue
      G=collections.defaultdict(list);[G[d].append(v) for d,v in N];lo,hi=ci(G)
      print(f"THR1 NFL {src_} {kind} cap {cap if cap<99 else 'none'}: nights {len(N)} on {len(G)} days | leg value {100*st.mean(w_):.2f} | slip chance {100*st.mean(P_):.2f}% | paper return a $1 {st.mean(evs):.3f} | busiest player on {st.mean(mx):.1f} of 9, most {max(mx)} | if chances are right: swing {st.pstdev(sims):.2f}, no winner {100*st.mean(ns):.1f}% | what happened: slips won {100*st.mean(W):.1f}%, back {st.mean(v for _,v in N):.2f} [{lo:.2f} {hi:.2f}], no winner {100*st.mean(zero):.0f}%, slips one missed player sank {st.mean(one):.1f}")
    for nm_,f_ in(('main slip legs, 3 to 5',lambda q:[r for z,t,L in night(q,99)[0] if t==0 for r in L]),('its overs',lambda q:[r for z,t,L in night(q,99)[0] if t==0 for r in L if r['s']=='o']),('its unders',lambda q:[r for z,t,L in night(q,99)[0] if t==0 for r in L if r['s']=='u']),('best 10',lambda q:q[:10]),('11 to 50',lambda q:q[10:50]),('51 to 200',lambda q:q[50:200])):
      S_={}
      for c,q in BD.items():
        for r in f_(q):S_.setdefault((r['d'],r['g'],r['p'],r['mk'],r['s']),[]).append(r)
      if len(S_)<40:continue
      G=collections.defaultdict(list);a_=[];h_=[];n_=[]
      for k,v in S_.items():a,b=st.mean(r['f'] for r in v),st.mean(r['y'] for r in v);G[k[0]].append(b-a);a_.append(a);h_.append(b);n_.append(st.mean(1/r['x'] for r in v))
      lo,hi=ci(G);print(f"THR2 NFL {src_} {kind}, {nm_}: {len(S_)} picks {len(G)} days, said {100*st.mean(a_):.1f} hit {100*st.mean(h_):.1f} needed {100*st.mean(n_):.1f} gap {100*(st.mean(h_)-st.mean(a_)):+.1f} [{100*lo:+.1f} {100*hi:+.1f}]")
