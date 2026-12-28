"""Shopping the pick'em apps: PrizePicks, Sleeper, Dabble, ParlayPlay and Pick6 lines on finished games against the sportsbooks' chance. Dec 28, 2026. Prints totals only.
python shop.py pull (one request a game, kept locked in apps/apps.json) or python shop.py test"""
import os,sys,json,gzip,collections
MODE=sys.argv[1];HERE=os.path.dirname(os.path.abspath(__file__));F=HERE+'/apps/apps.json';APPS='prizepicks,sleeper,dabble,parlayplay,pick6,underdog'
if MODE=='pull':
  from common import api,lock,unlock,LEFT
  import past
  FLOOR=int(os.environ.get('FLOOR') or 1800);A=json.loads(gzip.decompress(unlock(json.load(open(F))))) if os.path.exists(F) else {}
  S=past.load();n=0;W=[i for i,g in sorted(S['g'].items(),key=lambda x:x[1]['t'],reverse=True) if g['r'] and g['t']>='2026-11-28' and not A.get(i)];T=past.T
  def keep():os.makedirs(HERE+'/apps',exist_ok=True);json.dump(lock(gzip.compress(json.dumps(A,separators=(',',':')).encode())),open(F,'w'))
  for i in W:
    if LEFT[0] is not None and LEFT[0]<=FLOOR:break
    d=api(f'/sports/football_nfl/events/{i}/odds/closing',ok404=True,markets=','.join(m for m in past.MK.split(',') if m not in('spreads','totals')),bookmakers=APPS);n+=1;o=[]
    if d:
      t0=T(d['commence_time'])
      for b in d.get('bookmakers') or []:
        for m in b['markets']:
          if m.get('period'):continue
          for z in m['outcomes']:
            if z.get('redacted') or z.get('point') is None:continue
            se=z.get('closing_last_seen_at') or z.get('closing_at');o.append([b['key'],m['key'],z.get('description') or '',z['point'],z['name'],z.get('price'),z.get('dfs_odds_type'),m.get('line_type'),None,round((t0-T(se)).total_seconds()/60) if se else 9999,bool(z.get('is_stale'))])
    A[i]=o
    if n%40==0:keep()
  keep();print('SHOP pulled',n,'games with lines',sum(bool(v) for v in A.values()),'of',len(A),'requests left',LEFT[0]);print('SHOP rows by app',collections.Counter(r[0] for v in A.values() for r in v));print('SHOP kinds',collections.Counter((r[0],str(r[6]),str(r[7])) for v in A.values() for r in v).most_common(20));sys.exit()
from common import unlock
SRC=open(HERE+'/deep.py').read().split("OV=lambda r:r['s']=='o'")[0];AP=json.loads(gzip.decompress(unlock(json.load(open(F)))));sys.argv=['deep.py'];exec(SRC)
def two(v):b=sorted(v);return b[int(.05*len(b))],b[min(len(b)-1,int(.95*len(b)))]
R=[]
for gid,g in S['g'].items():
  t0=pd.Timestamp(g['t']);date=t0.tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')];N=collections.defaultdict(lambda:collections.defaultdict(dict));U_={}
  if not A or not H or not AP.get(gid):continue
  for b,mk,p,pt,o,u in g['r']:
    if mk.endswith('+') or '@' in mk or mk in('spreads','totals') or 'td' in mk or 'sacks' in mk or pt is None or not pt%1:continue
    if b=='underdog':continue
    if o is None or u is None or not 1<=ip(o)+ip(u)<1.2:continue
    N[key(p),mk][pt].setdefault(GR.get(b,b),ip(o)/(ip(o)+ip(u)))
  L_=collections.defaultdict(lambda:collections.defaultdict(dict));age={};PR_={}
  for b,mk,p,pt,nm,pr,kind,lt_,pm,ag,sus in AP[gid]:
    if pt is None or not pt%1 or nm not in('Over','Under') or kind not in(None,'standard') or lt_ not in(None,'main') or 'td' in mk or 'sacks' in mk or pm not in(None,1,1.0) or sus:continue
    L_[key(p),mk][b][pt]=max(ag,L_[key(p),mk][b].get(pt,-9));PR_[key(p),mk,b,pt,nm]=pr
  PX=collections.defaultdict(dict)
  for b,mk,p,pt,nm,pr,*_ in AP[gid]:
    if b=='underdog' and pr is not None and nm in('Over','Under'):PX[key(p),mk,pt][nm]=ip(pr)
  for (k,mk),v in list(L_.items()):
    if 'underdog' in v:
      ok_={pt:a for pt,a in v['underdog'].items() if len(PX[k,mk,pt])==2 and .4775<=PX[k,mk,pt]['Over']/sum(PX[k,mk,pt].values())<=.5225}  # it pays the plain 1.87x here
      if ok_:v['underdog']=ok_
      else:del v['underdog']
    if (k,mk) not in N:continue
    w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
    if not w or date not in PLAY.get(('nfl',w[0]),{}):continue
    a=STAT.get(('nfl',mk,w[0]),{}).get(date,0);pl=PLAY['nfl',w[0]][date];hd=[]
    for b,pts in v.items():
      if len(pts)>1:continue  # more than one number, cannot tell which one is the plain pick
      pt=next(iter(pts));h=dict(N[k,mk].get(pt,{}));ex=len(h);h.update(moved('nfl',mk,pt,N[k,mk],h))
      if len(h)<3:continue
      f=st.median(h.values());hd.append((b,pt,f,ex,pts[pt]))
    for b,pt,f,ex,ag in hd:
      for s in 'ou':R.append(dict(g=gid,d=date,p=w[0],t=pl[3],mk=mk,b=b,l=pt,s=s,f=f if s=='o' else 1-f,y=int((a>pt)==(s=='o')),ex=ex,ag=ag,pr=PR_.get((k,mk,b,pt,'Over' if s=='o' else 'Under')),na=len(hd),dif=len({x[1] for x in hd})>1))
