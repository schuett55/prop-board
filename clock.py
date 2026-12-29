"""Stale book or real price? Measures named before looking. Totals only. python clock.py nba|nfl"""
import sys,io,os,json,contextlib,collections,math,random,statistics as st
SP_=sys.argv[1];sys.argv=['x','nbawork']
import pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
  if SP_=='nba':s=open('nbastudy.py').read();s=s[:s.index('R,E=[],[]')];exec(compile(s,'nbastudy','exec'))
  else:exec(open('study.py').read().split('print(f"Games used')[0])
import clockpull as CP
J=CP.load(SP_);NW=CP.load('news');rnd=random.Random(5)
GRP={'betrivers':'betrivers'};ip_=lambda a:100/(a+100) if a>0 else -a/(-a+100);dec_=lambda a:1+(a/100 if a>0 else 100/-a);lt_=lambda x:math.log(x+.5)
def at_line(pt,q,l,mk):
  if pt==l:return q
  if not .03<q<.97 or abs(lt_(l)-lt_(pt))>=.45:return None
  return 1/(1+math.exp(MVK.get(mk,2)*(lt_(l)-lt_(pt))-math.log(q/(1-q))))
def nv(o,u):
  a,z=ip_(o),ip_(u);return a/(a+z) if 1<=a+z<1.25 else None
B=[]
for gid,g in J.items():
  d=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')]
  M=collections.defaultdict(dict)
  for b,mk,p,seg in g['r']:M[key(p),mk][b]=seg
  for (k,mk),bs in M.items():
    if 'underdog' not in bs or 'td' in mk or 'sack' in mk or len(bs)<4:continue
    if SP_=='nba':pid=k;P=PLAY.get(('nba',k),{})
    else:
      w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
      if not w:continue
      pid=w[0];P=PLAY.get(('nfl',pid),{})
    if d not in P:continue
    B.append(dict(g=gid,d=d,p=pid,mk=mk,a=STAT.get((SP_,mk,pid),{}).get(d,0),tm=P[d][3],t0=pd.Timestamp(g['t']).timestamp(),ud=bs['underdog'],bk={b:[(z[0],z[1],q) for z in s for q in [nv(z[2],z[3])] if q] for b,s in bs.items() if b!='underdog'}))
print('CLK',SP_,'games',len({b['g'] for b in B}),'days',len({b['d'] for b in B}),'bets',len(B),'Underdog changes',sum(len(b['ud'])-1 for b in B),'of them number changes',sum(x[1]!=y[1] for b in B for x,y in zip(b['ud'],b['ud'][1:])))
def last(seg,t):
  z=None
  for s in seg:
    if s[0]<=t:z=s
    else:break
  return z
def look(b,t,l=None):  # what was up at time t: Underdog, and the books' chance at its number
  u=last(b['ud'],t)
  if not u:return None
  l=u[1] if l is None else l;v=[];ages=[];ex=0
  for s in b['bk'].values():
    z=last(s,t)
    if z:
      q=at_line(z[1],z[2],l,b['mk'])
      if q is not None:v.append(q);ages.append(t-z[0]);ex+=z[1]==l
  if len(v)<3:return None
  return dict(t=t,l=l,ua=t-u[0],f=st.median(v),n=len(v),ex=ex,sp=max(v)-min(v),ba=min(ages),bm=st.median(ages),o=dec_(u[2]),u=dec_(u[3]),q=nv(u[2],u[3]) or ip_(u[2])/(ip_(u[2])+ip_(u[3])))
def ci(G,n=400):
  z=[(sum(v),len(v)) for v in G.values() if v];x=sorted((lambda k:sum(a for a,_ in k)/sum(c for _,c in k))(rnd.choices(z,k=len(z))) for _ in range(n));return x[int(.025*n)],x[int(.975*n)-1]
