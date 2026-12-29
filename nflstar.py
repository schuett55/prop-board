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

def line(tag,V,md=40):
  S_=collections.defaultdict(list);[S_[r['d'],r['g'],r['p'],r['mk'],r['s']].append(r) for r in V]
  if len(S_)<md:print('FOL NFL',tag,len(S_),'too few');return
  G=collections.defaultdict(list);B=collections.defaultdict(list);x=[];y=[];nd=[]
  for k_,v in S_.items():a,b=st.mean(r['f'] for r in v),v[0]['y'];G[k_[0]].append(b-a);B[k_[0]].append(b*st.mean(r['x'] for r in v)/1.87*1.0/.5373/1.0*.5373*1.87);x.append(a);y.append(b);nd.append(st.mean(1/r['x'] for r in v))
  lo,hi=ci(G);l2,h2=ci(B);print(f"FOL NFL {tag}: {len(x)} bets {len(G)} days, said {100*st.mean(x):.1f} hit {100*st.mean(y):.1f} needed {100*st.mean(nd):.1f} gap {100*(st.mean(y)-st.mean(x)):+.1f} [{100*lo:+.1f} {100*hi:+.1f}] back {st.mean(z for v in B.values() for z in v):.2f} [{l2:.2f} {h2:.2f}]")
A3=[r for y in(2024,2025,2026) for r in D_[y]];BY=collections.defaultdict(list);[BY[r['d'],str(r['b'])].append(r) for r in A3]
for sd,nm_ in(('u','unders'),('o','overs')):
  for top in(3,10,50):line(f'3 seasons best {top} {nm_} a day',[r for q in BY.values() for r in sorted((r for r in q if r['s']==sd),key=lambda r:-r['w'])[:top]])
  for a,b in((.88,.92),(.92,.95),(.95,.98),(.98,1.01),(1.01,1.04),(1.04,1.08),(1.08,9)):line(f'3 seasons {nm_} worth {a} to {b}',[r for r in A3 if r['s']==sd and a<=r['w']<b]);line(f"Underdog month {nm_} worth {a} to {b}",[r for r in D_['UD'] if r['s']==sd and a<=r['w']<b])
for mk in sorted({r['mk'] for r in A3}):
  for sd in 'ou':
    for fl in(0,.95):
      o=[];g=[]
      for y in(2024,2025,2026,'UD'):
        S_=collections.defaultdict(list);[S_[r['d'],r['g'],r['p']].append(r) for r in D_[y] if r['mk']==mk and r['s']==sd and r['w']>=fl]
        if len(S_)<40:o.append(f'{y} few');g.append(None);continue
        b=st.mean(v[0]['y']*st.mean(r['x'] for r in v) for v in S_.values());o.append(f"{y} {b:.2f} ({len(S_)})");g.append(b)
      if any(g):print(f"FOL4 NFL {mk.replace('player_','')} {'over' if sd=='o' else 'under'} {'any price' if not fl else 'worth .95+'}: "+' | '.join(o)+(' ALL THREE SEASONS ABOVE 1' if all(x and x>=1 for x in g[:3]) else ''))