D_=sorted({(r['d'],r['g']) for r in R});MID=D_[len(D_)//2][0];print('SHOP skipped, more than one number is counted out');print('SHOP games',len({r['g'] for r in R}),'days',len({r['d'] for r in R}),'split',MID)
def show(n,q):
  q=list({(r['g'],r['p'],r['mk'],r['s'],r['b'],r['l']):r for r in q}.values())
  if len(q)<30:return print(f'  SHOP {n:58} few ({len(q)})')
  G=collections.defaultdict(list);[G[r['g']].append(r['y']) for r in q];v=[(sum(a),len(a)) for a in G.values()];c=two([(lambda s:sum(a for a,_ in s)/sum(b for _,b in s))(random.choices(v,k=len(v))) for _ in range(300)]);w=lambda z:f"{100*st.mean(r['f'] for r in z):.1f}/{100*st.mean(r['y'] for r in z):.1f} ({len(z)})" if len(z)>14 else 'few'
  print(f"  SHOP {n:58} {len(q):5}, {len(q)/len({r['g'] for r in R}):.1f} a game, said {100*st.mean(r['f'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f} [{100*c[0]:.1f} to {100*c[1]:.1f}] | {w([r for r in q if r['d']<MID])} | {w([r for r in q if r['d']>=MID])}")
APL=sorted({r['b'] for r in R})
for b in APL:
  q=[r for r in R if r['b']==b];c=collections.Counter(r['pr'] for r in q);print('PRICE',b,'legs',len(q),'no price',c.get(None,0),'different prices',len(c),'most common',[(k,round(v/len(q),2)) for k,v in c.most_common(6)])
  P=[r for r in q if r['pr'] is not None]
  if not P:continue
  for r in P:r['ip']=ip(r['pr'])
  for lo,hi in((.45,.5),(.5,.53),(.53,.55),(.55,.6),(.6,.99)):
    z=[r for r in P if lo<=r['f']<hi]
    if len(z)>30:print(f"PRICE   {b}, books say {lo} to {hi}: {len(z)}, its own price says {100*st.mean(r['ip'] for r in z):.1f}, books {100*st.mean(r['f'] for r in z):.1f}, hit {100*st.mean(r['y'] for r in z):.1f}")
  # plain picks only: the price it gives to most picks
  top=c.most_common(1)[0][0];z=[r for r in q if r['pr']==top]
  for lo in(.53,.55,.57,.6):
    y=[r for r in z if r['f']>=lo]
    if len(y)>14:print(f"PRICE   {b}, plain price only ({top}), books {lo}+: {len(y)}, {len(y)/71:.1f} a game, said {100*st.mean(r['f'] for r in y):.1f} hit {100*st.mean(r['y'] for r in y):.1f}, halves {[round(100*st.mean(r['y'] for r in w),1) if len(w)>9 else 'few' for w in([r for r in y if r['d']<MID],[r for r in y if r['d']>=MID])]}, overs {sum(r['s']=='o' for r in y)} hit {100*st.mean([r['y'] for r in y if r['s']=='o'] or [0]):.1f}")
    else:print('PRICE  ',b,'plain price only, books',lo,'few',len(y))
# PrizePicks and Underdog side by side, plain picks: where the numbers differ
K=collections.defaultdict(dict)
for r in R:K[r['g'],r['p'],r['mk'],r['s']][r['b']]=r
B2=[(v['prizepicks'],v['underdog']) for v in K.values() if 'prizepicks' in v and 'underdog' in v];df=[(a,u) for a,u in B2 if a['l']!=u['l']];print('BOTH PrizePicks and Underdog',len(B2)//2,'different number',len(df)//2)
if len(df)>30:
  be=[max(x,key=lambda r:r['f']) for x in df];print('BOTH better number of the two',len(be),f"said {100*st.mean(r['f'] for r in be):.1f} hit {100*st.mean(r['y'] for r in be):.1f}",'PrizePicks had it',round(st.mean(r['b']=='prizepicks' for r in be),2))
for m in sorted({r['mk'] for r in R}):
  a=[r for r in R if r['b']=='prizepicks' and r['mk']==m and r['f']>=.55]
  if len(a)>=8:print('BOTH PrizePicks .55+',m[7:],len(a),f"said {100*st.mean(r['f'] for r in a):.1f} hit {100*st.mean(r['y'] for r in a):.1f}")
