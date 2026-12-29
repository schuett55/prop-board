"""Fair test: rules, bias and reasons set on 2024 and 2025 only, then 2026 graded once (his ask with an outside idea, Dec 28, 2026, 11 PM). Totals only. python walk.py"""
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
GP,GM_=found(TR);print('LK REASONS found on 2024+2025:',GP,'| avoid',GM_)
t26=tab((2026,));print('LK REASONS the same ones on 2026, points over the books:',[(k,round(100*t26[k][0],1),t26[k][2]) for k in GP if k in t26],'| avoid',[(k,round(100*t26[k][0],1),t26[k][2]) for k in GM_ if k in t26])
for v in D_.values():
  for r in v:r['R']=cnt(r,GP)-2*cnt(r,GM_) if r['F'] is not None else 0;r['H']=cnt(r,HP)-2*cnt(r,HM_) if r['F'] is not None else 0
# how far each side runs from the books, one entry a bet
def lean(ys,c=lambda r:True):
  B=collections.defaultdict(list);[B[r['g'],r['p'],r['mk'],r['l']].append(r) for y in ys for r in D_[y] if OVR(r) and c(r)];q=[(v[0]['g'],st.mean(a['f']-a['y'] for a in v)) for v in B.values()]
  if len(q)<60:return None
  G=collections.defaultdict(list);[G[g].append(a) for g,a in q];v=list(G.values());b=sorted((lambda z:sum(map(sum,z))/sum(map(len,z)))(rnd.choices(v,k=len(v))) for _ in range(300));return st.mean(a for _,a in q),b[8],b[-9],len(q)
for y in((2024,),(2025,),TR,(2026,),('UD',)):print('LK LEAN overs under the books by',y,[round(100*a,2) for a in lean(y)[:3]],lean(y)[3])
KM_={}
for m in sorted({r['mk'] for y in TR for r in D_[y]}):
  a,b=lean(TR,lambda r:r['mk']==m),lean((2026,),lambda r:r['mk']==m)
  if a:KM_[m]=a[0]*a[3]/(a[3]+400)+lean(TR)[0]*400/(a[3]+400);print(f"LK LEAN {m[7:]:20} 2024+2025 {100*a[0]:+.1f} ({a[3]}) used {100*KM_[m]:+.1f} | 2026 "+(f"{100*b[0]:+.1f} [{100*b[1]:+.1f} {100*b[2]:+.1f}] ({b[3]})" if b else 'few'))
def run(ys,c,sc,z,floor=None):
  days=[];slips_=set();T=0;per=[]
  for y in ys:
    B=collections.defaultdict(list);GG=collections.defaultdict(set);BB=collections.defaultdict(set)
    for r in D_[y]:
      GG[r['d']].add(r['g']);BB[r['d']].add(r['b'])
      if c(r):
        v=sc(r)
        if floor is None or v>=floor:B[r['d'],r['b']].append((v,r))
    for d in GG:
      if len(GG[d])<2:continue
      T+=len(BB[d]);o=[]
      for b in BB[d]:
        L=slip(B[d,b],z) if B.get((d,b)) else None
        if L:
          x=(.9 if len({r['g'] for r in L})<z else 1)*BP[z]*math.prod(r['x'] for r in L)/1.87**z;w=int(all(r['y'] for r in L));o.append((w,w*x,x,sum(r['y'] for r in L)/z,sum(not OVR(r) for r in L)/z));slips_.add((d,)+tuple(sorted((r['p'],r['mk'],r['s'],r['l'],w) for r in L)))
      if o:days.append(tuple(st.mean(a[i] for a in o) for i in range(5)));per+=[a[1]-1 for a in o]
  if len(days)<5:return None
  m=[a[1] for a in days];bs=sorted(st.mean(rnd.choices(m,k=len(m))) for _ in range(1000))
  return dict(days=len(days),n=len(per),un=len(slips_),uw=sum(s[1][4] for s in slips_),win=st.mean(a[0] for a in days),back=st.mean(m),pays=st.mean(a[2] for a in days),leg=st.mean(a[3] for a in days),und=st.mean(a[4] for a in days),lo=bs[25],hi=bs[-26],sh=(st.mean(per))/(st.pstdev(per) or 9),lose=sum(b<1 for b in bs)/1000,share=len(per)/max(1,T))
def show(n,q):
  if not q:return print('LK',n,'too few')
  print(f"LK {n:58} days {q['days']} slips {q['n']} (different {q['un']}, won {q['uw']}) | won {100*q['win']:.1f}% legs {100*q['leg']:.1f} unders {100*q['und']:.0f}% pays {q['pays']:.1f}x | back {q['back']:.2f} [{q['lo']:.2f} {q['hi']:.2f}] chance it really loses {100*q['lose']:.0f}% | per slip strength {q['sh']:+.3f} | books with one {100*q['share']:.0f}%")
