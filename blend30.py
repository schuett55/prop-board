"""Game story, 3 legs, every game with a 3 to 7 point favorite on Underdog's own last numbers since Nov 28, 2026. Prints dates and totals only, no names or numbers. python story30.py"""
import os,math
H_=os.path.dirname(os.path.abspath(__file__));import sys;sys.argv=[sys.argv[0],'season']
exec(open(H_+'/story.py').read().split('B=collections.defaultdict(list)')[0])
MKS={'c':'player_rush_attempts','k':'player_kicking_points','t':'player_pass_attempts'};SG=collections.defaultdict(list);D_=[];miss=collections.Counter();n=0
import hist,math
CLOSE={"2026-11-29 MIN": [6.5, 41.5], "2026-11-29 HOU": [6.5, 47.5], "2026-11-30 TB": [3.5, 43.5], "2026-11-29 CLE": [6.5, 37.5], "2026-11-29 LAC": [-3.0, 36.5], "2026-11-29 CIN": [9.5, 47.5], "2026-11-29 IND": [-4.5, 41.5], "2026-11-29 MIA": [-6.5, 39.5], "2026-11-29 SF": [-1.5, 40.5], "2026-11-29 JAX": [13.5, 47.5], "2026-11-29 ARI": [-6.0, 41.5], "2026-12-06 NE": [-8.5, 44.5], "2026-12-06 MIN": [6.5, 44.5], "2026-12-06 CLE": [-7.0, 39.5], "2026-12-07 SEA": [5.5, 50.5], "2026-12-06 ATL": [-6.5, 54.5], "2026-12-06 NO": [-6.5, 44.5], "2026-12-06 PIT": [-2.5, 36.5], "2026-12-06 CHI": [3.0, 42.5], "2026-12-03 LA": [1.5, 43.5], "2026-12-06 TB": [6.0, 41.5], "2026-12-06 DEN": [16.5, 37.5], "2026-12-06 ARI": [-3.5, 38.5], "2026-12-06 NYG": [-7.0, 47.5], "2026-12-06 TEN": [-3.5, 41.5], "2026-12-13 CLE": [3.5, 37.5], "2026-12-13 GB": [-2.5, 51.5], "2026-12-13 MIA": [-16.5, 39.5], "2026-12-13 NYJ": [-3.0, 43.5], "2026-12-13 WAS": [-3.0, 44.5], "2026-12-13 PHI": [3.0, 41.5], "2026-12-13 CIN": [-2.5, 49.5], "2026-12-13 LV": [3.0, 43.5], "2026-12-13 SF": [4.5, 46.5], "2026-12-10 NE": [-4.5, 39.5], "2026-12-13 CAR": [6.0, 45.5], "2026-12-13 SEA": [9.5, 39.5], "2026-12-14 JAX": [5.5, 37.5], "2026-12-13 BAL": [2.5, 43.5], "2026-12-13 DET": [9.5, 53.5], "2026-12-20 WAS": [5.5, 43.5], "2026-12-20 PIT": [2.5, 39.5], "2026-12-19 BUF": [3.0, 56.5], "2026-12-20 CAR": [-3.5, 56.5], "2026-12-20 NYG": [2.5, 40.5], "2026-12-20 LA": [4.5, 51.5], "2026-12-20 LV": [-6.5, 44.5], "2026-12-20 MIN": [3.5, 47.5], "2026-12-20 TEN": [1.5, 47.5], "2026-12-20 HOU": [3.5, 40.5], "2026-12-20 GB": [13.5, 45.5], "2026-12-21 KC": [10.5, 36.5], "2026-12-20 TB": [6.5, 43.5], "2026-12-20 ARI": [-4.5, 43.5], "2026-12-19 PHI": [-11.5, 40.5], "2026-12-17 LAC": [-9.5, 50.5], "2026-12-27 NO": [7.5, 44.5], "2026-12-25 DEN": [-3.0, 53.5], "2026-12-27 PIT": [-3.0, 42.5], "2026-12-26 IND": [-9.5, 53.5], "2026-12-27 BAL": [3.0, 42.5], "2026-12-25 CHI": [3.5, 47.5], "2026-12-24 PHI": [-6.5, 35.5], "2026-12-27 DAL": [-3.0, 57.5], "2026-12-27 MIA": [-4.5, 42.5], "2026-12-25 SEA": [3.5, 38.5], "2026-12-27 NYJ": [2.5, 41.5], "2026-12-27 KC": [-1.5, 47.5], "2026-12-27 ATL": [-3.0, 40.5], "2026-12-27 LV": [2.5, 52.5], "2026-12-26 MIN": [7.0, 41.5]}  # closing spread (home team favored when above 0) and total, from the public play by play
UD=hist.load()['g'];ip_=lambda a:100/(a+100) if a>0 else -a/(-a+100)
def mult(o,u):  # what a slip pays for the over: flat near even, else its own price
  a,b=ip_(o),ip_(u) if u is not None else 1-ip_(o)+.07;c=a/(a+b);return 1 if .4775<=c<=.5225 else 1/a/1.87
