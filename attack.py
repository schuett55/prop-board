"""Three ways the unders finding could be fake (outside request, Dec 28, 2026, 11:49 PM). Totals only. python attack.py"""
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


BP={3:6.5,4:12,5:20}
base=lambda r:not(OVR(r) and (r['x']>1.951 or r['tp'] or r['few']))
def nud(r):
  sg=1 if OVR(r) else -1;e=min(0,(33-2*r['rk'])/31) if r.get('rk') else 0;return .037*sg*e-(.07*sg if r['ru'] or r['cu'] or r.get('cold') and OVR(r) else 0)
TR=(2024,2025);GR_=(('run',run_),('catch',cat),('pass',pas));kind=lambda r:next((g for g,f in GR_ if f(r)),None)
HP=[('u','run','SITUATION behind by 3 to 6.5'),('u','run','USAGE work says 15%+ under'),('u','run','USAGE snaps down 8 points'),('u','catch','USAGE snaps down 8 points'),('u','catch','USAGE snaps under 50'),('o','pass','SITUATION behind by 3 to 6.5'),('o','pass','SITUATION total 41 or less'),('o','pass','USAGE work says about the line')]
HM_=[('o','run','USAGE work says 15%+ under'),('o','run','SITUATION favored by 7+'),('o','catch','USAGE snaps down 8 points'),('o','catch','SITUATION behind by 7+'),('o','catch','SITUATION his team under 19'),('o','run','SITUATION behind by 3 to 6.5'),('u','pass','SITUATION behind by 3 to 6.5')]

def cnt(r,L):
  k=kind(r);return sum(1 for sd,g,n in L if sd==r['s'] and g==k and FT[n](r))
# reasons found on 2024 and 2025 only: 120+ picks, off the books by 4+ points and 2+ more than that kind as a whole, and the same direction in both seasons
def tab(ys):
  o={}
  for sd in 'uo':
    for gn,gf in GR_:
      B=collections.defaultdict(list);[B[r['g'],r['p'],r['mk']].append(r) for y in ys for r in D_[y] if r['s']==sd and r['w']>=.95 and gf(r) and r['F'] is not None]
      b0=st.mean(st.mean(a['y']-a['f'] for a in v) for v in B.values())
      for n,c in FT.items():
        q=[(v[0]['d'][:4],st.mean(a['y']-a['f'] for a in v)) for v in B.values() if c(v[0])]
        if n!='everything' and len(q)>=120:o[sd,gn,n]=(st.mean(a for _,a in q),b0,len(q))
  return o
def found(ys):
  t=tab(ys);p=[k for k,v in t.items() if v[0]>=.04 and v[0]-v[1]>=.02];m=[k for k,v in t.items() if v[0]<=-.04 and v[0]-v[1]<=-.02]
  each=[tab((y,)) if len(ys)>1 else t for y in ys];ok=lambda k,s:all(k not in e or (e[k][0]-e[k][1])*s>0 for e in each);return [k for k in p if ok(k,1)],[k for k in m if ok(k,-1)]
# how far each side runs from the books, one entry a bet
def lean(ys,c=lambda r:True):
  B=collections.defaultdict(list);[B[r['g'],r['p'],r['mk'],r['l']].append(r) for y in ys for r in D_[y] if OVR(r) and c(r)];q=[(v[0]['g'],st.mean(a['f']-a['y'] for a in v)) for v in B.values()]
  if len(q)<60:return None
  G=collections.defaultdict(list);[G[g].append(a) for g,a in q];v=list(G.values());b=sorted((lambda z:sum(map(sum,z))/sum(map(len,z)))(rnd.choices(v,k=len(v))) for _ in range(300));return st.mean(a for _,a in q),b[8],b[-9],len(q)

PKL=lambda r:ni(r) and (not OVR(r) or r['mk']=='player_pass_yds') and r['x']<1.95

