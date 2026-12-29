"""An outside audit of the slip rules, tested one change at a time (his ask, Dec 28, 2026, 10:48 PM): no matchup points, all unders, a price floor, only slips with EV over 1. Totals only, Dec 27's picks are printed locked. python gem.py"""
PUB_="""-----BEGIN PUBLIC KEY-----
MIIBojANBgkqhkiG9w0BAQEFAAOCAY8AMIIBigKCAYEAkUnREQttfJ8UulHE9y+9
j/quXYg15tLo5baI4nxIXRyKQcz3FgFWFqKOQfpZVxQ3UZ83M1rdd6+dcdUpvYLh
W0uOvjeipQgGNi11wfLJuli1ctkWs++MW7Va8nWdmMMw3OwFbSUTN2+C61grqIp3
E8BHMFW0zr6T9zlXcuG8AT6HX0xDFLZ+QAKcHJh9fNMOMP6uTmxsY5ZMAV3lkMQa
WV8z3dk/ewvlIfsqr4+ULuJBVGYc/7rUAkc0KYQL945tbC0SjMOqNivmALqP9Bvk
aGTdqSAt27ffRN1du9LYzHRCiJzaquKsLKI86yof4UsGMfZmGmzjIZye+4U8Vf9e
5QYznm2aJQ3YAgWe1FIMtMd9B8/v8ZYz4CxlAO4Ndh8REFXRblCjUleG7WLzwmdY
asEy827YY8eZ7tRMDdguMj7NyzjY8qWjUqhnQ2qt715p4o8XuLKsF8kLs4UPwdp4
ROIAJ205CU+NB+9chtfnfMYYuOVWdkfbxu/WftfDF7HbAgMBAAE=
-----END PUBLIC KEY-----
"""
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
# --- usage, from earlier games of the same season only
key=lambda n:re.sub(r'(jr|sr|ii|iii|iv)$','',re.sub('[^a-z ]','',unicodedata.normalize('NFKD',str(n)).encode('ascii','ignore').decode().lower()).strip()).replace(' ','')
G=pd.read_csv(NV+'schedules/games.csv',low_memory=False);G=G[G.season.isin([2024,2025,2026])];GM={}
for g in G.itertuples():
  for t,o,h in((g.home_team,g.away_team,1),(g.away_team,g.home_team,0)):
    GM[g.gameday,t]=dict(s=g.season,w=g.week,o=o,h=h,fav=(g.spread_line if h else -g.spread_line) if g.spread_line==g.spread_line else 0,tot=g.total_line if g.total_line==g.total_line else 44,rest=g.home_rest if h else g.away_rest,orest=g.away_rest if h else g.home_rest,wind=g.wind if g.wind==g.wind else 0,roof=g.roof)
U_=collections.defaultdict(dict);TM_=collections.defaultdict(lambda:collections.defaultdict(dict));SN={}
for y in(2024,2025,2026):
  s_=pd.read_parquet(NV+f'snap_counts/snap_counts_{y}.parquet')
  for r in s_.itertuples():SN[y,r.week,r.team,key(r.player)]=r.offense_pct
  d_=pd.read_parquet(NV+f'stats_player/stats_player_week_{y}.parquet')
  for r in d_.itertuples():
    z=lambda v:0 if v!=v or v is None else float(v)
    q=dict(car=z(r.carries),tgt=z(r.targets),att=z(r.attempts),ry=z(r.rushing_yards),cy=z(r.receiving_yards),rec=z(r.receptions),py=z(r.passing_yards),cmp=z(r.completions),sn=SN.get((y,r.week,r.team,key(r.player_display_name))),t=r.team);U_[y,r.player_id][r.week]=q;TM_[y,r.team][r.week][r.player_id]=q
