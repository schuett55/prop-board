"""Should our slips use legs that pay less but hit more often? The owner's question, Dec 27, 2026, over an over 2.5 tackles + assists at 1.55x. Underdog's own last prices for a month, then sportsbook prices for the season (any number they post). Prints totals only."""
import os,sys,textwrap
HERE=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE+'/check.py').read();WHICH=sys.argv[1];_f=__file__
exec(SRC.split("if PART=='season':")[0])
LO,HI=1.3,1.755
low_=lambda r:OV(r) and LO<=r['dec']<HI
def lt_(n,q):legs(n,q)
def report(tag,Q):
  L=[r for r in Q if low_(r)];print(f'\nSAFER {tag}: overs paying {LO} to {HI:.2f}x');lt_('all, any books',L);lt_('all, 3+ books',[r for r in L if r['n']>=3])
  for a,b in((1.3,1.45),(1.45,1.6),(1.6,1.755)):lt_(f'pays {a} to {b}x',[r for r in L if a<=r['dec']<b])
  for a,b in((0,.88),(.88,.92),(.92,.95),(.95,.98),(.98,9)):lt_(f'worth {a} to {b} by the books',[r for r in L if a<=r['raw']<b])
  for a,b in((3,20),(1,2)):lt_(f'{a} to {b} books, worth .95+',[r for r in L if a<=r['n']<=b and r['raw']>=.95])
  print(' last 10')
  for a,b in((0,.55),(.55,.75),(.75,.95),(.95,1.1)):lt_(f'over in {a} to {b}',[r for r in L if r['hh'] is not None and a<=r['hh']<b])
  lt_('over in 8+ and worth under .92',[r for r in L if (r['hh'] or 0)>=.75 and r['raw']<.92]);lt_('over in 8+ and worth .95+',[r for r in L if (r['hh'] or 0)>=.75 and r['raw']>=.95])
  print(' bet type')
  for m in sorted({r['mk'] for r in L}):lt_('  '+T(m.partition('@')[0])+m[len(m.partition('@')[0]):],[r for r in L if r['mk']==m]);
  ta=[r for r in L if 'tackles' in r['mk'] or r['mk']=='player_assists'];lt_('tackles of any kind',ta);lt_('  over in 8+ of 10',[r for r in ta if (r['hh'] or 0)>=.75]);lt_('  number 1.5 or 2.5',[r for r in ta if r['l']<3]);lt_('tackles, normal price 1.75 to 2x',[r for r in Q if OV(r) and 'tackles' in r['mk'] and 1.755<=r['dec']<2])
NMS=('now (Best and shuffles)','safe legs, best worth first','safe, worth .95+ only','safe, most likely first','half safe, half as now','as now, safe legs get .02','as now, safe legs get .04')
def mk_(q,z,k):
  q=[r for r in q if r['n']>=3 and not r['ea']]
  if k==0:return shuffled([r for r in q if not r.get('alt')],z,5)
  S_=[dict(r,v=r['raw']) for r in q if low_(r) and not r['ru'] and not r['cold'] and not r['tp']]
  if k==1:return shuf(sorted(S_,key=lambda r:-r['v']),z)
  if k==2:return shuf(sorted([r for r in S_ if r['raw']>=.95],key=lambda r:-r['v']),z)
  if k==3:P=sorted([dict(r,v=r['f']+.4) for r in S_ if r['raw']>=.9],key=lambda r:-r['f']);return shuf(P,z)
  if k==4:
    a=shuf(sorted(S_,key=lambda r:-r['v']),z);b=shuffled([r for r in q if not r.get('alt')],z,5);o=[];h=z//2
    for x,y in zip(a,b):
      L=x[:h]
      for r in y+x[h:]:
        if len(L)<z and all(p['p']!=r['p'] and p['g']!=r['g'] for p in L):L.append(r)
      if len(L)==z:o.append(L)
    return o
  e={5:.02,6:.04}[k];return shuffled([dict(r,raw=r['raw']+(e if low_(r) else 0)) for r in q if not r.get('alt') or low_(r)],z,5)
if WHICH=='month':
  PART='month';b=SRC.split("\nelse:\n")[1].split("  print('CHECK month")[0]
  b=b.replace("  Q=[]\n","  Q=[];OW_=collections.defaultdict(dict)\n  for gid,g in S['g'].items():\n    for b_,mk,p,pt,o,u in g['r']:\n      if mk.endswith('+') and o is not None and pt is not None:OW_[gid,key(p),mk[:-1],pt].setdefault(GR.get(b_,b_),ip(o)*ONEWAY(b_))\n",1).replace("if len(h)<3:continue","[h.setdefault(b_,q_) for b_,q_ in OW_.get((x['g'],NAMEK[x['g']].get(x['p']),mk,l),{}).items()]\n      if not h:continue")
  assert 'OW_.get' in b;exec(textwrap.dedent(b))
  D=collections.defaultdict(list);[D[r['d'],r['b']].append(r) for r in Q]
else:
  PART='season'
  for r in Q:prep(r)
  dd=sorted({(r['d'],r['g']) for r in Q});MID=dd[len(dd)//2][0];have={(r['g'],r['b'],r['p'],r['mk'],r['l']) for r in Q if OV(r)};A_=[]
  for gid,g in S['g'].items():
    t0=pd.Timestamp(g['t']);date=t0.tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')];N=collections.defaultdict(lambda:collections.defaultdict(dict));PR={}
    if not A or not H:continue
    for b,mk,p,pt,o,u in g['r']:
      if b=='underdog' or '@' in mk or mk in('spreads','totals') or 'td' in mk or 'sacks' in mk or o is None or pt is None or not pt%1:continue
      b=GR.get(b,b);ow=mk.endswith('+');mk=mk.rstrip('+')
      if not ow and (u is None or not 1<=ip(o)+ip(u)<1.2) or b in N[key(p),mk][pt]:continue
      N[key(p),mk][pt][b]=ip(o)*ONEWAY(b) if ow else ip(o)/(ip(o)+ip(u));PR[key(p),mk,pt,b]=dc(o)
    for (k,mk),L_ in N.items():
      w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
      if not w or date not in PLAY.get(('nfl',w[0]),{}):continue
      pid=w[0];pl=PLAY['nfl',pid];V=STAT.get(('nfl',mk,pid),{});L=[V.get(z,0) for z in sorted(pl) if z<date][-10:];rk=rank(mk,w[1],pl[date][0],date)
      for pt,v in L_.items():
        for b in v:
          o_=[q for c,q in v.items() if c!=b];d_=PR[k,mk,pt,b]
          if b not in STAND or len(o_)<3 or not LO<=d_<HI or (gid,b,pid,mk,pt) in have:continue
          r=dict(g=gid,b=b,p=pid,mk=mk,d=date,s='o',dec=d_,f=st.median(o_),y=int(V.get(date,0)>pt),hh=sum(z>pt for z in L)/len(L) if len(L)>=5 else None,l=pt,pos=w[1],t=A if pl[date][0]==H else H,rk=rk,n=len(o_),ru=mk in RU and bool(rk) and rk>=25,cu=False,alt=1);prep(r);A_.append(r)
  Q+=A_;D=collections.defaultdict(list);[D[r['d'],r['b']].append(r) for r in Q]
print('SAFER',WHICH,'games',len({r['g'] for r in Q}),'days',len({r['d'] for r in Q}),'split at',MID);report(WHICH.upper(),Q)
for z in(2,3,4,5):
  if z==2:continue
  table(f'SAFER SLIPS {WHICH.upper()}',mk_,z,range(7),names=NMS)
