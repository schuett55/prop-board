"""Game story, 3 legs, every game with a 3 to 7 point favorite on Underdog's own last numbers since Nov 28, 2026. Prints dates and totals only, no names or numbers. python story30.py"""
import os
H_=os.path.dirname(os.path.abspath(__file__));import sys;sys.argv=[sys.argv[0],'season']
exec(open(H_+'/story.py').read().split('B=collections.defaultdict(list)')[0])
MKS={'c':'player_rush_attempts','k':'player_kicking_points','t':'player_pass_attempts'};D_=[];miss=collections.Counter();n=0
import hist,math
UD=hist.load()['g'];ip_=lambda a:100/(a+100) if a>0 else -a/(-a+100)
def mult(o,u):  # what a slip pays for the over: flat near even, else its own price
  a,b=ip_(o),ip_(u) if u is not None else 1-ip_(o)+.07;c=a/(a+b);return 1 if .4775<=c<=.5225 else 1/a/1.87
for gid,g in UD.items():
  day=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d')
  if day<'2026-11-28':continue
  n+=1;sp=SPR.get(gid)
  if not sp:miss['no spread']+=1;continue
  fav=min(sp,key=sp.get);dog=max(sp,key=sp.get)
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
  D_.append((day,sp[fav],{k:int(v[3]>v[0]) for k,v in L.items()},6.41*math.prod(v[2] for v in L.values()) if 'math' in globals() else 6.41*L['c'][2]*L['k'][2]*L['t'][2]))
D_.sort(key=lambda x:x[0]);print('STORY30 games saved',n,'fit',len(D_),'left out',dict(miss))
for d,s,h,x in D_:print('STORY30',d,'fav',s,'back',h['c'],'kicker',h['k'],'qb',h['t'],'ALL' if sum(h.values())==3 else '','pays %.2f'%x)
if D_:
  w=[x for x in D_ if sum(x[2].values())==3];print('STORY30 won',len(w),'of',len(D_),'one short',sum(sum(x[2].values())==2 for x in D_),'legs',{k:sum(x[2][k] for x in D_) for k in 'ckt'},'$3 each: in',3*len(D_),'back %.2f'%(3*sum(x[3] for x in w)))