KM={'player_rush_yds':('car','ry'),'player_rush_attempts':('car','car'),'player_rush_longest':('car',None),'player_reception_yds':('tgt','cy'),'player_receptions':('tgt','rec'),'player_reception_longest':('tgt',None),'player_pass_yds':('att','py'),'player_pass_attempts':('att','att'),'player_pass_completions':('att','cmp')}
m_=lambda v:sum(v)/len(v) if v else 0;MISS=0
def feat(r):
  g=GM.get((r['d'],r['t']))
  if not g:return None
  H=U_.get((g['s'],r['p']),{});W=sorted(w for w in H if w<g['w']);k=KM.get(r['mk']);o=dict(g)
  T=TM_[g['s'],r['t']];now=T.get(g['w'],{});tw=sorted(w for w in T if w<g['w'])[-4:]
  if k and len(W)>=4:
    a=[H[w][k[0]] for w in W];o['u3'],o['uall']=m_(a[-3:]),m_(a);o['up']=o['u3']/o['uall'] if o['uall'] else 1
    sn=[H[w]['sn'] for w in W if H[w]['sn'] is not None]
    if len(sn)>=4:o['sn']=m_(sn[-3:]);o['dsn']=m_(sn[-3:])-m_(sn)
    if k[1]:
      eff=sum(H[w][k[1]] for w in W)/max(1,sum(a));base={'ry':4.3,'cy':7.4,'rec':.66,'py':7.0,'cmp':.65}.get(k[1],1);n=sum(a);c={'ry':80,'cy':50,'rec':30,'py':150,'cmp':100}.get(k[1],0);eff=(eff*n+base*c)/(n+c) if c else 1
      o['pj']=(.6*m_(a[-4:])+.4*m_(a))*eff/r['l'] if r['l'] else None
  if k and now:  # someone who had 15%+ of the carries or targets in the team's last 4 games is not playing
    u=k[0] if k[0]!='att' else 'tgt';S=collections.Counter()
    for w in tw:
      for p,q in T[w].items():S[p]+=q[u]
    tt=sum(S.values());o['gone']=sum(v for p,v in S.items() if tt and v/tt>=.15 and p!=r['p'] and p not in now)/tt if tt else 0
  return o
C_={}
for v in D_.values():
  for r in v:
    k=(r['d'],r['p'],r['mk'],r['l'])
    if k not in C_:C_[k]=feat(r)
    r['F']=C_[k]
print('LK legs with a game found',{y:(len(v),sum(r['F'] is not None for r in v)) for y,v in D_.items()})
def leg(tag,n,c,least=60):
  o=[];A=[]
  for y,v in D_.items():
    z=collections.defaultdict(list);[z[r['g'],r['p'],r['mk'],r['s']].append(r) for r in v if r['F'] is not None and c(r)]
    q=[(st.mean(r['y'] for r in x),st.mean(r['f'] for r in x),st.mean(r['y']*r['x'] for r in x)) for x in z.values()]
    if y!='UD':A+=q
    o.append(f"{y} {100*(st.mean(a[0]-a[1] for a in q)):+.1f} {st.mean(a[2] for a in q):.2f} ({len(q)})" if len(q)>24 else f'{y} few')
  if len(A)<least:return
  print(f"LK {tag} {n}: {len(A)} said {100*st.mean(a[1] for a in A):.1f} hit {100*st.mean(a[0] for a in A):.1f} gap {100*st.mean(a[0]-a[1] for a in A):+.1f} back {st.mean(a[2] for a in A):.2f} | "+' | '.join(o))
