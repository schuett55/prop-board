"""Underdog shows two prices on one pick: the x a slip pays (payout_multiplier) and its own price (the American number, close to the player's page). Dec 27, 2026: Gray over 1.5 catches paid 1.87x in a slip while his page said 1.74x. When the slip pays more than Underdog's own price says, is it a good pick? Also redoes our slips with the x a slip really pays. One month, prints totals only."""
import os,sys,textwrap
HERE=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE+'/check.py').read();exec(SRC.split("if PART=='season':")[0]);PART='month'
exec(textwrap.dedent(SRC.split("\nelse:\n")[1].split("  print('CHECK month")[0]));BQ={(r['g'],r['p'],r['mk'],r['s'],r['l']):r for r in Q}
ML={}
for gid,g in S['g'].items():
  for b,mk,p,pt,o,u in g['r']:
    if b=='underdog':ML[gid,key(p),mk,pt]=(o,u)
Z=[];have=miss=off=0
for x in X:
  mk=x['mk']
  if 'sacks' in mk or '1st_td' in mk:continue
  s=x['seg'][-1];l=s[1];m=ML.get((x['g'],NAMEK[x['g']].get(x['p']),mk,l))
  if not m:miss+=1;continue
  have+=1
  if x['a']==l:continue
  o,u=s[4],s[5];two_=o is not None and u is not None
  for sd,i in(('o',0),('u',1)):
    pr=(o,u)[i];mu_=m[i]
    if pr is None or not mu_ or not .3<mu_<6:continue
    a,b=ip(pr),ip((o,u)[1-i]) if two_ else None;own=a/(a+b) if two_ else a*.93;L=x['L'];q=BQ.get((x['g'],x['p'],mk,sd,l))
    Z.append(dict(g=x['g'],b='underdog',p=x['p'],mk=mk,d=x['d'],s=sd,dec=1.87*mu_,page=dec(pr),own=own,f=own,bk=q['f'] if q else None,n=q['n'] if q else 0,y=int((x['a']>l)==(sd=='o')),l=l,m=mu_,hh=sum(z>l for z in L)/len(L) if len(L)>=5 else None,pos=x['pos'],t=PLAY['nfl',x['p']][x['d']][3],rk=x['rk'],ru=mk in RU and bool(x['rk']) and x['rk']>=25,two=two_,cu=False))
if not Z:
  c=collections.Counter(b for g in S['g'].values() for b,*_ in g['r']);print('DIAG books in the closing file',c.most_common(40));n=[g for i,g in S['g'].items() if any(r[0]=='underdog' for r in g['r'])];print('DIAG games with underdog',len(n),'of',len(S['g']),'dates',sorted(g['t'][:10] for g in n)[:1],sorted(g['t'][:10] for g in n)[-1:]);print('DIAG kinds of price',collections.Counter((type(r[4]).__name__,type(r[5]).__name__,round(r[4],2) if r[4] is not None else None) for g in n for r in g['r'] if r[0]=='underdog').most_common(12));print('DIAG history games',len(U),'in closing file',sum(i in S['g'] for i in U),'with underdog',sum(any(r[0]=='underdog' for r in S['g'][i]['r']) for i in U if i in S['g']),'have',have,'miss',miss);sys.exit()
dd=sorted({(r['d'],r['g']) for r in Z});MID=dd[len(dd)//2][0]
for r in Z:prep(r);r['cu']=r['cold'] and any(z>r['l'] for z in [v for v in []]) ;r['w']=r['own']*r['dec'];r['bw']=r['bk']*r['dec'] if r['bk'] else None
for r in Z:
  q=BQ.get((r['g'],r['p'],r['mk'],r['s'],r['l']));r['cu']=bool(q and q['cu'])
print('TWOPRICE lines with both prices',have,'without',miss,'sides',len(Z),'games',len({r['g'] for r in Z}),'days',len({r['d'] for r in Z}),'split at',MID)
one=[r for r in Z if abs(r['m']-1)<.001 and r['two']];print('sides at a flat 1x',len(one),'| slip x against its own price, middle and spread',[round(v,3) for v in (lambda q:(q[len(q)//10],q[len(q)//2],q[9*len(q)//10]))(sorted(r['dec']/r['page'] for r in Z))])
B_=((0,.88),(.88,.91),(.91,.93),(.93,.95),(.95,.97),(.97,.99),(.99,1.02),(1.02,9))
def block(n,q,key_='w'):
  print(f'\nTWOPRICE {n}')
  for a,b in B_:legs(f'worth {a} to {b}',[r for r in q if r[key_] is not None and a<=r[key_]<b])
T2=[r for r in Z if r['two']]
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