adj=lambda b:(lambda r:(r['f']+(-b if OVR(r) else b))*r['x']/1.87/.5373)
adjk=lambda r:(r['f']+(-1 if OVR(r) else 1)*KM_.get(r['mk'],.02))*r['x']/1.87/.5373
POOL={'all sides':base,'all unders only':lambda r:not OVR(r),'full unders + pass yards overs':lambda r:ni(r) and (not OVR(r) or r['mk']=='player_pass_yds') and r['x']<1.95}
as_now=lambda r:base(r) and (OVR(r) or r['ru'] or r['cu'])
print('LK == STEP 1, choose on 2024+2025 only')
BEST={}
for z in(3,4,5):
  R_=[]
  for pn,c in POOL.items():
    for b in(0,.01,.015,.02,.025,.03):
      for fl in(None,1.0):
        q=run(TR,c,adj(b),z,fl)
        if q:
          R_.append((q['back'],pn,b,fl,q))
          if fl is None or b==.02:print(f"LK TRAIN {z} {pn}, bias {b}, floor {fl}: back {q['back']:.2f} [{q['lo']:.2f} {q['hi']:.2f}] days {q['days']} books with one {100*q['share']:.0f}%")
  ok=[r for r in R_ if r[4]['share']>=.5];BEST[z]=max(ok,key=lambda r:r[0]);print('LK CHOSEN',z,BEST[z][1:4],round(BEST[z][0],2))
print('LK == STEP 2, 2026 once, nothing changed')
AR=[]
for z in(3,4,5):
  _,pn,b,fl,_=BEST[z];V=[('as now',as_now,lambda r:r['w']+nud(r),None),(f'CHOSEN {pn} bias {b} floor {fl}',POOL[pn],adj(b),fl)]
  for b in(0,.015,.02,.025):V.append((f'all sides, bias {b}',base,adj(b),None))
  V+=[('all sides, bias .02, floor 1.00',base,adj(.02),1.0),('all sides, bias by bet type',base,adjk,None),('all unders only',POOL['all unders only'],adj(0),None),('full unders + pass yards overs (ours)',POOL['full unders + pass yards overs'],adj(0),None),('ours, bias .02',POOL['full unders + pass yards overs'],adj(.02),None),('ours, bias by bet type',POOL['full unders + pass yards overs'],adjk,None),('ours + reasons FROM 2024+2025',POOL['full unders + pass yards overs'],lambda r:r['w']+.04*r['R'],None),('ours + reasons, first list (peeked)',POOL['full unders + pass yards overs'],lambda r:r['w']+.04*r['H'],None)]
  for n,c,sc,fl in V:
    show(f'2026 {z} legs, {n}',run((2026,),c,sc,z,fl));q=run(('UD',),c,sc,z,fl);print(f"LK     UNDERDOG'S OWN MONTH: "+(f"days {q['days']} won {q['uw']} back {q['back']:.2f}" if q else 'too few'))
print('LK == STEP 3, every season held out in turn (rules from the other two)')
for z in(3,4,5):
  for ho in(2024,2025,2026):
    ys=[y for y in(2024,2025,2026) if y!=ho];o=max((q['back'],pn,b) for pn,c in POOL.items() for b in(0,.01,.015,.02,.025,.03) for q in[run(ys,c,adj(b),z)] if q);q=run((ho,),POOL[o[1]],adj(o[2]),z);p,m=found(ys);sv={}
    for r in D_[ho]:r['R2']=cnt(r,p)-2*cnt(r,m) if r['F'] is not None else 0
    q2=run((ho,),POOL['full unders + pass yards overs'],lambda r:r['w']+.04*r['R2'],z);q0=run((ho,),as_now,lambda r:r['w']+nud(r),z);q3=run((ho,),POOL['full unders + pass yards overs'],adj(0),z)
    print(f"LK HELD OUT {ho} {z} legs: picked {o[1]}, bias {o[2]}, back {q['back']:.2f} (days {q['days']}, won {100*q['win']:.0f}%) | ours {q3['back']:.2f} | ours + reasons from the others {q2['back']:.2f} | as now {q0['back']:.2f}")
print('LK == LEGS, the 5 best a day, 2026 (many more bets than slips)')
def top(ys,c,sc,k=5):
  A=[]
  for y in ys:
    B=collections.defaultdict(list);[B[r['d'],r['b']].append(r) for r in D_[y] if c(r)];P=collections.defaultdict(lambda:collections.defaultdict(list))
    for (d,b),v in B.items():
      u=set()
      for r in sorted(v,key=lambda r:-sc(r)):
        if r['p'] in u:continue
        u.add(r['p']);P[d][r['p'],r['mk'],r['s']].append(r)
        if len(u)==k:break
    for d,x in P.items():A.append([(r['y'],r['x'],r['f']) for v in x.values() for r in v])
  f=[r for a in A for r in a];bs=sorted((lambda z:sum(r[0]*r[1] for a in z for r in a)/sum(map(len,z)))(rnd.choices(A,k=len(A))) for _ in range(500));return len(f),100*st.mean(r[0] for r in f),100*st.mean(1/(r[1]*.9979) for r in f),st.mean(r[0]*r[1] for r in f),bs[12],bs[-13]
for n,c,sc in(('as now',as_now,lambda r:r['w']+nud(r)),('all sides, bias .02',base,adj(.02)),('all unders only',POOL['all unders only'],adj(0)),('ours',POOL['full unders + pass yards overs'],adj(0)),('ours + reasons from 2024+2025',POOL['full unders + pass yards overs'],lambda r:r['w']+.04*r['R'])):
  for y in((2024,),(2025,),(2026,),('UD',)):print('LK TOP5',n,y,'picks %d hit %.1f needed %.1f back %.2f [%.2f %.2f]'%top(y,c,sc))