def row(n,q,mn=40):
  if len(q)<mn:return print('CLK',SP_,n,'few',len(q))
  G=collections.defaultdict(list);[G[r['d']].append(r['y']-r['p_']) for r in q];lo,hi=ci(G);x=''
  if 'fc' in q[0]:
    c=[r for r in q if r['fc'] is not None]
    if c:x=f" | books at the end {100*st.mean(r['fc'] for r in c):.1f}"
  print(f"CLK {SP_} {n}: {len(q)} on {len(G)} days, {len({(r['g'],r['p']) for r in q})} players, said {100*st.mean(r['p_'] for r in q):.1f} hit {100*st.mean(r['y'] for r in q):.1f} needed {100*st.mean(1/r['x'] for r in q):.1f} gap {100*st.mean(r['y']-r['p_'] for r in q):+.1f} [{100*lo:+.1f} {100*hi:+.1f}] back {st.mean(r['y']*r['x'] for r in q):.2f}{x}")
# 1 how old the quotes are at set times
for h in(6,3,1,.5):
  v=[z for b in B for z in [look(b,-h*3600)] if z]
  if v:print(f"CLK {SP_} age at {h}h: Underdog's last change {st.median(z['ua'] for z in v)/60:.0f} min ago (middle), the newest book {st.median(z['ba'] for z in v)/60:.0f}, the middle book {st.median(z['bm'] for z in v)/60:.0f}; Underdog newer than every book {100*st.mean(z['ua']<z['ba'] for z in v):.0f}%; too close to call (within 2 min) {100*st.mean(abs(z['ua']-z['ba'])<=120 for z in v):.0f}% ({len(v)})")
# 2 news
NEWS=collections.defaultdict(list);fl={}
for w in('injuries','lineups'):
  for c in NW.get(SP_+w) or []:
    t=pd.Timestamp(c['changed_at']).timestamp();fl[w]=min(fl.get(w,9e18),t);tm=TM.get((c.get('team') or '').split()[-1] if c.get('team') else '',c.get('team_abbr'))
    if w=='injuries' and c['new_status'] in('Out','Doubtful','Available','Questionable') and c['new_status']!=c['old_status']:NEWS[tm].append((t,'inj'))
    if w=='lineups' and c['new_status']=='confirmed' and (c['new_role']=='starter')!=(c['old_role']=='starter'):NEWS[tm].append((t,'line'))
FL=max(fl.values()) if fl else 9e18
def news(b,t,kinds=('inj','line')):a=b['t0']+t;return any(k in kinds and a-1800<=x<=a+600 for x,k in NEWS[b['tm']])
def mates(b,t):return news(b,t)
# 3 every Underdog change: who went first, how fast the books follow
MV_=[]
for b in B:
  for x,y in zip(b['ud'],b['ud'][1:]):
    if not -12*3600<=y[0]<=-900:continue
    if x[1]!=y[1]:s=1 if y[1]>x[1] else -1;kind='number'
    else:
      q0,q1=[ip_(z[2])/(ip_(z[2])+ip_(z[3])) for z in(x,y)]
      if abs(q1-q0)<.015:continue
      s=1 if q1>q0 else -1;kind='multiplier'
    F_=[look(b,y[0]+k*60,y[1]) for k in(-60,-15,-5,0,5,15,30,60) if y[0]+k*60<=0]
    if len(F_)<8 or None in F_:continue
    f=[s*(z['f']-F_[3]['f']) for z in F_];MV_.append(dict(b=b,t=y[0],s=s,kind=kind,f=f,pre=-f[0],post=f[7],nw=news(b,y[0]) if b['t0']-12*3600>FL else None))