import numpy as np
rs=np.random.default_rng(11);ONE=('player_pass_yds',)
def days(y,z,mode):
  B=collections.defaultdict(list);GG=collections.defaultdict(set);o=collections.defaultdict(list);LG=[]
  for r in D_[y]:
    GG[r['d']].add(r['g'])
    if PKL(r):B[r['d'],r['b']].append((r['w'],r))
  for (d,b),q in B.items():
    if len(GG[d])<2:continue
    L=slip(q,z)
    if not L:continue
    sg=len({r['g'] for r in L})<z
    if mode=='diff' and sg:continue
    x=BP[z]*math.prod(r['x'] for r in L)/1.87**z*(.9 if sg else 1);o[d].append(x*all(r['y'] for r in L));LG+=L
  return {d:st.mean(v) for d,v in o.items()},LG,sum(map(len,o.values()))
def boot(v):
  v=np.array(v);m=rs.choice(v,(10000,len(v))).mean(1);return v.mean(),np.quantile(m,.025),np.quantile(m,.975),(m>1).mean(),v.std(ddof=1)


RCu=lambda r:not OVR(r) and kind(r) in('run','catch') and ni(r) and r['x']<1.95
import io as _io
# usual snaps before that game, and snaps in it
def snaps(r):
  g=GM.get((r['d'],r['t']))
  if not g:return None
  H=U_.get((g['s'],r['p']),{});a=[H[w]['sn'] for w in sorted(H) if w<g['w'] and H[w]['sn'] is not None][-4:];n=(H.get(g['w']) or {}).get('sn');return (n,st.mean(a)) if n is not None and len(a)>=2 and st.mean(a)>0 else None
U=collections.defaultdict(list)
for y in(2024,2025,2026):
  for r in D_[y]:
    if RCu(r) and r['w']>=.90:U[y,r['d'],r['g'],r['p'],r['mk'],r['l']].append(r)
def cell(rs):return dict(y=rs[0]['d'],hit=rs[0]['y'],need=st.mean(1.002/r['x'] for r in rs),said=st.mean(r['f'] for r in rs),g=rs[0]['g'],p=rs[0]['p'],F=rs[0]['F'],sn=snaps(rs[0]),t=rs[0]['t'],d=rs[0]['d'])
def ln(n,q,key=lambda r:r['d']):
  if len(q)<30:return print(f'LKX {n},{len(q)},few')
  ds=sorted({key(r) for r in q},key=str);ix={d:i for i,d in enumerate(ds)};S=np.zeros((len(ds),3))
  for r in q:S[ix[key(r)]]+=(r['hit'],r['need'],1)
  T=S[rs.integers(0,len(ds),(10000,len(ds)))].sum(1);g=(T[:,0]-T[:,1])/T[:,2]
  print(f"LKX {n},{len(q)},{100*st.mean(r['said'] for r in q):.1f},{100*st.mean(r['hit'] for r in q):.1f},{100*st.mean(r['need'] for r in q):.1f},{100*(st.mean(r['hit'] for r in q)-st.mean(r['need'] for r in q)):+.1f},{100*np.quantile(g,.025):+.1f},{100*np.quantile(g,.975):+.1f},{(g>0).mean():.3f}");return g.std()
print('LKX == A. is .97 a lucky cutoff? group,bets,said,hit,needed,over,low,high,p')
for a,b_ in((.90,.92),(.92,.94),(.94,.95),(.95,.96),(.96,.97),(.97,.98),(.98,1.0),(1.0,1.03),(1.03,2)):
  for ys in((2024,2025,2026),):ln(f'worth {a} to {b_}',[cell([r for r in v if a<=r['w']<b_]) for k,v in U.items() if any(a<=r['w']<b_ for r in v)])
for y in(2024,2025,2026):
  for a,b_ in((.90,.95),(.95,.97),(.97,2)):ln(f'{y} worth {a} to {b_}',[cell([r for r in v if a<=r['w']<b_]) for k,v in U.items() if k[0]==y and any(a<=r['w']<b_ for r in v)])
Q=[cell([r for r in v if r['w']>=.97]) for v in U.values() if any(r['w']>=.97 for r in v)]
print('LKX == B. do they win and lose together?')
for n,k in(('counted as separate bets',None),('by player',lambda r:(r['d'],r['p'])),('by game',lambda r:r['g']),('by day',lambda r:r['d'])):
  if k is None:
    j=iter(range(10**9));q=[dict(r,z=next(j)) for r in Q];print('LKX   swing of the result, points:',round(100*ln(n,q,lambda r:r['z']),2))
  else:print('LKX   swing of the result, points:',round(100*ln(n,Q,k),2))
