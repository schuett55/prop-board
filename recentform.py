"""Do the last few games do better than the whole season in our live rules? Defense ranks, cold and hot, and the overs penalty by bet type. Dec 28, 2026. Prints totals only. python recentform.py season|month"""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE_+'/check.py').read();assert SRC.count('def everything(tag):')==1
NEW='''
Q0=list(Q)
def uniq(q):  # one entry per bet, averaged over the books that took a turn
  G=collections.defaultdict(list)
  for r in q:G[r['d'],r['g'],r['p'],r['mk']].append(r)
  return [(k[0],k[3],st.mean(r['f'] for r in v),st.mean(r['y'] for r in v)) for k,v in G.items()]
OT_BET=uniq([r for r in Q0 if OV(r)]);OT_BY=collections.defaultdict(list)
for d,m,f,y in OT_BET:OT_BY[d].append((m,f,y))
OT_DAYS=sorted(OT_BY)
def bias(K=200,K0=300,flat=0):  # day -> {market: how far overs run from the books' chance, from earlier days only}
  o={};s=collections.defaultdict(float);n=collections.Counter();S_=N_=0
  for d in OT_DAYS:
    b0=S_/(N_+K0);o[d]=(b0,{} if flat else {m:(s[m]+K*b0)/(n[m]+K) for m in n},N_)
    for m,f,y in OT_BY[d]:s[m]+=y-f;n[m]+=1;S_+=y-f;N_+=1
  o['end']=(S_/(N_+K0),{} if flat else {m:(s[m]+K*S_/(N_+K0))/(n[m]+K) for m in n},N_);return o
def at(o,d,m):
  k=[x for x in OT_DAYS if x<=d];z=o[k[-1]] if k and k[-1]==d else o['end'] if d>OT_DAYS[-1] else o[next((x for x in OT_DAYS if x>=d),'end')];return z[1].get(m.partition('@')[0],z[0]),z[2]
def adj(q,o,c=1):
  R=[]
  for r in q:
    b,n=at(o,r['d'],r['mk']);f=min(.97,max(.03,r['f']+c*(b if OV(r) else -b)));R.append(dict(r,f0=r['f'],f=f,raw=f*r['dec']))
  return R
def usual(r):  # his last 10 before that day
  c=(r['p'],r['mk'],r['d'])
  if c not in OT_UC:
    pl=PLAY.get(('nfl',r['p']),{});V=STAT.get(('nfl',r['mk'],r['p']),{});DS=[z for z in sorted(pl) if z<r['d']][-10:]
    ca=STAT.get(('nfl','player_rush_attempts',r['p']),{});OT_UC[c]=None if len(DS)<4 else (st.mean(V.get(z,0) for z in DS),st.mean(ca.get(z,0) for z in DS[-4:]),st.median(V.get(z,0) for z in DS))
  return OT_UC[c]
OT_UC={}

def everything(tag):
  G=collections.defaultdict(list);[G[r['d'],r['g'],r['p'],r['mk'],r['s']].append(r) for r in Q if '@' not in r['mk']];B=[dict(v[0],f=st.mean(x['f'] for x in v),y=st.mean(x['y'] for x in v),dec=st.mean(x['dec'] for x in v)) for v in G.values()]
  O=[r for r in B if OV(r)];Un=[r for r in B if not OV(r)];OPP_={}
  # what each defense gave up to a position, game by game
  AL=collections.defaultdict(lambda:collections.defaultdict(float));POSN={w[0]:w[1] for k,w in WHO.items() if k[0]=='nfl'};MK=sorted({r['mk'] for r in O if 'kick' not in r['mk'] and 'field' not in r['mk'] and 'extra' not in r['mk'] and 'tackle' not in r['mk'] and 'long' not in r['mk']})
  GD=collections.defaultdict(set)
  for (sp_,pid),pl in list(PLAY.items()):
    if sp_!='nfl' or pid not in POSN:continue
    for d,x in pl.items():
      GD[x[0]].add(d)
      for m in MK:
        v=STAT.get(('nfl',m,pid),{}).get(d,0)
        if v:AL[m,POSN[pid]][x[0],d]+=v
  RKC={}
  def rk(m,pos,day,n,ex=0):  # rank 1 gives up the most, over the last n games (0 all)
    k=(m,pos,day,n,ex)
    if k not in RKC:
      o=[]
      for t,ds in GD.items():
        q=[d for d in sorted(ds) if d<day];q=q[-n:] if n and not ex else q[:-n] if ex else q
        if len(q)>=(min(n,3) if n and not ex else 3):o.append((st.mean(AL[m,pos].get((t,d),0) for d in q),t))
      o.sort(reverse=True);RKC[k]={t:i+1 for i,(v,t) in enumerate(o)} if len(o)>=28 else {}
    return RKC[k]
  op=lambda r:PLAY['nfl',r['p']][r['d']][0]
  FAM={'rushing (yards, attempts)':{'player_rush_yds','player_rush_attempts'},'catches':{'player_receptions'},'receiving yards':{'player_reception_yds'},'passing':{'player_pass_yds','player_pass_attempts','player_pass_completions'}}
  print('RECENT defense ranks')
  for fn,ms in FAM.items():
    for n in(0,3,4,5,6,8):
      f=lambda r,n=n:rk(r['mk'],r['pos'],r['d'],n).get(op(r))
      lab='season' if not n else f'last {n}'
      for side,q0 in(('over',O),('under',Un)):
        q=[(f(r),r) for r in q0 if r['mk'] in ms];q=[(v,r) for v,r in q if v]
        legs(f'DEF {fn} {side}, toughest 8 by {lab}',[r for v,r in q if v>=25]);legs(f'DEF {fn} {side}, easiest 8 by {lab}',[r for v,r in q if v<=8])
  for fn,ms in FAM.items():
    q=[(rk(r['mk'],r['pos'],r['d'],0).get(op(r)),rk(r['mk'],r['pos'],r['d'],4).get(op(r)),r) for r in O if r['mk'] in ms];q=[x for x in q if x[0] and x[1]]
    legs(f'BOTH {fn} over, tough season AND last 4',[r for a,b,r in q if a>=25 and b>=25]);legs(f'BOTH {fn} over, tough season, NOT lately',[r for a,b,r in q if a>=25 and b<20]);legs(f'BOTH {fn} over, tough lately only',[r for a,b,r in q if a<20 and b>=25]);legs(f'BOTH {fn} over, easy lately only',[r for a,b,r in q if a>13 and b<=8])
  print('RECENT his own last few games')
  def last(r,n):
    pl=PLAY['nfl',r['p']];V=STAT.get(('nfl',r['mk'],r['p']),{});q=[V.get(d,0) for d in sorted(pl) if d<r['d']][-n:];return q if len(q)==n else None
  for fn,ms in list(FAM.items())+[('kickers',{'player_kicking_points','player_field_goals_made'})]:
    q=[(last(r,5),r) for r in O if r['mk'] in ms];q=[(v,r) for v,r in q if v]
    for nm,c in(('over in all of his last 3',lambda v,l:min(v[-3:])>l),('over in none of his last 3',lambda v,l:max(v[-3:])<l),('over in 4+ of 5',lambda v,l:sum(x>l for x in v)>=4),('over in 0 or 1 of 5',lambda v,l:sum(x>l for x in v)<=1),('last 3 average 20%+ over the line',lambda v,l:st.mean(v[-3:])>=1.2*l),('last 3 average 20%+ under it',lambda v,l:st.mean(v[-3:])<=.8*l)):legs(f'FORM {fn} over, {nm}',[r for v,r in q if c(v,r['l'])])
  print('RECENT overs penalty, how well each way of learning it fits the next day (lower is better)')
  dy=sorted({r['d'] for r in O});ll=lambda f,y:-(y*math.log(min(.98,max(.02,f)))+(1-y)*math.log(1-min(.98,max(.02,f))));H=uniq([r for r in Q0 if OV(r)])
  for nm,win,K in(('none',None,0),('whole season',999,200),('last 6 weeks',42,200),('last 4 weeks',28,200),('last 3 weeks',21,200),('last 4 weeks, trusts it more',28,80)):
    L=[]
    for d in dy[int(len(dy)*.3):]:
      if win is None:z=lambda m:0
      else:
        T=pd.Timestamp(d);q=[x for x in H if x[0]<d and (T-pd.Timestamp(x[0])).days<=win];b0=sum(y-f for _,_,f,y in q)/(len(q)+300);s_=collections.defaultdict(float);n_=collections.Counter()
        for _,m,f,y in q:s_[m]+=y-f;n_[m]+=1
        z=lambda m,s_=s_,n_=n_,b0=b0,K=K:(s_[m]+K*b0)/(n_[m]+K)
      L+=[ll(r['f']+z(r['mk']),r['y']) for r in O if r['d']==d]
    print(f'  PENALTY {nm:30} {st.mean(L):.5f} on {len(L)} overs')
  sys.exit()
def everything_old(tag):'''
exec(compile(SRC.replace('def everything(tag):',NEW),'check.py','exec'))