for kind in('number','multiplier'):
  for a,z in((-12*3600,-3*3600),(-3*3600,-3600),(-3600,0)):
    q=[m for m in MV_ if m['kind']==kind and a<=m['t']<z]
    if len(q)<40:continue
    c=collections.Counter('both' if m['pre']>=.02 and m['post']>=.02 else 'books first' if m['pre']>=.02 else 'Underdog first' if m['post']>=.02 else 'books never moved with it' for m in q);u=[m for m in q if m['pre']<.02 and m['post']>=.02]
    print(f"CLK {SP_} {kind} changes {a//3600} to {z//3600}h: {len(q)} | "+', '.join(f'{k} {100*v/len(q):.0f}%' for k,v in c.most_common())+f" | books' chance vs the moment it changed at -60 -15 -5 0 5 15 30 60 min: "+' '.join(f'{100*st.mean(m["f"][i] for m in q):+.1f}' for i in range(8))+(f" | when Underdog went first, share of the hour's catch up done by 5 15 30: "+' '.join(f'{100*sum(m["f"][i] for m in u)/sum(m["f"][7] for m in u):.0f}%' for i in(4,5,6))+f' ({len(u)})' if len(u)>=20 else ''))
q=[m for m in MV_ if m['nw'] is not None]
if len(q)>50:
  base=[news(m['b'],-rnd.uniform(900,12*3600)) for m in q for _ in range(3)]
  for n,c in(('all',lambda m:1),('Underdog first',lambda m:m['pre']<.02 and m['post']>=.02),('books first',lambda m:m['pre']>=.02 and m['post']<.02),('books never moved',lambda m:m['pre']<.02 and m['post']<.02)):
    z=[m for m in q if c(m)]
    if z:print(f"CLK {SP_} NEWS on his team within 30 min, {n}: {100*st.mean(m['nw'] for m in z):.0f}% ({len(z)}), at random times {100*st.mean(base):.0f}%, same clock time {100*st.mean(news(dict(m['b'],tm=o['b']['tm']),m['t']) for m in z for o in [rnd.choice(q)]):.0f}% for another team")
# 4 the first time a side looks good: what made it look good, what became of it
OP=[]
for b in B:
  ev=sorted({z[0] for z in b['ud'] if z[0]>=-12*3600}|{z[0] for s in b['bk'].values() for z in s if -12*3600<=z[0]<=0});ut={z[0] for z in b['ud']};pv=None;dn=set();E_=[]
  for t in ev:
    if t>-60:break
    c=look(b,t);E_.append((t,c))
  for i,(t,c) in enumerate(E_):
    if c and pv:
      for sd in 'ou':
        w=(c['f'] if sd=='o' else 1-c['f'])*c[sd];w0=(pv['f'] if sd=='o' else 1-pv['f'])*pv[sd]
        for cut in(1.0,1.04):
          if w>=cut>w0 and (sd,cut) not in dn and b['a']!=c['l']:
            dn.add((sd,cut));p_=c['f'] if sd=='o' else 1-c['f'];x=c[sd];how='open at the start of the game';dur=-t
            for t2,c2 in E_[i+1:]:
              if not c2:continue
              if (c2['f'] if sd=='o' else 1-c2['f'])*c2[sd]<1.0:how='Underdog fixed it' if t2 in ut else 'the books moved';dur=t2-t;break
            f2={k:(lambda z:None if not z else z['f'] if sd=='o' else 1-z['f'])(look(b,t+k*60,c['l'])) if t+k*60<=0 else None for k in(5,15,30,60)};e=look(b,0,c['l'])
            nb=[z[0] for s in b['bk'].values() for z in s if t-120<=z[0]<=t] if t in ut else [z for z in ut if t-120<=z<=t]
            OP.append(dict(c,g=b['g'],d=b['d'],p=b['p'],mk=b['mk'],sd=sd,cut=cut,trig='Underdog' if t in ut else 'books',amb=bool(nb),p_=p_,x=x,w=w,y=int((b['a']>c['l'])==(sd=='o')),how=how,dur=dur,f2=f2,fc=None if not e else e['f'] if sd=='o' else 1-e['f'],nw=news(b,t) if b['t0']-12*3600>FL else None))
    pv=c or pv
