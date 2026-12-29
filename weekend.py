"""What the 3 to 5 leg slips did on the days the app saved, and what the new version would have picked at the same real prices (his ask, Dec 28, 2026, 9:54 PM). Totals only: no names, picks or prices of a pick. python weekend.py"""
import sys,os,io,json,csv,zipfile,subprocess,collections,math,re,unicodedata,random,statistics as st
import pandas as pd
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from common import unlock
subprocess.run(['git','fetch','-q','--depth','1','origin','history'],check=True)
z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(subprocess.run(['git','show','FETCH_HEAD:history.json'],check=True,capture_output=True).stdout))))
R0=[r for n in z.namelist() if n.startswith('log/lines-') for r in csv.DictReader(io.StringIO(z.read(n).decode())) if r['sport']=='nfl'];SL=json.loads(z.read('log/slips.json'))
NV='https://github.com/nflverse/nflverse-data/releases/download/';OVR=lambda r:r['s']=='o'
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

kind=lambda r:'run' if run_(r) else 'catch' if cat(r) else 'pass' if pas(r) else None
HP=[('u','run','SITUATION behind by 3 to 6.5'),('u','run','USAGE work says 15%+ under'),('u','run','USAGE snaps down 8 points'),('u','catch','USAGE snaps down 8 points'),('u','catch','USAGE snaps under 50'),('o','pass','SITUATION behind by 3 to 6.5'),('o','pass','SITUATION total 41 or less'),('o','pass','USAGE work says about the line')]
HM_=[('o','run','USAGE work says 15%+ under'),('o','run','SITUATION favored by 7+'),('o','catch','USAGE snaps down 8 points'),('o','catch','SITUATION behind by 7+'),('o','catch','SITUATION his team under 19'),('o','run','SITUATION behind by 3 to 6.5'),('u','pass','SITUATION behind by 3 to 6.5')]

def cnt(r,L):
  k=kind(r);return sum(1 for sd,g,n in L if sd==r['s'] and g==k and FT[n](r))
F=lambda v:float(v or 0);miss=0;Z=[]
AB={'LAR':'LA','JAC':'JAX','WSH':'WAS'}
for r in R0:
  if '@' in r['market'] or not r['line'] or not r['fair'] or F(r['books'])<3 or r['res'] in('','void') or not kind(dict(mk=r['market'])) :continue
  for s,c in(('o','om'),('u','um')):
    if not r[c]:continue
    f=F(r['fair']) if s=='o' else 1-F(r['fair']);q=dict(d=r['date'],g=r['game'],p=r['pid'],t=AB.get(r['team'],r['team']),mk=r['market'],l=F(r['line']),s=s,f=f,x=1.87*F(r[c]),y=int((F(r['res'])>F(r['line']))==(s=='o')),push=F(r['res'])==F(r['line']),tp=bool(r['tp']),ru=r['market'] in('player_rush_yds','player_rush_attempts','player_rush_longest') and F(r['rank'])>=25,cu=r['cu'])
    q['w']=f*q['x']/1.87/.5373;q['F']=feat(q)
    if q['F'] is None:miss+=1;continue
    q['A']=cnt(q,HP)-2*cnt(q,HM_);Z.append(q)
print('LK sides',len(Z),'no game',miss,'snaps found',sum(q['F'].get('sn') is not None for q in Z))
ni=lambda r:not(r['mk']=='player_receptions' and r['l']<=.5)
PK=lambda r:ni(r) and (not OVR(r) or r['mk']=='player_pass_yds') and r['x']<1.95
OO=lambda r:ni(r) and OVR(r) and not r['tp'] and not r['ru'] and not r['cu'] and r['x']<1.95
def pay(L):return PF[len(L)]*math.prod(r['x'] for r in L)
def dol(L):return (5*pay(L) if all(r['y'] for r in L) else 0)
T=collections.defaultdict(lambda:[0,0,0,0])
for d in('2026-12-26','2026-12-27'):
  B=[r for r in Z if r['d']==d];print(f"LK {d} games {len({r['g'] for r in B})} unders worth .95+",(lambda q:f"{sum(r['y'] for r in q)} of {len(q)}")([r for r in B if not OVR(r) and r['w']>=.95]),'overs',(lambda q:f"{sum(r['y'] for r in q)} of {len(q)}")([r for r in B if OVR(r) and r['w']>=.95]))
  for n,c in(('unders with a reason',lambda r:not OVR(r) and r['A']>0),('overs with a reason',lambda r:OVR(r) and r['A']>0),('overs to skip',lambda r:OVR(r) and r['A']<0)):
    q=[r for r in B if c(r) and r['w']>=.93];print('LK  ',n,sum(r['y'] for r in q),'of',len(q))
  for z_ in(3,4,5):
    for ov in(0,1):
      o=[s for s in SL if s['sport']=='nfl' and s['date']==d and (s['size']==z_ and not ov or s['size']==300+z_ and ov and s.get('ov') and s['k']==0)]
      for s in o[:1]:print(f"LK OLD {d} {z_} {'overs only' if ov else 'main'}: {s['res'] or 'open'} {sum(l.get('r')=='won' for l in s['legs'])} of {z_}, shown {s['pay']}");T['old',ov][0]+=1;T['old',ov][1]+=s['res']=='won';T['old',ov][2]+=5*s['pay']*(s['res']=='won');T['old',ov][3]+=sum(l.get('r')=='won' for l in s['legs'])
    for nm,ov,c,sc in(('new',0,PK,lambda r:r['w']+.04*r['A']),('picky, no reasons',0,PK,lambda r:r['w']),('new',1,OO,lambda r:r['w']+.04*r['A'])):
      L=slip([(sc(r),r) for r in B if c(r)],z_)
      if not L:print(f'LK {nm} {d} {z_} ov{ov} none');continue
      print(f"LK {nm.upper()} {d} {z_} {'overs only' if ov else 'main'}: {sum(r['y'] for r in L)} of {z_}, unders {sum(not OVR(r) for r in L)}, with a reason {sum(r['A']>0 for r in L)}, games {len({r['g'] for r in L})}, pays {pay(L):.2f}, back on $5 {dol(L):.2f}");t=T[nm,ov];t[0]+=1;t[1]+=all(r['y'] for r in L);t[2]+=dol(L);t[3]+=sum(r['y'] for r in L)
for k,v in T.items():print('LK TOTAL',k,'slips',v[0],'won',v[1],'bet',5*v[0],'back',round(v[2],2),'legs',v[3])
A_=collections.Counter()
for s in SL:
  if s['sport']=='nfl' and s['date'] in('2026-12-26','2026-12-27'):A_[s['size'],s['res']]+=1
print('LK EVERY GRADED SLIP',sorted(A_.items(),key=str))
