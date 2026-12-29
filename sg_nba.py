"""Three questions from the outside review (Dec 29, 2026, 12:09 PM), measures named before looking: 1 what a limit on slips per player costs and saves, 2 are the picks we choose as likely as we say, 3 how fast a pick loses its price. NBA. Saved games, totals only, changes nothing."""
import io,contextlib,collections,random,math,statistics as st
src=open('nbastudy.py').read();src=src[:src.index("UQ=lambda s,c=lambda r:1:")]
def R_(a,b):
  global src
  assert src.count(a)==1,a;src=src.replace(a,b)
R_("  return (st.median(o),len(o)) if o else (None,0)","  globals()['XO']=list(o);globals()['XE']=sum(l in N for b,N in B.items() if b!=skip)\n  return (st.median(o),len(o)) if o else (None,0)")
R_("E.append(dict(F,","E.append(dict(F,ol=XO,ex=XE,");R_("f,n=chance(P.get((k,mk),{}),l,mk)\n","f,n=chance(P.get((k,mk),{}),l,mk);xo=list(XO) if P.get((k,mk)) else [];xe=XE if P.get((k,mk)) else 0\n");R_("X.append(dict(feats(k,d,mk,l,fv,tot),","X.append(dict(feats(k,d,mk,l,fv,tot),ol=xo,ex=xe,")
with contextlib.redirect_stdout(io.StringIO()):exec(compile(src,'nbastudy','exec'))

from sg_core import *
CUT_=sorted({r['d'] for r in R})[len({r['d'] for r in R})//2]
U=[]
for r in R:
  if r['n']>=3:U.append(dict(yr='late' if r['d']>=CUT_ else 'early',d=r['d'],g=r['g'],t=r['tm'],p=r['p'],mk=r['mk'],pos=r['pos'],l=r['l'],f=r['f'],y=r['y']))
print('SG NBA bets',len(U),'games',len({r['g'] for r in U}),'kinds',len({r['mk'] for r in U}));center(U)
BY=collections.defaultdict(lambda:collections.defaultdict(dict));[BY[r['g'],r['t']][r['mk']].setdefault(r['p'],r) for r in U];LINK={};P=collections.defaultdict(list)
for M in BY.values():
  for n,(b,top,k) in enumerate((('player_points',2,.067),('player_threes',3,.051))):
    for x in sorted(M.get('player_assists',{}).values(),key=lambda r:-r['l'])[:1]:
      for z in sorted(M.get(b,{}).values(),key=lambda r:-r['l'])[:top]:
        if x['p']!=z['p']:P[n].append((x,z));LINK[id(x),id(z)]=LINK[id(z),id(x)]=k
pairline('1 NBA top passer assists + top two scorers points',P[0],.067);pairline('1 NBA top passer assists + top three shooters threes',P[1],.051)
FAM={}
for m in {r['mk'] for r in U}:FAM[m]={'player_points':'points','player_threes':'points','player_assists':'assists','player_rebounds':'rebounds'}.get(m) or ('combined' if m.count('_')>1 and 'blocks' not in m else None)
fam(U,FAM,'NBA')
PT=BX.assign(p_=BX['points'].astype(float).fillna(0)).groupby(['team_abbreviation','d']).p_.sum().to_dict();C_=collections.defaultdict(list)
for r in U:
  z=GM.get(r['g'])
  if not z or not FAM.get(r['mk']):continue
  d,A,H,hs,tot=z;a,h=PT.get((A,d)),PT.get((H,d))
  if not a or not h:continue
  if tot and a+h!=tot:C_['game total over',FAM[r['mk']]].append((dict(yr=r['yr'],g=r['g'],f=.5,y=int(a+h>tot),m=0),r))
  if hs is not None and h-a!=hs:C_['his team covers',FAM[r['mk']]].append((dict(yr=r['yr'],g=r['g'],f=.5,y=int(((h-a)>hs)==(r['t']==H)),m=0),r))
for k,v in sorted(C_.items()):pairline(f'2 NBA {k[0]} + his {k[1]} over',v)
for ov in(1,0):slips(U,'NBA',lambda a,b:False,lambda x,y:LINK.get((id(x),id(y)),0),ov)
