"""1st quarter and half overs the way the app's slips pick them: books' "1+" prices (no under) count toward the 3 books, cut by ONEWAY. Underdog's own last numbers and prices, then the app's own graded record. Prints totals only."""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));exec(open(HERE+'/moves.py').read().split("print('Games',len(U)")[0])
import zipfile,io,csv,offs
from common import unlock
K=offs.load();OW_=collections.defaultdict(dict);TW=collections.defaultdict(dict)
for gid,g in S['g'].items():
  for b,mk,p,pt,o,u in g['r']:
    if '@' not in mk or o is None or pt is None:continue
    b=GR.get(b,b)
    if mk.endswith('+'):OW_[gid,key(p),mk[:-1],pt].setdefault(b,ip(o)*ONEWAY(b))
    elif b!='underdog' and u is not None and 1<=ip(o)+ip(u)<1.25:TW[gid,key(p),mk,pt].setdefault(b,ip(o)/(ip(o)+ip(u)))
for gid,R_ in K.items():
  for p,mk,b,seg in R_:
    if '@' in mk and seg:TW[gid,key(p),mk,seg[-1][1]].setdefault(GR.get(b,b),seg[-1][2])
NK=collections.defaultdict(dict)
for gid,g in U.items():
  for p,mk,_ in g['r']:
    for t in(TM.get(g['a'].split()[-1]),TM.get(g['h'].split()[-1])):
      w=WHO.get(('nfl',key(p),t))
      if w:NK[gid][w[0]]=key(p)
Z=[]
for x in EA:
  if 'td' in x['mk']:continue
  for s in 'ou':
    r=fin(x,s)
    if not r:continue
    k=(x['g'],NK[x['g']].get(x['p']),x['mk'],r['l']);h=dict(OW_.get(k,{}));t=TW.get(k,{});h.update(t);r.update(s=s,n=len(h),n2=len(t),F=None,hh=hh(x,r['l']))
    if h:q=st.median(h.values());r['F']=q if s=='o' else 1-q;r['w']=r['F']*r['dec']
    Z.append(r)
O=[r for r in Z if r['s']=='o' and r['F']];hg=lambda r:r['mk'][7:]
print('CHECK1Q games',len({r['g'] for r in Z}),'early overs',sum(r['s']=='o' for r in Z),'with a book',len(O),'by books',sorted(collections.Counter(min(r['n'],6) for r in O).items()),'two-way books',sorted(collections.Counter(min(r['n2'],6) for r in O).items()))
def lg(n,Q,least=20):
  if len(Q)<least:return print(f'  {n:50} too few ({len(Q)})')
  print(f"  {n:50} said {100*st.mean(r['F'] for r in Q):4.1f}",end=' ');sv('',Q,least)
for nb,nn in((1,'1 or more'),(2,'2 or more'),(3,'3 or more')):
  P=[r for r in O if r['n']>=nb];print(f'CHECK1Q OVERS, {nn} books')
  lg('all',P)
  for a,b in((0,.85),(.85,.9),(.9,.95),(.95,1),(1,1.05),(1.05,9)):lg(f'worth {a} to {b}',[r for r in P if a<=r['w']<b])
  for m in sorted({r['mk'] for r in P}):lg(hg(P[0]) if 0 else m[7:]+', worth .93+',[r for r in P if r['mk']==m and r['w']>=.93])
  uc=lambda r:r['mk']=='player_receptions@q1' and r['l']==.5 and len(r['L'])>=6 and st.median(r['L'])>=1 and r['dec']>=1.695
  lg('uc rule (1Q catch, usually has one, 1.7x+)',[r for r in P if uc(r)]);lg('uc and worth .93+',[r for r in P if uc(r) and r['w']>=.93]);lg('1Q catch, not uc, worth .93+',[r for r in P if r['mk']=='player_receptions@q1' and r['l']==.5 and not uc(r) and r['w']>=.93]);lg('every other one worth .93+',[r for r in P if not uc(r) and r['w']>=.93])
  lg('1Q catch .5, over in exactly 5 of 10, .93+',[r for r in P if r['mk']=='player_receptions@q1' and r['l']==.5 and r['hh'] is not None and abs(r['hh']-.5)<.01 and r['w']>=.93])
  lg('1Q rush yards 1.5 to 9.5, worth .93+',[r for r in P if r['mk']=='player_rush_yds@q1' and 1<r['l']<10 and r['w']>=.93])
F_='history/history.json'
if os.path.exists(F_):
  z=zipfile.ZipFile(io.BytesIO(unlock(json.load(open(F_)))));R_=[r for n in z.namelist() if 'lines-' in n for r in csv.DictReader(io.StringIO(z.read(n).decode()))];SL=json.loads(z.read('log/slips.json')) if 'log/slips.json' in z.namelist() else []
  print('RECORD lines',len(R_),'days',len({r['date'] for r in R_}),'results',collections.Counter(r['res'] for r in R_).most_common(5))
  def rr(n,q):
    q=[r for r in q if r['res'] not in('','push','void','dnp') and r['fair'] and r['line']]
    h=[]
    for r in q:
      if r['res'] in('over','under'):h.append((r['res']=='over',float(r['fair']),r))
      elif r['res'] in('1','0','1.0','0.0'):h.append((float(r['res'])==1,float(r['fair']),r))
      else:
        try:h.append((float(r['res'])>float(r['line']),float(r['fair']),r))
        except ValueError:pass
    if len(h)<15:return print(f'  {n:50} too few ({len(h)})')
    p=[(y,1/(1.87*float(r['om']))) for y,f,r in h if r['om']];print(f"  {n:50} overs said {100*st.mean(f for _,f,_ in h):4.1f} hit {100*st.mean(y for y,_,_ in h):4.1f} ({len(h)})"+(f" with an Underdog price needs {100*st.mean(b for _,b in p):4.1f} hit {100*st.mean(a for a,_ in p):4.1f} ({len(p)})" if len(p)>=15 else ''))
  for sp in('nfl','nba'):
    q=[r for r in R_ if r['sport']==sp];B3=[r for r in q if (r['books'] or '0').split('.')[0].isdigit() and int(float(r['books']))>=3];E=lambda r:'@' in r['market'];wv=lambda r:float(r['fair'])*float(r['om'])/.5373 if r['om'] and r['fair'] else 0
    print('RECORD',sp);rr('full game, 3+ books',[r for r in B3 if not E(r)]);rr('1Q and 1H, 3+ books',[r for r in B3 if E(r)]);rr('  1Q and 1H, 3+ books, worth .93+',[r for r in B3 if E(r) and wv(r)>=.93]);rr('  1Q and 1H, under 3 books',[r for r in q if E(r) and r not in B3]);rr('  full game, worth .93+',[r for r in B3 if not E(r) and wv(r)>=.93])
  print('RECORD slips by size')
  for sp in('nfl','nba'):
    for z_ in sorted({s['size'] for s in SL}):
      q=[s for s in SL if s['size']==z_ and s['sport']==sp and s.get('res')]
      if q:print(f"  {sp} size {z_}: slips {len(q)} won {sum(s['res']=='won' for s in q)} expected {sum(s['prob'] for s in q):.1f}, 1Q or 1H legs {sum('@' in l['mk'] for s in q for l in s['legs'])} of {sum(len(s['legs']) for s in q)}")
