"""Was Underdog out of step at any moment? Pulls the sportsbooks' numbers over time for the games hist.py saved (one request a game, Hobby plan), then grades Underdog's number whenever it sat apart from theirs. Prints totals only.
Saved locked in the "past" branch as bk.json: {game: [[player, bet, book, [[hours before kickoff, number, over chance],...]],...]}"""
import os,sys,json,gzip,time
from datetime import datetime
from common import api,lock,unlock,LEFT,BOOKS
F=os.environ.get('BK_STATE','past/bk.json');FLOOR=int(os.environ.get('FLOOR') or 1500)
T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'));ip=lambda a:100/(a+100) if a>0 else -a/(-a+100)
def compact(d):
  t0=T(d['commence_time']);R=[]
  for b in d.get('bookmakers') or []:
    if b['key']=='underdog':continue
    O={}
    for m in b['markets']:
      if m.get('period') not in(None,'q1','h1') or (m.get('line_type') or 'main')!='main':continue
      mk=m['key']+(f"@{m['period']}" if m.get('period') else '')
      for o in m['outcomes']:
        if o['name'] not in('Over','Under'):continue
        for s in o.get('snapshots') or []:
          h=(t0-T(s['recorded_at'])).total_seconds()/3600
          if s.get('point') is None or s.get('price') is None or h<-.02:continue
          O.setdefault((o.get('description') or '',mk),{}).setdefault(round(h,2),{}).setdefault(s['point'],{})[o['name'][0]]=s['price']
    for (p,mk),S in O.items():
      seg=[];have={}
      for h in sorted(S,reverse=True):
        for pt,x in S[h].items():have.setdefault(pt,{}).update(x)
        c=[(abs(q-.5),pt,q) for pt in S[h] for x in [have[pt]] if 'O' in x and 'U' in x for q in [ip(x['O'])/(ip(x['O'])+ip(x['U']))] if .4<=q<=.6]
        if c and (not seg or seg[-1][1]!=min(c)[1] or abs(seg[-1][2]-min(c)[2])>=.01):seg.append([h,min(c)[1],round(min(c)[2],3)])
      if seg:R.append([p,mk,b['key'],seg])
  return R
def load():return json.loads(gzip.decompress(unlock(json.load(open(F))))) if os.path.exists(F) else {}
def pull():
  import hist
  from concurrent.futures import ThreadPoolExecutor
  U=hist.load()['g'];S=load();n=e=0;t=time.time()
  def one(i):  # eight at a time: each game takes PropLine half a minute or more
    if time.time()-t>2000 or (LEFT[0] is not None and LEFT[0]<=FLOOR):return i,None
    d=api(f'/sports/football_nfl/events/{i}/odds/history',ok404=True,bookmakers=BOOKS.replace('underdog,',''),markets=hist.MK,period='all',changes_only='true');return i,compact(d) if d else []
  with ThreadPoolExecutor(8) as P:
    for i,c in P.map(one,[i for i in U if i not in S]):
      if c is None:continue
      n+=1;e+=not c
      if c:S[i]=c
  print('Minutes',round((time.time()-t)/60,1))
  os.makedirs(os.path.dirname(F) or '.',exist_ok=True);json.dump(lock(gzip.compress(json.dumps(S,separators=(',',':')).encode())),open(F,'w'))
  print(f"Sportsbook history: pulled {n}, empty {e}, saved {len(S)} games, {sum(map(len,S.values()))} lines, {sum(len(x[3]) for g in S.values() for x in g)} changes. Requests left {LEFT[0]}")