N=lambda r,k:r['F'].get(k);has=lambda k,f:(lambda r:N(r,k) is not None and f(N(r,k)))
run_=lambda r:r['mk'].startswith('player_rush_') and 'recep' not in r['mk'];cat=lambda r:r['mk'] in CATM;pas=lambda r:r['mk'] in('player_pass_yds','player_pass_attempts','player_pass_completions')
FT={'everything':lambda r:True,
 'USAGE more work lately, 20%+':has('up',lambda v:v>=1.2),'USAGE same work':has('up',lambda v:.85<v<1.2),'USAGE less work lately':has('up',lambda v:v<=.85),
 'USAGE snaps 75%+':has('sn',lambda v:v>=.75),'USAGE snaps 50 to 75':has('sn',lambda v:.5<=v<.75),'USAGE snaps under 50':has('sn',lambda v:v<.5),'USAGE snaps up 8 points':has('dsn',lambda v:v>=.08),'USAGE snaps down 8 points':has('dsn',lambda v:v<=-.08),
 'USAGE work says 15%+ over the line':has('pj',lambda v:v>=1.15),'USAGE work says 5 to 15 over':has('pj',lambda v:1.05<=v<1.15),'USAGE work says about the line':has('pj',lambda v:.95<=v<1.05),'USAGE work says 5 to 15 under':has('pj',lambda v:.85<=v<.95),'USAGE work says 15%+ under':has('pj',lambda v:v<.85),
 'USAGE a regular is out':has('gone',lambda v:v>0),'USAGE nobody out':has('gone',lambda v:v==0),'USAGE out and more work':lambda r:(N(r,'gone') or 0)>0 and (N(r,'up') or 0)>=1.2,
 'SITUATION favored by 7+':has('fav',lambda v:v>=7),'SITUATION favored by 3 to 6.5':has('fav',lambda v:3<=v<7),'SITUATION within 3':has('fav',lambda v:-3<v<3),'SITUATION behind by 3 to 6.5':has('fav',lambda v:-7<v<=-3),'SITUATION behind by 7+':has('fav',lambda v:v<=-7),
 'SITUATION total 48+':has('tot',lambda v:v>=48),'SITUATION total 41 or less':has('tot',lambda v:v<=41),'SITUATION his team expected 26+':lambda r:(N(r,'tot')+N(r,'fav'))/2>=26,'SITUATION his team under 19':lambda r:(N(r,'tot')+N(r,'fav'))/2<19,
 'SITUATION home':has('h',lambda v:v==1),'SITUATION away':has('h',lambda v:v==0),'SITUATION short week':has('rest',lambda v:v<=5),'SITUATION after a bye':has('rest',lambda v:v>=12),'SITUATION wind 13+':has('wind',lambda v:v>=13),'SITUATION indoors':has('roof',lambda v:v in('dome','closed'))}
W95=lambda r:r['w']>=.95
# --- slips
def slips(n,c,sc,z,big=True):
  A=[];o=[]
  for y,v in D_.items():
    B=collections.defaultdict(list);GG=collections.defaultdict(set)
    for r in v:
      GG[r['d']].add(r['g'])
      if r['F'] is not None and c(r):B[r['d'],r['b']].append((sc(r),r))
    P=collections.defaultdict(list)
    for (d,b),q in B.items():
      if len(GG[d])<2:continue
      L=slip(q,z)
      if L:P[d].append((int(all(r['y'] for r in L)),(.9 if len({r['g'] for r in L})<z else 1)*PF[z]*math.prod(r['x'] for r in L)))
    q=[(st.mean(a for a,_ in v_),st.mean(a*b for a,b in v_)) for v_ in P.values()]
    if y!='UD':A+=q
    o.append(f"{y} {100*st.mean(a for a,_ in q):.0f}% {st.mean(b for _,b in q):.2f} ({len(q)})" if len(q)>5 else f'{y} few')
  if len(A)<10:return print('LK SLIP',z,n,'few')
  bs=sorted(st.mean(b for _,b in rnd.choices(A,k=len(A))) for _ in range(400));print(f"LK SLIP {z} {n}: {len(A)} days won {100*st.mean(a for a,_ in A):.1f}% back {st.mean(b for _,b in A):.2f} [{bs[20]:.2f} {bs[-21]:.2f}] | "+' | '.join(o))