E_=collections.defaultdict(list);ST={'player_rush_yds':10,'player_rush_attempts':2,'player_rush_longest':4};PYU=collections.defaultdict(list)
for gid,g in UD.items():
  day=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d')
  if day<'2026-11-28':continue
  n+=1;A,H=[TM.get(g[x].split()[-1]) for x in('a','h')];c_=CLOSE.get(day+' '+str(H));sp={H:-c_[0],A:c_[0]} if c_ else None
  if not sp:miss['no spread']+=1;continue
  fav=min(sp,key=sp.get);dog=max(sp,key=sp.get)
  for p,mk,seg in g['r']:
    if not seg or seg[-1][4] is None:continue
    pt,o,u=seg[-1][1],seg[-1][4],seg[-1][5]
    for tm,op in((A,H),(H,A)):
      w=WHO.get(('nfl',key(p),tm))
      if not w or day not in PLAY.get(('nfl',w[0]),{}):continue
      v=STAT.get(('nfl',mk,w[0]),{}).get(day,0)
      if mk in ST and w[1] in('RB','QB'):
        rk=rank(mk,w[1],op,day)
        if rk and rk>=25:E_[day].append((gid,w[0],w[1],mk,rk,sp[tm],pt,v))
      if mk=='player_pass_yds' and sp[tm]>=3:PYU[day].append((gid,int(v>pt),1.87*mult(o,u)))
  if not -7<=sp[fav]<=-3:continue
  L={}
  for p,mk,seg in g['r']:
    if not seg or seg[-1][4] is None:continue
    pt,o,u=seg[-1][1],seg[-1][4],seg[-1][5]
    for k,m in MKS.items():
      if mk!=m:continue
      tm=dog if k=='t' else fav;w=WHO.get(('nfl',key(p),tm))
      if not w or k=='c' and w[1]!='RB' or k=='t' and w[1]!='QB' or day not in PLAY.get(('nfl',w[0]),{}):continue
      if k in L and L[k][0]>=pt:continue
      L[k]=(pt,w[0],mult(o,u),STAT.get(('nfl',m,w[0]),{}).get(day,0))
  if len(L)<3:miss['missing '+''.join(sorted(set('ckt')-set(L)))]+=1;continue
  SG[day].append((gid,{k:int(v[3]>v[0]) for k,v in L.items()},{k:v[2] for k,v in L.items()}));D_.append((day,(sp[fav],c_[1]),{k:int(v[3]>v[0]) for k,v in L.items()},6.41*math.prod(v[2] for v in L.values()) if 'math' in globals() else 6.41*L['c'][2]*L['k'][2]*L['t'][2]))
