"""Underdog shows two prices on one pick: the x a slip pays (payout_multiplier) and its own price (the American number, close to the player's page). Dec 27, 2026: Gray over 1.5 catches paid 1.87x in a slip while his page said 1.74x. When the slip pays more than Underdog's own price says, is it a good pick? Also redoes our slips with the x a slip really pays. One month, prints totals only."""
import os,sys,textwrap
HERE=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE+'/check.py').read();exec(SRC.split("if PART=='season':")[0]);PART='month'
exec(textwrap.dedent(SRC.split("\nelse:\n")[1].split("  print('CHECK month")[0]));BQ={(r['g'],r['p'],r['mk'],r['s'],r['l']):r for r in Q}
# PropLine drops the slip price once a game ends, so it is rebuilt from Underdog's own price: flat 1x while its own chance is within 2.25 points of 50, else the map in udmap.json (today's board, 1,882 lines: 94% exact, 99% within 3%)
UM={s_:sorted((ip(int(k)),v) for k,v in m.items()) for s_,m in json.load(open(HERE+'/udmap.json')).items()}
def slipx(o,u):
  q=ip(o)/(ip(o)+ip(u))
  if abs(q-.5)<=.0225:return 1,1
  return tuple(min(UM[s_],key=lambda z:abs(z[0]-ip(p)))[1] for s_,p in(('o',o),('u',u)))
Z=[];have=miss=off=0
for x in X:
  mk=x['mk']
  if 'sacks' in mk or '1st_td' in mk:continue
  s=x['seg'][-1];l=s[1];m=slipx(s[4],s[5]) if s[4] and s[5] and 'td' not in mk else None
  if not m:miss+=1;continue
  have+=1
  if x['a']==l:continue
  o,u=s[4],s[5];two_=o is not None and u is not None
  for sd,i in(('o',0),('u',1)):
    pr=(o,u)[i];mu_=m[i]
    if pr is None or not mu_ or not .3<mu_<6:continue
    a,b=ip(pr),ip((o,u)[1-i]) if two_ else None;own=a/(a+b) if two_ else a*.93;L=x['L'];q=BQ.get((x['g'],x['p'],mk,sd,l))
    Z.append(dict(g=x['g'],b='underdog',p=x['p'],mk=mk,d=x['d'],s=sd,dec=1.87*mu_,page=dec(pr),own=own,f=own,bk=q['f'] if q else None,n=q['n'] if q else 0,y=int((x['a']>l)==(sd=='o')),l=l,m=mu_,hh=sum(z>l for z in L)/len(L) if len(L)>=5 else None,pos=x['pos'],t=PLAY['nfl',x['p']][x['d']][3],rk=x['rk'],ru=mk in RU and bool(x['rk']) and x['rk']>=25,two=two_,cu=False))
