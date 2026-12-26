"""Which other sports are easiest on Underdog? Grades its own lines and prices in finished games, with the sportsbooks' closing prices next to them. Nothing here reaches the app.
Two requests a game: PropLine's graded results, then the pregame prices. Games are a random pick per sport (sportids.json). Saved locked in the "sports" branch. The log prints totals only."""
import os,sys,json,gzip,random,collections,statistics as st
from concurrent.futures import ThreadPoolExecutor
from common import api,lock,unlock,LEFT,BOOKS
F='research/sports.json';FLOOR=int(os.environ.get('FLOOR') or 1200)
imp=lambda a:100/(a+100) if a>0 else -a/(100-a);FULL=6.5**(1/3)/(1+100/112)  # Underdog's feed calls a standard pick -112, but three of them pay 6.5x
dec=lambda a:(1+(a/100 if a>0 else 100/-a))*FULL
def load():return json.loads(gzip.decompress(unlock(json.load(open(F))))) if os.path.exists(F) else {}
def one(sp,i,t):
  if LEFT[0] is not None and LEFT[0]<=FLOOR:return None
  d=api(f'/sports/{sp}/events/{i}/results',ok404=True,bookmakers='underdog')
  if not d:return dict(t=t,r=[])
  U={};keys=set();V={}
  for b in d.get('bookmakers') or []:
    for m in b['markets']:
      if m.get('period') or m['key'] in('h2h','spreads','totals'):continue
      for o in m['outcomes']:
        if o['name'] in('Over','Under') and o.get('resolution') in('won','lost','push') and o.get('actual_value') is not None:V[(o.get('description') or '').split(' (')[0].lower()+'|'+m['key']]=o['actual_value']
        if o['name'] in('Over','Under') and o.get('resolution') in('won','lost','push') and o.get('point') is not None:U.setdefault((o.get('description') or '',m['key'],o['point']),{})[o['name'][0]]=(o['price'],o['resolution']);keys.add(m['key'])
  B=collections.defaultdict(lambda:collections.defaultdict(dict))
  if U:
    e=api(f'/sports/{sp}/events/{i}/odds',ok404=True,markets=','.join(sorted(keys)),bookmakers=BOOKS.replace('underdog,','')) or {}
    for b in e.get('bookmakers') or []:
      for m in b['markets']:
        if m.get('period') or m.get('last_update','')>t[:16]+'~':continue
        for o in m['outcomes']:
          if o['name'] in('Over','Under') and o.get('point') is not None:B[(o.get('description') or '').split(' (')[0].lower(),m['key'],o['point']][b['key']][o['name'][0]]=o['price']
  R=[]
  for (p,mk,l),x in U.items():
    q=[imp(v['O'])/(imp(v['O'])+imp(v['U'])) for v in B[p.lower(),mk,l].values() if len(v)==2];y=x.get('O') or x.get('U');w=(y[1]=='won')==('O' in x) if y[1]!='push' else None
    if y[1]=='push':w=None
    R.append([p,mk,l,x['O'][0] if 'O' in x else None,x['U'][0] if 'U' in x else None,w,round(st.median(q),4) if q else None,len(q)])
  return dict(t=t,r=R,v=V)
# --- The graded results can carry Underdog's live numbers, posted after the start, so the real test uses the closing prices: the last number and price before the start, Underdog's and the sportsbooks'. One more request a game.
def closing(sp,i,g):
  if LEFT[0] is not None and LEFT[0]<=FLOOR:return None
  d=api(f'/sports/{sp}/events/{i}/odds/closing',ok404=True,bookmakers=BOOKS,markets=','.join(sorted({r[1] for r in g['r']})))
  if not d:return []
  U={};B=collections.defaultdict(lambda:collections.defaultdict(dict));A={}
  for b in d.get('bookmakers') or []:
    for m in b['markets']:
      if m.get('period'):continue
      for o in m['outcomes']:
        if o['name'] not in('Over','Under') or o.get('point') is None or o.get('price') is None:continue
        p=(o.get('description') or '').split(' (')[0].lower()
        if b['key']=='underdog':
          if (m.get('line_type') or 'main')=='main':U.setdefault((p,m['key'],o['point']),{})[o['name'][0]]=o['price']
        else:B[p,m['key'],o['point']][b['key']][o['name'][0]]=o['price']
  return [[p,mk,l,x.get('O'),x.get('U'),sorted(round(imp(v['O'])/(imp(v['O'])+imp(v['U'])),4) for v in B[p,mk,l].values() if len(v)==2)] for (p,mk,l),x in U.items()]
