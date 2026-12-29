"""Test of a limit: one player on at most 2 of the app's main slips a day (his ask, Dec 29, 2026). Graded football days only, leg picking unchanged. Totals only: no names, picks or odds. python capcheck.py"""
import io,csv,json,zipfile,subprocess,collections,random,statistics as st
from common import unlock
subprocess.run(['git','fetch','-q','--depth','1','origin','history'],check=True)
z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(subprocess.run(['git','show','FETCH_HEAD:history.json'],check=True,capture_output=True).stdout))))
SL=json.loads(z.read('log/slips.json'));R=[r for n in z.namelist() if n.startswith('log/lines-') for r in csv.DictReader(io.StringIO(z.read(n).decode())) if r['sport']=='nfl'];print('LK cols',list(R[0]))
D=['2026-12-25','2026-12-26','2026-12-27'];BE=.5373;fl=lambda v:float(v) if v not in('',None) else None
GR=lambda n:'Best' if n<6 else 'Long shot' if n in(9,94,95) else 'Price + Hot' if n in(103,104,105) else 'Game + Players' if n in(203,204,205) else 'Game story'
ORD={3:0,4:1,5:2,103:3,104:4,105:5,203:6,204:7,205:8,9:9,94:10,95:11}
M=[s for s in SL if s['sport']=='nfl' and s['date'] in D and s['size'] in ORD and s['res'] in('won','lost')];M.sort(key=lambda s:(s['date'],ORD[s['size']]))
who=lambda l:l.get('pid') or l['p'];w=lambda l:l['f']*(l['x'] or 0)/BE
P=collections.defaultdict(list)
for r in R:
  if r['date'] not in D or r['res'] in('','void') or not r['line']:continue
  try:l,x,fa,b=float(r['line']),float(r['res']),float(r['fair']),float(r['books'] or 0)
  except ValueError:continue
  if x==l or b<3 or r['market'] in('spreads','totals','h2h'):continue
  for s,c in(('o','om'),('u','um')):
    m=fl(r.get(c))
    if m:P[r['date']].append(dict(p=r.get('player') or r.get('p'),pid=r.get('pid'),t=r.get('team') or r.get('t'),g=r.get('game') or r.get('g'),mk=r['market'],l=l,s=s,f=fa if s=='o' else 1-fa,x=m,r='won' if (x>l)==(s=='o') else 'lost'))
def swap(leg,sl,cnt,cap,date):
  me={who(l) for l in sl if l is not leg};tm=collections.Counter(l['t'] for l in sl if l is not leg);lo,hi=(leg['f']-.04,leg['f']+.04);ea='@' in leg['mk'];td='td' in leg['mk']
  c=[r for r in P[date] if who(r) not in me and who(r)!=who(leg) and cnt[who(r)]<cap and r['s']==leg['s'] and ('@' in r['mk'])==ea and ('td' in r['mk'])==td and lo<=r['f']<=hi and tm[r['t']]==0 and sum(q['mk']==r['mk'] for q in sl if q is not leg)<2]
  return max(c,key=lambda r:(w(r),r['f']),default=None)
def cap_(mode,cap=2):
  out=[];no=0;sw=0
  for d in D:
    cnt=collections.Counter()
    for s in [s for s in M if s['date']==d]:
      L=list(s['legs']);bad=[l for l in L if not l.get('say') and cnt[who(l)]>=cap]
      if bad and mode=='skip':no+=1;continue
      if bad:
        ok=True
        for l in bad:
          n=swap(l,L,cnt,cap,d)
          if not n:ok=False;break
          L[[i for i,q in enumerate(L) if q is l][0]]=n;sw+=1
        if not ok:no+=1;continue
      for l in L:
        if not l.get('say'):cnt[who(l)]+=1
      out.append(dict(s,legs=L))
  return out,no,sw
BASE={3:6.5,4:12,5:20};n_=lambda s:len([l for l in s['legs']])
def pay(s):
  k=BASE.get(n_(s),0)
  for l in s['legs']:k*=l['x'] or .8
  return k