dd=sorted({(r['d'],r['g']) for r in Z});MID=dd[len(dd)//2][0]
for r in Z:prep(r);r['cu']=r['cold'] and any(z>r['l'] for z in [v for v in []]) ;r['w']=r['own']*r['dec'];r['bw']=r['bk']*r['dec'] if r['bk'] else None
for r in Z:
  q=BQ.get((r['g'],r['p'],r['mk'],r['s'],r['l']));r['cu']=bool(q and q['cu'])
T2=[r for r in Z if r['two']]
print('TWOPRICE lines with both prices',have,'without',miss,'sides',len(Z),'games',len({r['g'] for r in Z}),'days',len({r['d'] for r in Z}),'split at',MID)
one=[r for r in Z if abs(r['m']-1)<.001 and r['two']];print('sides at a flat 1x',len(one),'| slip x against its own price, middle and spread',[round(v,3) for v in (lambda q:(q[len(q)//10],q[len(q)//2],q[9*len(q)//10]))(sorted(r['dec']/r['page'] for r in Z))])
B_=((0,.88),(.88,.91),(.91,.93),(.93,.95),(.95,.97),(.97,.99),(.99,1.02),(1.02,9))
def block(n,q,key_='w'):
  print(f'\nTWOPRICE {n}')
  for a,b in B_:legs(f'worth {a} to {b}',[r for r in q if r[key_] is not None and a<=r[key_]<b])
T2=[r for r in Z if r['two']]
# against what the app really saved at the time
import zipfile,io,csv
from common import unlock
if os.path.exists('history/history.json'):
  z_=zipfile.ZipFile(io.BytesIO(unlock(json.load(open('history/history.json')))));R0=[r for n in z_.namelist() if 'lines-' in n for r in csv.DictReader(io.StringIO(z_.read(n).decode()))];zz={(r['d'],r['p'],r['mk'],r['l'],r['s']):r['m'] for r in Z};e=[]
  for r in R0:
    if r['sport']!='nfl' or not r['line']:continue
    for s_,c in(('o','om'),('u','um')):
      m_=zz.get((r['date'],r['pid'],r['market'],float(r['line']),s_))
      if m_ and r[c]:e.append(m_/float(r[c])-1)
  if e:print('CHECK rebuilt against saved slip prices',len(e),'exact',round(100*sum(abs(a)<.004 for a in e)/len(e)),'% within 3%',round(100*sum(abs(a)<.031 for a in e)/len(e)),'% average off',round(100*st.mean(e),2),'%')
FL=[r for r in T2 if r['m']==1];OK_=[r for r in FL if r['own']>.5];print('\nTWOPRICE THE FLAT ZONE, slip pays 1.87x both ways')
for a,b in((.477,.49),(.49,.499),(.499,.501),(.501,.51),(.51,.516),(.516,.523)):legs(f'its own chance {a} to {b}',[r for r in FL if a<=r['own']<b])
for a,b in((.501,.51),(.51,.516),(.516,.523)):
  for sd,n_ in(('o','over'),('u','under')):legs(f'  {n_}, {a} to {b}',[r for r in FL if a<=r['own']<b and r['s']==sd])
legs('  full game, .51+',[r for r in FL if r['own']>=.51 and not r['ea']]);legs('  1st quarter or half, .51+',[r for r in FL if r['own']>=.51 and r['ea']])
for n_,c in(('books agree, .52+',lambda r:r['bk'] and r['bk']>=.52),('books .50 to .52',lambda r:r['bk'] and .5<=r['bk']<.52),('books under .50',lambda r:r['bk'] and r['bk']<.5),('no 3 books',lambda r:not r['bk'])):legs(f'  .51+ and {n_}',[r for r in FL if r['own']>=.51 and c(r)])
print('\nTWOPRICE OUTSIDE IT')
for a,b in((.1,.36),(.36,.425),(.425,.477),(.523,.58),(.58,.66),(.66,.9)):
  for sd,n_ in(('o','over'),('u','under')):legs(f'its own chance {a} to {b}, {n_}',[r for r in T2 if a<=r['own']<b and r['s']==sd])
print('\nWORTH here = the chance Underdog itself gives it, times what a slip pays');block('every side, every line',T2);block('overs',[r for r in T2 if OV(r)]);block('unders',[r for r in T2 if not OV(r)]);block('full game overs',[r for r in T2 if OV(r) and not r['ea']]);block('1st quarter and half overs',[r for r in T2 if OV(r) and r['ea']]);block('flat 1x only, by its own chance',one)
K3=[r for r in T2 if r['n']>=3 and not r['ea']];block('SPORTSBOOK worth with the x a slip really pays, overs, 3+ books',[r for r in K3 if OV(r)],'bw')
print('\nTWOPRICE BOTH TOGETHER, 3+ books, full game')
for nm,c in(('overs under 1.95x',lambda r:OV(r) and r['dec']<=1.951),('any side',lambda r:True)):
  print(' ',nm)
  for n,f_ in(('books .95+ and Underdog .95+',lambda r:r['bw']>=.95 and r['w']>=.95),('books .95+ and Underdog .97+',lambda r:r['bw']>=.95 and r['w']>=.97),('books .97+ and Underdog .97+',lambda r:r['bw']>=.97 and r['w']>=.97),('books .95+, Underdog under .93',lambda r:r['bw']>=.95 and r['w']<.93),('books under .93, Underdog .97+',lambda r:r['bw']<.93 and r['w']>=.97),('books .95+ alone',lambda r:r['bw']>=.95),('Underdog .97+ alone',lambda r:r['w']>=.97)):legs(n,[r for r in K3 if c(r) and f_(r)])
print('\nTWOPRICE BY BET, Underdog worth .97+')
for m in sorted({r['mk'] for r in T2}):
  for sd in 'ou':
    q=[r for r in T2 if r['mk']==m and r['s']==sd and r['w']>=.97]
    if len(q)>=30:legs(f"  {T(m.partition('@')[0])}{m[len(m.partition('@')[0]):]} {'over' if sd=='o' else 'under'}",q)
# who is closer to the truth
import math as M_
q=[r for r in K3 if OV(r)];ll=lambda k:-st.mean(M_.log(r[k]) if r['y'] else M_.log(1-r[k]) for r in q);[r.update(mx=(r['bk']+r['own'])/2) for r in q];print(f"\nTWOPRICE closer to the truth on {len(q)} overs (lower is better): sportsbooks {ll('bk'):.4f} Underdog's own price {ll('own'):.4f} half and half {ll('mx'):.4f}")
# the slips, paid what a slip really pays
NM=('now, real slip prices','+ half of Underdog lean','+ all of Underdog lean','average of both chances','only if Underdog .95+ too','only if Underdog .97+ too','Underdog worth only, any side','Underdog worth only, overs')
def mk2(q,z,k):
  q=[dict(r,f=r['bk']) for r in q if (r['n']>=3 or k>=6 and r['two']) and not r['ea'] and 'td' not in r['mk'] and 'interc' not in r['mk']] if k<6 else [dict(r) for r in q if r['two'] and not r['ea'] and 'td' not in r['mk']]
  for r in q:
    if k<6:r['raw']=(r['bk']+r['own'])/2*r['dec'] if k==3 else r['bk']*r['dec']+(0,.5,1)[k if k<3 else 0]*(r['w']-.94)
    r['hi']=OV(r) and r['dec']>1.951
  if k==4:q=[r for r in q if r['w']>=.95]
  if k==5:q=[r for r in q if r['w']>=.97]
  if k>=6:return shuf(sorted([dict(r,v=r['w']) for r in q if (OV(r) or k==6) and r['dec']<=1.951],key=lambda r:-r['v']),z)
  return shuffled(q,z,5)
D=collections.defaultdict(list);[D[r['d'],r['b']].append(r) for r in T2]
for z in(2,3,4,5):
  if z==2:continue
  table('TWOPRICE SLIPS, best and shuffles',mk2,z,range(8),names=NM)
