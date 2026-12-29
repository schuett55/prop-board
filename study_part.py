"""Every number any sportsbook closed at this season, with what happened, for bookadd.py. Uses the top of study.py."""
import os,sys,json,re,math,random,collections,statistics as st
import past
HERE=os.path.dirname(os.path.abspath(__file__));W='studywork';os.makedirs(W+'/cache',exist_ok=True);CDIR=W+'/cache'
sys.argv=['engine.py',W];exec(compile(open(HERE+'/engine.py').read().split('# --- what is needed')[0],'engine.py','exec'));TM=load_nfl()
S=past.load();random.seed(7)
GR={'elabet':'bet99','sevenbet':'bet99','lowvig':'betonlineag','jazzsports':'heritage','ballybet':'betrivers','unibet':'betrivers','courtside':'draftkings'}  # copies count once
POS={v[0]:v[1] for z,v in WHO.items() if z[0]=='nfl'};DAYS=collections.defaultdict(set)
for (s,i),P in PLAY.items():
  for d,x in P.items():DAYS[x[0]].add(d)
ALLOW={}
def rank(m,pos,op,day):  # 1 = gave up the most to that position, from earlier games only, each team 4+ games
  c=(m,pos,day)
  if c not in ALLOW:
    s=collections.Counter()
    for (sp,mk,pid),V in STAT.items():
      if sp!='nfl' or mk!=m or POS.get(pid)!=pos:continue
      P=PLAY.get(('nfl',pid),{})
      for d,v in V.items():
        if d<day and d in P:s[P[d][0]]+=v
    n={t:sum(d<day for d in D) for t,D in DAYS.items()};T=[t for t in n if n[t]>=4];ALLOW[c]={t:i+1 for i,t in enumerate(sorted(T,key=lambda t:-s[t]/n[t]))} if len(T)>=28 else {}
  return ALLOW[c].get(op)

L=[]
for gid,g in S['g'].items():
  if not g.get('r'):continue
  date=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')];P=collections.defaultdict(dict)
  if not A or not H:continue
  for b,mk,p,pt,o,u in g['r']:
    if b=='underdog' or mk.endswith('+') or '@' in mk or mk in('spreads','totals') or 'td' in mk and 'pass' not in mk or o is None or u is None or pt is None or not pt%1:continue
    a,z=ip(o),ip(u)
    if .99<=a+z<1.25 and .2<a/(a+z)<.8:P[key(p),mk,pt].setdefault(b,a/(a+z))
  for (k,mk,pt),v in P.items():
    w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
    if w and date in PLAY.get(('nfl',w[0]),{}):L.append((gid,v,int(STAT.get(('nfl',mk,w[0]),{}).get(date,0)>pt)))