def rep(n,q,no=0,sw=0):
  won=[s for s in q if all(l.get('r') in('won','push','void') for l in s['legs'])];ex=0
  for s in q:
    pr=1
    for l in s['legs']:pr*=l['f']
    ex+=pr
  L=[l for s in q for l in s['legs'] if l.get('r') in('won','lost')];mx=[];bust=[]
  for d in D:
    c=collections.Counter(who(l) for s in q if s['date']==d for l in s['legs'] if not l.get('say'));b=collections.Counter(who(l) for s in q if s['date']==d for l in s['legs'] if l.get('r')=='lost')
    mx.append(max(c.values(),default=0));bust.append(max(b.values(),default=0))
  day=[round(sum(2*pay(s) for s in won if s['date']==d)-2*sum(s['date']==d for s in q),2) for d in D]
  print(f"LK {n}: slips {len(q)} ({[sum(s['date']==d for s in q) for d in D]}), left out {no}, legs swapped {sw} | won {len(won)} expected {ex:.2f} | legs {len(L)} hit {100*st.mean(l['r']=='won' for l in L):.1f} said {100*st.mean(l['f'] for l in L):.1f} worth {st.mean(w(l) for l in L if l['x']):.3f} | most slips one player was on by day {mx}, one missed player {bust} | missed by one {sum(sum(l.get('r')=='lost' for l in s['legs'])==1 for s in q)} | $2 each by day {day} total {sum(day):.2f}")
  # what to expect: every different leg is a coin with the books' chance, the same leg lands the same way on every slip
  rnd=random.Random(3);key=lambda s,l:(s['date'],who(l),l['mk'],l['l'],l['s']);T=[]
  for d in D:
    Q=[([key(s,l) for l in s['legs']],2*pay(s)) for s in q if s['date']==d];K={key(s,l):l['f'] for s in q if s['date']==d for l in s['legs']};o=[]
    for _ in range(40000):
      y={k for k,f in K.items() if rnd.random()<f};h=[a for k,a in Q if all(x in y for x in k)];o.append((len(h),sum(h)-2*len(Q)))
    T.append(o)
  z0=st.mean(sum(x[0]==0 for x in o)/len(o) for o in T);al=[sum(o[i][1] for o in T) for i in range(40000)];s3=sorted(al)
  print(f"LK    replayed 40,000 times: days with no win {100*z0:.0f}%, wins in 3 days {sum(st.mean(x[0] for x in o) for o in T):.2f}, all 3 days empty {100*sum(sum(o[i][0] for o in T)==0 for i in range(40000))/40000:.0f}%, average result ${st.mean(al):.2f} on ${2*len(q)}, normal swing ${st.pstdev(al):.0f}, bad end (1 in 20) ${s3[2000]:.0f}, good end ${s3[-2000]:.0f}, per $1 bet swing {st.pstdev(al)/2/len(q):.2f}")
rep('AS THE APP DID IT',M)
for m in('swap','skip'):q,no,sw=cap_(m);rep(f'LIMIT 2, {m}',q,no,sw)
q,no,sw=cap_('swap',3);rep('LIMIT 3, swap',q,no,sw)
def floor(n,q):
  U={}
  for s in q:
    for l in s['legs']:
      if l.get('r') in('won','lost') and l['x'] and not l.get('say'):U.setdefault((s['date'],who(l),l['mk'],l['l'],l['s']),l)
  L=list(U.values())
  if not L:return
  print(f"LK FLOOR {n}: different legs {len(L)}, worth .97+ {sum(w(l)>=.97 for l in L)}, .95 to .97 {sum(.95<=w(l)<.97 for l in L)}, .93 to .95 {sum(.93<=w(l)<.95 for l in L)}, .90 to .93 {sum(.9<=w(l)<.93 for l in L)}, under .90 {sum(w(l)<.9 for l in L)}, middle {st.median(w(l) for l in L):.3f}")
  for a,b in((.97,9),(.93,.97),(0,.93)):
    x=[l for l in L if a<=w(l)<b]
    if x:print(f"LK     worth {a} to {b}: {len(x)} hit {100*st.mean(l['r']=='won' for l in x):.1f} said {100*st.mean(l['f'] for l in x):.1f} needed {100*st.mean(BE/l['x'] for l in x):.1f}, unders {sum(l['s']=='u' for l in x)}")
floor('all main slips',M);[floor(g,[s for s in M if GR(s['size'])==g]) for g in('Best','Price + Hot','Game + Players','Long shot')]
A=[r for d in D for r in P[d] if '@' not in r['mk'] and 'td' not in r['mk'] and r['x']<1.043]
for s,n in(('o','overs'),('u','unders')):
  x=[r for r in A if r['s']==s and w(r)>=.97];print(f"LK ON THE BOARD those days, worth .97+ {n} (last saved prices): {len(x)} by day {[sum(1 for r in P[d] if r in x) for d in D]}, hit {100*st.mean(r['r']=='won' for r in x) if x else 0:.1f}")