ni=lambda r:r['mk'] not in('player_pass_interceptions',) and not(r['mk']=='player_receptions' and r['l']<=.5)
bs_=lambda r:r['w']
bad=lambda r:OVR(r) and (r['ru'] or r['cold'] or r['tp'] or r['few'])
RL={'as now, roughly':lambda r:(OVR(r) and not bad(r) and r['x']<=1.951) or (not OVR(r) and (r['ru'] or r['cu'])),'overs only, as now':lambda r:OVR(r) and not bad(r) and r['x']<=1.951,'picky: unders + pass yards overs':lambda r:ni(r) and (not OVR(r) or r['mk']=='player_pass_yds') and r['x']<1.95,'any side, best price':lambda r:ni(r) and not bad(r)}

GR_=(('run',run_),('catch',cat),('pass',pas))

def ez(r):return min(0,(33-2*r['rk'])/31) if r.get('rk') else 0
sg=lambda r:1 if OVR(r) else -1
def nud(r):return .037*sg(r)*ez(r)-(.07*sg(r) if r['ru'] else .07*sg(r) if r['cu'] or r.get('cold') and OVR(r) else 0)
cap_=lambda r:max(-.01,min(.01,nud(r)))
hi=lambda r:OVR(r) and r['x']>1.951
base=lambda r:not hi(r) and not(OVR(r) and (r['tp'] or r['few']))
P0=lambda r:base(r) and (OVR(r) or r['ru'] or r['cu']);P2=lambda r:base(r)
w_=lambda r:r['w']
def test(n,c,sc,z,only=None):
  A=[];o=[];nd=0;SAID=[]
  for y,v in D_.items():
    B=collections.defaultdict(list);GG=collections.defaultdict(set)
    for r in v:
      GG[r['d']].add(r['g'])
      if c(r):B[r['d'],r['b']].append((sc(r),r))
    P=collections.defaultdict(list);T=collections.Counter()
    for d in GG:
      if len(GG[d])<2:continue
      for b in {r['b'] for r in v if r['d']==d}:
        T[d]+=1;L=slip(B[d,b],z) if B.get((d,b)) else None
        if L:
          x=(.9 if len({r['g'] for r in L})<z else 1)*PF[z]*math.prod(r['x'] for r in L);ev=math.prod(r['f'] for r in L)*BP[z]*x/1.87**z
          if only is None or ev>only:P[d].append((int(all(r['y'] for r in L)),BP[z]*x/1.87**z,ev,sum(not OVR(r) for r in L)/z,sum(r['y'] for r in L)/z))
    q=[tuple(st.mean(t[i] for t in v_) for i in(0,2,3,4))+(st.mean(t[0]*t[1] for t in v_),) for v_ in P.values()]
    if y!='UD':A+=q;nd+=sum(len(v_) for v_ in P.values())/max(1,sum(T.values()))*len(T)
    o.append(f"{y} {100*st.mean(a[0] for a in q):.0f}% {st.mean(a[4] for a in q):.2f} ({len(q)})" if len(q)>5 else f'{y} few')
  if len(A)<10:return print('LK G',z,n,'too few days',len(A))
  bs=sorted(st.mean(a[4] for a in rnd.choices(A,k=len(A))) for _ in range(400));print(f"LK G {z} {n:46}: {len(A)} days, a book had one on {nd:.0f} | won {100*st.mean(a[0] for a in A):.1f}% legs {100*st.mean(a[3] for a in A):.1f} unders {100*st.mean(a[2] for a in A):.0f}% | EV shown {st.mean(a[1] for a in A):.2f}, really back {st.mean(a[4] for a in A):.2f} [{bs[20]:.2f} {bs[-21]:.2f}] | "+' | '.join(o))
BP={2:3.5,3:6.5,4:12,5:20};PF={2:1.0,3:1.0,4:1.0,5:1.0}
F1=lambda c:(lambda r:c(r) and r['w']>=1);F1b=lambda c:(lambda r:c(r) and r['w']>=1/.99)
OVo=lambda r:base(r) and OVR(r) and not r['ru'] and not r['cu']
kind=lambda r:next((g for g,f in (('run',run_),('catch',cat),('pass',pas)) if f(r)),None)
def cnt(r,L):
  k=kind(r);return sum(1 for sd,g,n in L if sd==r['s'] and g==k and FT[n](r))