def test():
  K=load()  # before the next line, which reuses some of these names
  exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'moves.py')).read().split("print('Games',len(U)")[0],globals())
  BK=collections.defaultdict(list)
  for g,R in K.items():
    for p,mk,b,seg in R:BK[g,key(p),mk].append((GR.get(b,b),seg))
  NM={(gid,WHO[('nfl',key(p),t)][0],mk):key(p) for gid,g in U.items() for p,mk,_ in g['r'] for t in(TM.get(g['a'].split()[-1]),TM.get(g['h'].split()[-1])) if ('nfl',key(p),t) in WHO}
  def at(seg,h):  # what a book had h hours before kickoff
    z=None
    for s in seg:
      if s[0]>=h:z=s
      else:break
    return z
  Q=[]  # one row each time Underdog went out of step: how many books, how far, how long it lasted, what the number was before
  for x in X:
    B=BK.get((x['g'],NM.get((x['g'],x['p'],x['mk'])),x['mk']))
    if not B or 'td' in x['mk']:continue
    s=x['seg'];ev=sorted({z[0] for z in s}|{z[0] for _,q in B for z in q if z[0]<=s[0][0]},reverse=True);on={}
    for j,h in enumerate(ev):
      i=max((i for i,z in enumerate(s) if z[0]>=h),default=None)
      if i is None:continue
      l=s[i][1];N={}
      for b,q in B:
        z=at(q,h)
        if z:N[b]=z[1]
      v=list(N.values());nx=ev[j+1] if j+1<len(ev) else 0
      for sd in 'ou':
        ok=len(v)>=1 and (min(v)>l if sd=='o' else max(v)<l)
        if ok:
          m=st.median(v);gap=abs(m-l)/max(1,m,l) if sd=='u' else (m-l)/max(1,m)
          y=on.get(sd)
          if y is None:on[sd]=y=dict(x=x,i=i,sd=sd,h=h,n=len(v),gap=gap,step=gap,dur=0,l=l,prev=s[i-1][1] if i else None,ud=s[i][0]==h and i>0,mv=0);Q.append(y)
          y['dur']+=h-nx;y['n']=max(y['n'],len(v)) if y['dur']<.25 else y['n'];y['gap']=max(y['gap'],gap) if y['dur']<.25 else y['gap']
        else:on.pop(sd,None)
  R=lambda q:(lambda r:r and dict(r,g=q['x']['g']))(rec(q['x'],q['i'],q['sd']))
  one=lambda L:list({(q['x']['g'],q['x']['p'],q['x']['mk'],q['sd']):q for q in sorted(L,key=lambda q:q['h'])}.values())  # the first time only, one per bet
  FGQ=[q for q in Q if '@' not in q['x']['mk']];EQ=[q for q in Q if '@' in q['x']['mk']]
  print('Games',len(K),'times Underdog was out of step: full game',len(FGQ),'early',len(EQ),'| split at',CUT)
  for lab,Z,NB in(('full game',FGQ,(2,3,4)),('early',EQ,(1,2,3))):
    print(f'\n{lab.upper()}: the moment it went out of step, first time per bet')
    for sd,w in(('o','Underdog low, over'),('u','Underdog high, under')):
      for nb in NB:
        for g in(0,.1,.2,.3):
          L=one([q for q in Z if q['sd']==sd and q['n']>=nb and q['gap']>=g]);sv(f'{w}, {nb}+ books, gap {int(g*100)}%+',[R(q) for q in L],25)
    A=[q for q in Z if q['sd']=='o' and q['n']>=NB[1] and q['gap']>=.1];print(f'{NB[1]}+ books, 10%+, low:',len(A),'times,',f"{len(A)/max(1,len(K)):.1f} a game" )
    if A:
      D=sorted(q['dur'] for q in A);print('  lasted (hours): quarter under',round(D[len(D)//4],2),'half under',round(D[len(D)//2],2),'| gone within 5 min',f"{100*sum(d<.084 for d in D)/len(D):.0f}%",'15 min',f"{100*sum(d<.25 for d in D)/len(D):.0f}%",'1 hour',f"{100*sum(d<1 for d in D)/len(D):.0f}%")
      sv('  gone within an hour',[R(q) for q in one([q for q in A if q['dur']<1])],25);sv('  lasted an hour or more',[R(q) for q in one([q for q in A if q['dur']>=1])],25)
      sv('  Underdog moved, books did not',[R(q) for q in one([q for q in A if q['ud']])],25);sv('  the books moved, Underdog late',[R(q) for q in one([q for q in A if not q['ud'] and q['h']<q['x']['seg'][0][0]])],25)
      for a,b,w in((0,3,'last 3 hours'),(3,12,'3 to 12 hours before'),(12,48,'12 to 48 hours before'),(48,999,'earlier')):sv('  '+w,[R(q) for q in one([q for q in A if a<=q['h']<b])],25)
      for m in sorted({q['x']['mk'] for q in A}):sv('  '+LB(m),[R(q) for q in one([q for q in A if q['x']['mk']==m])],25)
if __name__=='__main__':
  if 'pull' in sys.argv:pull()
  else:test()