def stats(sp,i):
  d=api(f'/sports/{sp}/events/{i}/stats',ok404=True);return d
def close():
  S=load();W=[(sp,i) for sp,L in json.load(open('sportids.json')).items() for i,t in L if S.get(sp,{}).get(i,{}).get('r') and 'c' not in S[sp][i]];only=[x for x in os.environ.get('ONLY','').split(',') if x]
  W=[w for w in W if not only or w[0] in only];random.seed(2);random.shuffle(W)
  with ThreadPoolExecutor(8) as P:
    for (sp,i),c in zip(W,P.map(lambda a:closing(*a,S[a[0]][a[1]]),W)):
      if c is not None:S[sp][i]['c']=c
  json.dump(lock(gzip.compress(json.dumps(S,separators=(',',':')).encode())),open(F,'w'));print('Closing prices saved',{sp:sum(bool(x.get('c')) for x in g.values()) for sp,g in S.items()},'empty',{sp:sum(x.get('c')==[] for x in g.values()) for sp,g in S.items()},'Requests left',LEFT[0])
def pull():
  S=load();W=[(sp,i,t) for sp,L in json.load(open('sportids.json')).items() for i,t in L if i not in S.get(sp,{})];random.seed(1);random.shuffle(W)
  with ThreadPoolExecutor(8) as P:
    for (sp,i,t),g in zip(W,P.map(lambda a:one(*a),W)):
      if g:S.setdefault(sp,{})[i]=g
  os.makedirs('research',exist_ok=True);json.dump(lock(gzip.compress(json.dumps(S,separators=(',',':')).encode())),open(F,'w'));print('Saved',{sp:(len(g),sum(bool(x['r']) for x in g.values())) for sp,g in S.items()},'Requests left',LEFT[0])
