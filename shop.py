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
  L_=collections.defaultdict(lambda:collections.defaultdict(dict));age={}
  for b,mk,p,pt,nm,pr,kind,lt_,pm,ag,sus in AP[gid]:
    if pt is None or not pt%1 or nm not in('Over','Under') or kind not in(None,'standard') or lt_ not in(None,'main') or 'td' in mk or 'sacks' in mk or pm not in(None,1,1.0) or sus:continue
    L_[key(p),mk][b][pt]=max(ag,L_[key(p),mk][b].get(pt,-9))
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
      for s in 'ou':R.append(dict(g=gid,d=date,p=w[0],t=pl[3],mk=mk,b=b,l=pt,s=s,f=f if s=='o' else 1-f,y=int((a>pt)==(s=='o')),ex=ex,ag=ag,na=len(hd),dif=len({x[1] for x in hd})>1))
D_=sorted({(r['d'],r['g']) for r in R});MID=D_[len(D_)//2][0];print('SHOP skipped, more than one number is counted out');print('SHOP games',len({r['g'] for r in R}),'days',len({r['d'] for r in R}),'split',MID)
def show(n,q):
  q=list({(r['g'],r['p'],r['mk'],r['s'],r['b'],r['l']):r for r in q}.values())
  if len(q)<30:return print(f'  SHOP {n:58} few ({len(q)})')
  G=collections.defaultdict(list);[G[r['g']].append(r['y']) for r in q];v=[(sum(a),len(a)) for a in G.values()];c=two([(lambda s:sum(a for a,_ in s)/sum(b for _,b in s))(random.choices(v,k=len(v))) for _ in range(300)]);w=lambda z:f"{100*st.mean(r['f'] for r in z):.1f}/{100*st.mean(r['y'] for r in z):.1f} ({len(z)})" if len(z)>14 else 'few'
  print(f"  SHOP {n:58} {len(q):5}, {len(q)/len({r['g'] for r in R}):.1f} a game, said {100*st.mean(r['f'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f} [{100*c[0]:.1f} to {100*c[1]:.1f}] | {w([r for r in q if r['d']<MID])} | {w([r for r in q if r['d']>=MID])}")
APL=sorted({r['b'] for r in R});print('SHOP lines',collections.Counter(r['b'] for r in R if r['s']=='o'));print('SHOP minutes before kickoff last seen',{b:st.median(r['ag'] for r in R if r['b']==b) for b in APL})
for fr in(0,1):
  Z=[r for r in R if not fr or r['ag']<=15];print('SHOP',['every line','only lines seen in the last 15 minutes'][fr])
  for b in APL+['all']:
    q=[r for r in Z if b=='all' or r['b']==b]
    for a,c in((.5,.53),(.53,.55),(.55,.57),(.57,.6),(.6,.99)):show(f"{b}, chance {a} to {c}",[r for r in q if a<=r['f']<c])
    for s in 'ou':show(f"{b}, {'overs' if s=='o' else 'unders'} at .55+",[r for r in q if r['f']>=.55 and r['s']==s])
# shopping: the same player and bet on more than one app
K=collections.defaultdict(list);[K[r['g'],r['p'],r['mk'],r['s']].append(r) for r in R];M_=[v for v in K.values() if len({x['b'] for x in v})>1]
print('SHOP bets on 2+ apps',len(M_)//2,'share with different numbers',round(st.mean(len({x['l'] for x in v})>1 for v in M_),3))
bs=[max(v,key=lambda r:r['f']) for v in M_ if len({x['l'] for x in v})>1];ws=[min(v,key=lambda r:r['f']) for v in M_ if len({x['l'] for x in v})>1]
show('different numbers, the BEST number, both sides',bs);show('different numbers, the WORST number, both sides',ws)
for s in 'ou':show(f"different numbers, the best number, {'overs' if s=='o' else 'unders'}",[r for r in bs if r['s']==s])
for a in(.53,.55,.57,.6):show(f'different numbers, best number at {a}+',[r for r in bs if r['f']>=a])
UN=[v for v in K.values() if any(x['b']=='underdog' for x in v)]
show('bets Underdog has, Underdog at .55+',[x for v in UN for x in v if x['b']=='underdog' and x['f']>=.55]);show('bets Underdog has, best app at .55+',[r for r in(max(v,key=lambda r:r['f']) for v in UN) if r['f']>=.55])
# whole slips: the best legs each day, one per game when possible, on one app or on whichever app is best
PAY={'3 all':(3,lambda w:{3:6}.get(w,0)),'4 all':(4,lambda w:{4:10}.get(w,0)),'5 flex':(5,lambda w:{5:10,4:2,3:.4}.get(w,0)),'6 flex':(6,lambda w:{6:25,5:2,4:.4}.get(w,0))}
def pick(q,z):
  L=[]
  for cap in range(1,z+1):
    L=[]
    for r in sorted(q,key=lambda r:-r['f']):
      if len(L)<z and all(x['p']!=r['p'] for x in L) and sum(x['g']==r['g'] for x in L)<cap and not(len(L)==z-1 and len({x['t'] for x in L+[r]})<2):L.append(r)
    if len(L)==z:return L
for fr in(0,1):
  for b in APL:
    for ov in(0,1):
      Q_=collections.defaultdict(list);[Q_[r['d']].append(r) for r in R if r['b']==b and (not fr or r['ag']<=15) and (not ov or r['s']=='o')]
      for n,(z,f) in PAY.items():
        for lo in(0,.55):
          X=[(d,L) for d,q in Q_.items() for L in [pick([r for r in q if r['f']>=lo],z)] if L]
          if len(X)>=12:
            v=[f(sum(r['y'] for r in L)) for _,L in X];c=two([st.mean(random.choices(v,k=len(v))) for _ in range(300)]);print(f"  SLIPS {b:11} {'overs' if ov else 'both '} {n:7} {'fresh' if fr else 'every'} legs {lo}+: {len(X)} days, legs said {100*st.mean(r['f'] for _,L in X for r in L):.1f} hit {100*st.mean(r['y'] for _,L in X for r in L):.1f}, all hit {100*st.mean(all(r['y'] for r in L) for _,L in X):.1f}, back {st.mean(v):.2f} [{c[0]:.2f} to {c[1]:.2f}]")