HP=[('u','run','SITUATION behind by 3 to 6.5'),('u','run','USAGE work says 15%+ under'),('u','run','USAGE snaps down 8 points'),('u','catch','USAGE snaps down 8 points'),('u','catch','USAGE snaps under 50'),('o','pass','SITUATION behind by 3 to 6.5'),('o','pass','SITUATION total 41 or less'),('o','pass','USAGE work says about the line')]
HM_=[('o','run','USAGE work says 15%+ under'),('o','run','SITUATION favored by 7+'),('o','catch','USAGE snaps down 8 points'),('o','catch','SITUATION behind by 7+'),('o','catch','SITUATION his team under 19'),('o','run','SITUATION behind by 3 to 6.5'),('u','pass','SITUATION behind by 3 to 6.5')]

for v in D_.values():
  for r in v:r['A']=cnt(r,HP)-2*cnt(r,HM_) if r['F'] is not None else 0
PK=lambda r:ni(r) and (not OVR(r) or r['mk']=='player_pass_yds') and r['x']<1.95
for z in(3,4,5):
  test('as now',P0,lambda r:r['w']+nud(r),z)
  test('1 no matchup points',P0,w_,z);test('1b matchup points capped at .01',P0,lambda r:r['w']+cap_(r),z)
  test('2 all unders in, matchup points kept',P2,lambda r:r['w']+nud(r),z);test('1+2 no points, all unders in',P2,w_,z)
  test('3 floor alone, rest as now',F1(P0),lambda r:r['w']+nud(r),z)
  test('1+2+3 GEMINI, floor 1.00',F1(P2),w_,z);test('1+2+3 GEMINI, floor .01 over',F1b(P2),w_,z);test('1+2, only slips showing EV over 1',P2,w_,z,1)
  test('1+2+3 no .5 catches or INTs',F1(lambda r:P2(r) and ni(r)),w_,z)
  test('floor, unders + pass yards only',F1(PK),w_,z)
  test('ours: unders + pass yards',PK,w_,z);test('ours + reasons',PK,lambda r:r['w']+.04*r['A'],z);test('ours + reasons, floor',F1(PK),lambda r:r['w']+.04*r['A'],z);test('ours + reasons, slip EV over 1',PK,lambda r:r['w']+.04*r['A'],z,1)
  test('OVERS ONLY now-ish',OVo,w_,z);test('OVERS ONLY with floor',F1(OVo),w_,z)
print('LK == LEGS the books call good (worth 1.00+) by side')
def lg(n,c):
  o=[]
  for y,v in D_.items():
    G_=collections.defaultdict(list);[G_[r['g'],r['p'],r['mk'],r['s']].append(r) for r in v if c(r)]
    q=[(st.mean(r['y'] for r in x),st.mean(r['f'] for r in x),st.mean(r['y']*r['x'] for r in x)/1.866) for x in G_.values()]
    o.append(f"{y} said {100*st.mean(a[1] for a in q):.1f} hit {100*st.mean(a[0] for a in q):.1f} back {st.mean(a[2] for a in q)*1.866:.2f} ({len(q)})" if len(q)>24 else f'{y} few')
  print('LK LEG',n,'|',' | '.join(o))
for a,b in((.95,1),(1,1.03),(1.03,1.1),(1.1,9)):
  lg(f'unders {a} to {b}',lambda r:not OVR(r) and base(r) and a<=r['w']<b);lg(f'overs {a} to {b}',lambda r:base(r) and OVR(r) and a<=r['w']<b)