for cut in(1.0,1.04):
  for tr in('Underdog','books'):
    q=[r for r in OP if r['cut']==cut and r['trig']==tr];N=f'worth {cut}+ because {tr} moved';row(N,q)
    if len(q)<30:continue
    print(f"CLK {SP_}   {N}: ended by "+', '.join(f"{k} {100*v/len(q):.0f}%" for k,v in collections.Counter(r['how'] for r in q).most_common())+f"; lasted {st.median(r['dur'] for r in q)/60:.0f} min (middle); too close to order {100*st.mean(r['amb'] for r in q):.0f}%; books' chance now, +5 +15 +30 +60: {100*st.mean(r['p_'] for r in q):.1f} "+' '.join(f"{100*st.mean(r['f2'][k]-r['p_'] for r in q if r['f2'][k] is not None):+.1f}" for k in(5,15,30,60)))
    row('  '+N+', order clear',[r for r in q if not r['amb']])
    for s,n in(('o','overs'),('u','unders')):row(f'  {N}, {n}',[r for r in q if r['sd']==s])
    for n,c in(('3h+ out',lambda r:r['t']<-10800),('1 to 3h',lambda r:-10800<=r['t']<-3600),('last hour',lambda r:r['t']>=-3600),('6+ books',lambda r:r['n']>=6),('3 to 5 books',lambda r:r['n']<6),('books within 6 points',lambda r:r['sp']<.06),('books further apart',lambda r:r['sp']>=.06),('news on his team',lambda r:r['nw'] is True),('no news',lambda r:r['nw'] is False),('gone in 5 min',lambda r:r['dur']<300),('still there after 15 min',lambda r:r['dur']>=900)):row(f'  {N}, {n}',[r for r in q if c(r)])
    z=[r for r in q if r['nw'] is not None]
    if len(z)>=30:print(f"CLK {SP_}   {N}: news within 30 min {100*st.mean(r['nw'] for r in z):.0f}% ({len(z)})")
# 5 which sign tells the most, at set times: one row per bet and side
for lo,hi in((1.0,9),(1.04,9),(.95,1.0)):
  S_={}
  for b in B:
    for h in(3,2,1,.5,.25):
      c=look(b,-h*3600)
      if not c:continue
      for sd in 'ou':
        p_=c['f'] if sd=='o' else 1-c['f'];w=p_*c[sd]
        if lo<=w<hi and b['a']!=c['l'] and (b['g'],b['p'],b['mk'],sd) not in S_:S_[b['g'],b['p'],b['mk'],sd]=dict(c,g=b['g'],d=b['d'],p=b['p'],sd=sd,p_=p_,x=c[sd],w=w,y=int((b['a']>c['l'])==(sd=='o')))
  R_=list(S_.values());N=f'at set times, worth {lo} to {hi}';row(N,R_)
  FT=(('Underdog changed last',lambda r:r['ua']<r['ba']),('Underdog changed last, inside an hour',lambda r:r['ua']<r['ba'] and r['ua']<3600),('Underdog old (3h+), a book newer',lambda r:r['ua']>=10800 and r['ba']<r['ua']),('middle book not changed in 2h',lambda r:r['bm']>=7200),('3 to 5 books',lambda r:r['n']<6),('books 6+ points apart',lambda r:r['sp']>=.06),('under 3 books on his number',lambda r:r['ex']<3),('unders',lambda r:r['sd']=='u'))
  for n,c in FT:
    row(f'  {N}, {n}',[r for r in R_ if c(r)],30)
    a,z=[r['y']-r['p_'] for r in R_ if c(r)],[r['y']-r['p_'] for r in R_ if not c(r)]
    if len(a)>=30 and len(z)>=30:
      DD=collections.defaultdict(lambda:[0,0,0,0])
      for r in R_:k=DD[r['d']];j=0 if c(r) else 2;k[j]+=r['y']-r['p_'];k[j+1]+=1
      v=list(DD.values());bs=[]
      for _ in range(400):
        m=[sum(i) for i in zip(*rnd.choices(v,k=len(v)))]
        if m[1] and m[3]:bs.append(m[0]/m[1]-m[2]/m[3])
      bs.sort();print(f"CLK {SP_}     difference with against without: {100*(st.mean(a)-st.mean(z)):+.1f} points [{100*bs[int(.025*len(bs))]:+.1f} {100*bs[int(.975*len(bs))-1]:+.1f}]")