def show(n,Q):
  if len(Q)<25:return
  G=collections.defaultdict(list)
  for q in Q:G[q['i']].append(q['y']*q['d'])
  K=list(G.values());rs=[]
  for _ in range(400):
    c=random.choices(K,k=len(K));rs.append(sum(map(sum,c))/sum(map(len,c)))
  rs.sort();T=sorted({q['t'] for q in Q});h=T[len(T)//2];w=lambda L:sum(q['y']*q['d'] for q in L)/len(L) if L else 0;f=[q['f'] for q in Q if q['f'] is not None]
  print(f"  {n:44.44} n {len(Q):5} games {len(K):3} hit {100*sum(q['y'] for q in Q)/len(Q):.1f} needs {100*st.mean(1/q['d'] for q in Q):.1f}{f' books said {100*st.mean(f):.1f}' if len(f)==len(Q) else ''} worth {w(Q):.2f} [{rs[10]:.2f} to {rs[389]:.2f}] halves {w([q for q in Q if q['t']<h]):.2f} {w([q for q in Q if q['t']>=h]):.2f}")
def ctest():  # closing lines only
  random.seed(5);S=load()
  for sp,g in S.items():
    Q=[];gm=0;miss=0
    for i,x in g.items():
      if not x.get('c'):continue
      gm+=1;K=collections.defaultdict(dict)
      for p,mk,l,o,u,w,f,n in x['r']:
        if w is not None:K[p.split(' (')[0].lower(),mk][l]=w
      for p,mk,l,o,u,q in x['c']:
        k=K.get((p,mk),{});v=(x.get('v') or {}).get(p+'|'+mk)
        w=(v>l if v!=l else None) if v is not None else True if any(a>=l and z for a,z in k.items()) else False if any(a<=l and not z for a,z in k.items()) else None
        if w is None:miss+=1;continue
        f=st.median(q) if q else None
        for s,a,y,z in(('o',o,w,f),('u',u,not w,None if f is None else 1-f)):
          if a:Q.append(dict(i=i,t=x['t'],mk=mk,s=s,d=dec(a),y=y,f=z,n=len(q)))
    if not Q:continue
    O=[q for q in Q if q['s']=='o'];U=[q for q in Q if q['s']=='u'];Z=[q for q in Q if q['f'] is not None];Y=[q for q in Z if q['n']>1]
    print(f"\nCLOSING {sp}: {gm} games, {len(O)/gm:.0f} bets a game, not graded {miss}, same number at 1+ books {100*sum(q['n']>0 for q in O)/max(1,len(O)):.0f}%, 3+ books {100*sum(q['n']>2 for q in O)/max(1,len(O)):.0f}%")
    if Y:print(f"  Books' view, 2+ books: overs {st.mean([q['f']*q['d'] for q in Y if q['s']=='o'] or [0]):.3f} unders {st.mean([q['f']*q['d'] for q in Y if q['s']=='u'] or [0]):.3f}, bets worth 1+ {sum(q['f']*q['d']>=1 for q in Y)/gm:.1f} a game, .96+ {sum(q['f']*q['d']>=.96 for q in Y)/gm:.1f}")
    even=lambda q:1.6<=q['d']<=2.3
    show('all overs',O);show('all unders',U);show('near-even overs',[q for q in O if even(q)]);show('near-even unders',[q for q in U if even(q)])
    for a,b in((0,.9),(.9,.96),(.96,1),(1,9)):show(f'2+ books say worth {a} to {b}',[q for q in Y if a<=q['f']*q['d']<b])
    for mk,c in collections.Counter(q['mk'] for q in O).most_common(8):show(mk+' overs',[q for q in O if q['mk']==mk]);show(mk+' unders',[q for q in U if q['mk']==mk])
def test():
  random.seed(5);S=load()
  for sp,g in S.items():
    Q=[]
    for i,x in g.items():
      for p,mk,l,o,u,w,f,n in x['r']:
        if w is None:continue
        for s,a,y,z in(('o',o,w,f),('u',u,not w,None if f is None else 1-f)):
          if a:Q.append(dict(i=i,t=x['t'],mk=mk,s=s,d=dec(a),y=y,f=z,n=n))
    ev=[len(x['r']) for x in g.values() if x['r']];O=[q for q in Q if q['s']=='o'];U=[q for q in Q if q['s']=='u'];A=[q for q in O if q['f'] is not None]
    print(f"\n{sp}: {len(ev)} games, {round(st.mean(ev)) if ev else 0} bets a game, share with a sportsbook on the same number {100*len(A)/max(1,len(O)):.0f}%, with 3+ {100*sum(q['n']>2 for q in O)/max(1,len(O)):.0f}%")
    if A:print(f"  Books' view: overs worth {st.mean(q['f']*q['d'] for q in A):.3f}, bets worth 1+ {sum(q['f']*q['d']>=1 for q in Q if q['f'] is not None)/len(ev):.1f} a game")
    show('all overs',O);show('all unders',U);Z=[q for q in Q if q['f'] is not None]
    for a,b in((0,.9),(.9,.96),(.96,1),(1,1.05),(1.05,9)):show(f'books say worth {a} to {b}',[q for q in Z if a<=q['f']*q['d']<b])
    show('worth 1+, 2+ books',[q for q in Z if q['f']*q['d']>=1 and q['n']>1]);show('worth 1+, overs',[q for q in Z if q['f']*q['d']>=1 and q['s']=='o']);show('worth 1+, unders',[q for q in Z if q['f']*q['d']>=1 and q['s']=='u'])
    for mk,c in collections.Counter(q['mk'] for q in O).most_common(9):show(mk+' overs',[q for q in O if q['mk']==mk]);show(mk+' unders',[q for q in U if q['mk']==mk])
if __name__=='__main__':
  if 'pull' in sys.argv:pull()
  if 'close' in sys.argv:close()
  ctest()
  if 'all' in sys.argv:test()
