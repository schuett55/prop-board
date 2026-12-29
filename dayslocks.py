"""What Locks would have done on the days the app saved, on Underdog's last price before kickoff (his ask, Dec 28, 2026: "What would have Sunday done?"). Totals only: no names, picks or prices. python dayslocks.py"""
import sys,os,io,json,csv,zipfile,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import unlock
subprocess.run(['git','fetch','-q','--depth','1','origin','history'],check=True)
z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(subprocess.run(['git','show','FETCH_HEAD:history.json'],check=True,capture_output=True).stdout))))
R=[r for n in z.namelist() if n.startswith('log/lines-') for r in csv.DictReader(io.StringIO(z.read(n).decode())) if r['sport']=='nfl']
MK={'player_pass_yds','player_pass_attempts','player_pass_completions','player_longest_completion','player_rush_yds','player_rush_attempts','player_rush_longest','player_reception_yds','player_reception_longest','player_rush_reception_yds','player_pass_tds','player_kicking_points','player_field_goals_made'}
RU=lambda r:'rush' in r['market'] and 'reception' not in r['market']
F=lambda v:float(v or 0)
def cand(day):
  o=[]
  for r in R:
    if r['date']!=day or r['market'] not in MK or not r['line'] or not r['um'] or F(r['books'])<3 or r['res'] in('','void'):continue
    u=1-F(r['fair'])
    if u<.56 or u*F(r['um'])/.5373<.93 or F(r['res'])==F(r['line']):continue
    o.append(dict(g=r['game'],p=r['player'],m=r['market'],u=u,um=F(r['um']),y=F(r['res'])<F(r['line']),ru=RU(r),pl=r['player']))
  return o
def pair(C,k):
  K=sorted(C,key=k);b=next((r for r in K if r['g']!=K[0]['g']),None) if K else None
  return [K[0],b] if b else None
ord_={'as built':lambda r:(-r['u'],-r['um'],r['p'],r['m']),'rushing first':lambda r:(not r['ru'],-r['u'],-r['um'],r['p'],r['m'])}
T={n:[0,0,0.,0] for n in(*ord_,'rushing only')}
for day in sorted({r['date'] for r in R}):
  C=cand(day);gs=len({r['game'] for r in R if r['date']==day});open_=sum(r['date']==day and r['res']=='' for r in R)
  if gs<2:continue
  s=f"LK {day} games {gs} open {open_} fit {len(C)} hit {sum(r['y'] for r in C)} | rushing {sum(r['ru'] for r in C)} hit {sum(r['y'] for r in C if r['ru'])} | games with one {len({r['g'] for r in C})}"
  for n in T:
    L=pair([r for r in C if r['ru']] if n=='rushing only' else C,ord_.get(n,ord_['as built']))
    if L:
      w=sum(r['y'] for r in L);T[n][0]+=1;T[n][1]+=w==2;T[n][2]+=(w==2)*3.5*L[0]['um']*L[1]['um'];T[n][3]+=w;s+=f" | {n}: {w} of 2, {sum(r['ru'] for r in L)} rushing"
    else:s+=f" | {n}: none"
  print(s)
for n,(a,b,c,d) in T.items():print('LK TOTAL',n,'days',a,'both hit',b,'picks hit',d,'of',2*a,'back per $1',round(c/a,2) if a else '-')

import collections
D=[r for r in R if r['date']=='2026-12-27'];print('LK rows',len(D),'full-game kinds',sum(r['market'] in MK for r in D),'with an under price',sum(r['market'] in MK and bool(r['um']) for r in D),'3+ books',sum(r['market'] in MK and bool(r['um']) and F(r['books'])>=3 for r in D),'void or open',sum(r['market'] in MK and r['res'] in('','void') for r in D))
A=[(1-F(r['fair']),(1-F(r['fair']))*F(r['um'])/.5373,F(r['res'])<F(r['line']),F(r['um']),r) for r in D if r['market'] in MK and r['um'] and F(r['books'])>=3 and r['res'] not in('','void')]
for lo in(.5,.52,.53,.54,.55,.56,.58):
  q=[a for a in A if a[0]>=lo];print('LK chance',lo,'n',len(q),'hit',sum(a[2] for a in q),'| worth .93+',sum(a[1]>=.93 for a in q),'hit',sum(a[2] for a in q if a[1]>=.93),'| worth .90+',sum(a[1]>=.9 for a in q),'| avg worth',round(sum(a[1] for a in q)/len(q),3) if q else '-','rushing',sum(RU(a[4]) for a in q))
print('LK under price spread',collections.Counter(round(a[3],1) for a in A))