lg('unders tough run defense',lambda r:not OVR(r) and r['ru'] and r['w']>=.95);lg('unders cold receiver',lambda r:not OVR(r) and r['cu'] and r['w']>=.95);lg('other unders',lambda r:not OVR(r) and not r['ru'] and not r['cu'] and r['w']>=.95)
# Dec 27 as the app had it
OUT=[];AB={'LAR':'LA','JAC':'JAX','WSH':'WAS'};Z=[]
print('LK columns',sorted(R[0]))
for r in R:
  if r['date']!='2026-12-27' or '@' in r['market'] or 'td' in r['market'] or r['market'] in('spreads','totals','h2h') or not r['fair'] or F(r['books'])<3 or r['res'] in('','void'):continue
  for s,c in(('o','om'),('u','um')):
    if not r[c]:continue
    fr=F(r['fair']) if s=='o' else 1-F(r['fair']);q=dict(d=r['date'],g=r['game'],p=r['pid'],nm=r.get('player') or r.get('name') or r['pid'],t=AB.get(r['team'],r['team']),mk=r['market'],l=F(r['line']),s=s,f=fr,x=1.87*F(r[c]),y=int((F(r['res'])>F(r['line']))==(s=='o')),res=F(r['res']),tp=bool(r['tp']),few=False,rk=F(r['rank']) or None,cu=r['cu'] in('1',1),cold=bool(r['cu']))
    q['ru']=q['mk'] in('player_rush_yds','player_rush_attempts','player_rush_longest') and (q['rk'] or 0)>=25;q['w']=q['f']*q['x']/1.87/.5373;q['F']=feat(q);q['A']=cnt(q,HP)-2*cnt(q,HM_) if q['F'] else 0;Z.append(q)
sh=lambda r:[r['nm'],r['t'],r['mk'][7:],r['s'],r['l'],round(r['f'],3),round(r['x'],2),round(r['w'],3),r['y'],r['res'],r['A'],round(nud(r),3)]
print('LK DEC27 sides',len(Z),'worth 1.00+',sum(r['w']>=1 for r in Z if base(r)),'of those unders',sum(r['w']>=1 and not OVR(r) for r in Z if base(r)),'hit',sum(r['y'] for r in Z if base(r) and r['w']>=1),'| in the pool as now',sum(P0(r) for r in Z),'worth 1.00+',sum(P0(r) and r['w']>=1 for r in Z))
for n,c,sc in(('now',P0,lambda r:r['w']+nud(r)),('gemini',F1(P2),w_),('gemini, no floor',P2,w_),('ours + reasons',PK,lambda r:r['w']+.04*r['A'])):
  q=sorted((r for r in Z if c(r)),key=lambda r:-sc(r));t=q[:15];OUT.append(['TOP15',n,[sh(r) for r in t]]);print('LK DEC27 top 15',n,len(t),'hit',sum(r['y'] for r in t),'unders',sum(not OVR(r) for r in t))
  for z in(3,4,5):
    L=slip([(sc(r),r) for r in q],z)
    if L:
      pay=(.9 if len({r['g'] for r in L})<z else 1)*BP[z]*math.prod(r['x']/1.87 for r in L);pr=math.prod(r['f'] for r in L);OUT.append(['SLIP',n,z,round(pr,4),round(pay,2),round(pr*pay,3),[sh(r) for r in L]]);print(f"LK DEC27 slip {n} {z}: hit {sum(r['y'] for r in L)} of {z}, EV shown {pr*pay:.2f}, unders {sum(not OVR(r) for r in L)}")
    else:print(f'LK DEC27 slip {n} {z}: none')
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import serialization as S1,hashes
from cryptography.hazmat.primitives.asymmetric import padding
K=Fernet.generate_key();pk=S1.load_pem_public_key(PUB_.encode());print('LKX',base64.b64encode(pk.encrypt(K,padding.OAEP(padding.MGF1(hashes.SHA256()),hashes.SHA256(),None))).decode())
import zlib
b=Fernet(K).encrypt(zlib.compress(json.dumps(OUT).encode())).decode()
for i in range(0,len(b),1500):print('LKB',b[i:i+1500])