res=lambda r:r['hit']-r['need'];pairs=collections.defaultdict(list)
BYG=collections.defaultdict(dict)
for r in Q:BYG[r['d']].setdefault((r['g'],r['p'],r['t']),[]).append(res(r))
sg=[];ov=[];tm_=[]
for d,m in BYG.items():
  it=[(k,st.mean(v)) for k,v in m.items()]
  for a in range(len(it)):
    for c in range(a):(sg if it[a][0][0]==it[c][0][0] else ov).append(it[a][1]*it[c][1]);
    for c in range(a):
      if it[a][0][2]==it[c][0][2]:tm_.append(it[a][1]*it[c][1])
v0=st.mean(x*x for m in BYG.values() for v in m.values() for x in[st.mean(v)]);print(f"LKX   link between two players: same team {st.mean(tm_)/v0:+.3f} ({len(tm_)}), same game {st.mean(sg)/v0:+.3f} ({len(sg)}), different games same day {st.mean(ov)/v0:+.3f} ({len(ov)})")
ln('windy 13+ outdoors',[r for r in Q if r['F'] and r['F']['wind']>=13 and r['F']['roof'] not in('dome','closed')]);ln('no wind',[r for r in Q if not(r['F'] and r['F']['wind']>=13 and r['F']['roof'] not in('dome','closed'))])
print('LKX == C. is it only players who got hurt or benched?')
K=[r for r in Q if r['sn']];ln('all with snaps known',K)
for n,c in(('normal game, 75%+ of usual snaps',lambda a:a>=.75),('some less, 50 to 75%',lambda a:.5<=a<.75),('left early or benched, under 50%',lambda a:a<.5)):ln(n,[r for r in K if c(r['sn'][0]/r['sn'][1])])
AL=[cell([r for r in v]) for v in U.values()];A2=[r for r in AL if r['sn']];print('LKX   share under half his usual snaps: these picks',round(100*st.mean(r['sn'][0]/r['sn'][1]<.5 for r in K),1),'all run and catch unders worth .90+',round(100*st.mean(r['sn'][0]/r['sn'][1]<.5 for r in A2),1))
vd=[r for r in K if not(r['sn'][0]/r['sn'][1]<.5)];ln('if every one of those were voided',vd);vq=[r for r in K if not(r['sn'][0]/r['sn'][1]<.25)];ln('if only under a quarter of snaps voided',vq)
print('LKX == D. payout cuts on the 3 leg slip (won, back at each cut)')
NEW=lambda r:RCu(r) and r['w']>=.97
def strict(q,z,same=False):
  L=[]
  for v,r in sorted(q,key=lambda a:-a[0]):
    if all((a['g']!=r['g'] or same) and a['p']!=r['p'] for a in L) and sum(a['mk']==r['mk'] for a in L)<2:L.append(r)
    if len(L)==z:return L
for nm,same in(('three different games',0),('one game only',1)):
  W=collections.defaultdict(list)
  for y in(2024,2025,2026):
    B=collections.defaultdict(list)
    for r in D_[y]:
      if NEW(r):B[(r['d'],r['b'],r['g'] if same else 0)].append((r['w'],r))
    for (d,b,g),q in B.items():
      L=strict(q,3,same)
      if L:x=6.5*math.prod(r['x'] for r in L)/1.87**3;W[(d,g)].append((all(r['y'] for r in L),x))
  v=[st.mean(a*x for a,x in q) for q in W.values()];m,a,b,p,sd=boot(v);print(f"LKX {nm}: {len(v)} days or games, won {100*st.mean(st.mean(a for a,_ in q) for q in W.values()):.1f}%, no cut {m:.2f} [{a:.2f} {b:.2f}], 10% cut {m*.9:.2f}, 22% {m*.78:.2f}, 28% {m*.72:.2f}, 36% {m*.64:.2f}, 42% {m*.58:.2f}")
