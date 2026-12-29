"""Same-game pairs and slips, football. python sg_nfl.py"""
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

import pandas as pd,lastyear as LY
from sg_core import *
FIT=[('player_pass_yds',{'QB'},'player_reception_yds',{'WR','TE'},1,.22),('player_pass_yds',{'QB'},'player_reception_yds',{'WR','TE'},3,.18),('player_pass_completions',{'QB'},'player_receptions',{'WR','TE'},1,.21),('player_pass_yds',{'QB'},'player_receptions',{'RB'},9,.08),('player_pass_yds',{'QB'},'player_rush_yds',{'RB'},1,-.08)]
U=[]
for y in(2024,2025,2026):
  o={}
  for r in pickle.load(open(f'/tmp/q{y}.pkl','rb'))[0]:
    if r['s']!='o' or '@' in r['mk'] or r['n']<3 or 'anytime' in r['mk'] or '1st_td' in r['mk']:continue
    k=(r['d'],r['g'],r['p'],r['mk'])
    if k not in o or abs(r['f']-.5)<abs(o[k]['f']-.5):o[k]=dict(yr=y,d=r['d'],g=(r['d'],r['g']),t=r['t'],p=r['p'],mk=r['mk'],pos=r['pos'],l=r['l'],f=r['f'],y=int(r['y']))
  U+=o.values()
print('SG NFL bets',len(U),'games',len({r['g'] for r in U}),'teams known',sum(bool(r['t']) for r in U),'kinds',len({r['mk'] for r in U}));center(U)
BY=collections.defaultdict(lambda:collections.defaultdict(dict));[BY[r['g'],r['t']][r['mk']].setdefault(r['p'],r) for r in U]
LINK={}
def fit(M):
  for n,(a,pa,b,pb,top,k) in enumerate(FIT):
    X=sorted((r for r in M.get(a,{}).values() if r['pos'] in pa),key=lambda r:-r['l'])[:1];Z=sorted((r for r in M.get(b,{}).values() if r['pos'] in pb),key=lambda r:-r['l'])[:top]
    if n==1:Z=Z[1:]
    for x in X:
      for z in Z:
        if x['p']!=z['p']:yield n,x,z,k
P=collections.defaultdict(list)
for M in BY.values():
  for n,x,z,k in fit(M):P[n].append((x,z));LINK[id(x),id(z)]=LINK[id(z),id(x)]=k
for n,(a,pa,b,pb,top,k) in enumerate(FIT):pairline(f"1 NFL {a[7:]} {'/'.join(pa)} + own {b[7:]} {'/'.join(sorted(pb))}{' top' if top==1 else ' 2nd, 3rd' if n==1 else ''}",P[n],k)
print('SG 1 NFL the two kicker pairs: no kicking lines in the season files')
FAM={}
for m in {r['mk'] for r in U}:FAM[m]='passing' if 'pass' in m or 'completion' in m else 'rushing' if m in('player_rush_yds','player_rush_attempts','player_rush_longest') else 'catching' if m in('player_receptions','player_reception_yds','player_reception_longest') else None
fam(U,FAM,'NFL')
# a spread or total with a player from that game: about 50% each at the closing number
g=LY.games();GI={}
for r in g.itertuples():
  if r.spread_line==r.spread_line:
    m=r.home_score-r.away_score;t=r.home_score+r.away_score
    for tm,s in((r.home_team,1),(r.away_team,-1)):GI[r.gameday,tm]=(None if t==r.total_line else int(t>r.total_line),None if m==r.spread_line else int((m-r.spread_line)*s>0),r.season)
C=collections.defaultdict(list)
for r in U:
  v=GI.get((r['d'],r['t']))
  if not v or not FAM.get(r['mk']):continue
  for i,n in((0,'game total over'),(1,'his team covers')):
    if v[i] is not None:C[n,FAM[r['mk']]].append((dict(yr=r['yr'],g=r['g'],f=.5,y=v[i],m=0),r))
for k,v in sorted(C.items()):pairline(f'2 NFL {k[0]} + his {k[1]} over',v)
PASSM={'player_pass_yds','player_pass_attempts','player_pass_completions','player_pass_tds','player_longest_completion','player_pass_interceptions'};CATM={'player_reception_yds','player_receptions','player_reception_longest'}
tied=lambda a,b:a['t']==b['t'] and a['g']==b['g'] and (a['mk'] in PASSM and b['mk'] in CATM or b['mk'] in PASSM and a['mk'] in CATM)
for ov in(1,0):slips(U,'NFL',tied,lambda x,y:LINK.get((id(x),id(y)),0),ov)