D_.sort(key=lambda x:x[0]);print('STORY30 games saved',n,'fit',len(D_),'left out',dict(miss))
for d,s,h,x in D_:print('STORY30',d,'fav',s,'back',h['c'],'kicker',h['k'],'qb',h['t'],'ALL' if sum(h.values())==3 else '','pays %.2f'%x)
if D_:
  w=[x for x in D_ if sum(x[2].values())==3];print('STORY30 won',len(w),'of',len(D_),'one short',sum(sum(x[2].values())==2 for x in D_),'legs',{k:sum(x[2][k] for x in D_) for k in 'ckt'},'$3 each: in',3*len(D_),'back %.2f'%(3*sum(x[3] for x in w)))

  for n_,q in(('total 47 or less',[x for x in D_ if x[1][1]<=47]),('total over 47',[x for x in D_ if x[1][1]>47])):
    v=[x for x in q if sum(x[2].values())==3];print('STORY30',n_,'won',len(v),'of',len(q),'back per $',round(sum(x[3] for x in v)/max(1,len(q)),2))
  bd=collections.defaultdict(lambda:[0,0,0]);[(bd[x[0]].__setitem__(0,bd[x[0]][0]+1),bd[x[0]].__setitem__(1,bd[x[0]][1]+(sum(x[2].values())==3)),bd[x[0]].__setitem__(2,bd[x[0]][2]+(x[3] if sum(x[2].values())==3 else 0))) for x in D_]
  for d,v in sorted(bd.items()):print('STORY30 day',d,'slips',v[0],'won',v[1],'at $3 %+.2f'%(3*v[2]-3*v[0]))

import itertools
print('BLEND days with an easier under',len(E_),'story',len(SG))
def U(day,top=29,dog=1,best=0):
  o={}
  for gid,p,pos,mk,rk,s_,pt,v in E_[day]:
    if rk<top or dog and s_<3 or pos!='RB':continue
    o.setdefault((gid,p),{})[mk]=(gid,int(v<pt+ST[mk]),1.42,int(v<pt))
  return [x.get('player_rush_yds') or x.get('player_rush_attempts') or x.get('player_rush_longest') for x in o.values()]
for nm,top,dog in(('top 4 D, underdog 3+',29,1),('top 8 D, underdog 3+',25,1),('top 4 D, any',29,0),('top 8 D, any',25,0)):
  z=[x for d in E_ for x in U(d,top,dog)];print('BLEND UNDERS backs',nm,len(z),'regular',sum(x[3] for x in z),'two steps easier',sum(x[1] for x in z),'back at 1.42x %.2f'%(1.42*sum(x[1] for x in z)/max(1,len(z))))
def sto(day):return [(g,h['c']*h['k']*h['t'],6.41*m['c']*m['k']*m['t']) for g,h,m in SG[day]]
def pr(day):return [(g,h['c']*h['t'],3.45*m['c']*m['t']) for g,h,m in SG[day]]
for nm,parts in(('2 legs: two easier unders',('U','U')),('2 legs: easier under + trailing QB pass yards over',('U','P')),('3 legs: game story',('S',)),('3 legs: story pair + easier under',('R','U')),('4 legs: game story + easier under',('S','U')),('4 legs: two story pairs',('R','R')),('5 legs: game story + story pair',('S','R')),('5 legs: game story + two easier unders',('S','U','U'))):
  for top in((29,25) if 'U' in parts else (29,)):
    tot=win=0;inn=out=0;days=[];dd=0
    for d in sorted(set(E_)|set(SG)):
      M={'U':U(d,top),'S':sto(d),'R':pr(d),'P':PYU[d]};L=[M[k] for k in parts]
      c={}
      for s in itertools.product(*L):
        if len({x[0] for x in s})<len(s):continue
        c[tuple(sorted((x[0],x[1],round(x[2],3)) for x in s))]=(int(all(x[1] for x in s)),math.prod(x[2] for x in s))
      if not c:continue
      dd+=1;v=list(c.values());tot+=len(v);win+=sum(x[0] for x in v);out+=sum(x[0]*x[1] for x in v);days.append((d,len(v),sum(x[0] for x in v),max([x[1] for x in v if x[0]] or [0]),sum(x[0]*x[1] for x in v)/len(v)))
    if tot:print(f"BLEND {nm} {'(top 8 D)' if top==25 else ''}: {dd} days, {tot} possible slips, {win} won ({100*win/tot:.0f}%), pays about {st.mean(x[3] for x in days if x[3]) if any(x[3] for x in days) else 0:.1f}x when it won, back per $1 every slip {out/tot:.2f}, one a day {st.mean(x[4] for x in days):.2f}");print('   BLEND   days:',' '.join(f"{x[0][5:]} {x[2]}/{x[1]}" for x in days))
