"""Read only (his ask, Dec 29, 2026): graded Record totals for football, how long the screen shows slips that are not graded, and gaps() alerts against low() on the page. Totals only."""
import os,io,re,csv,json,zipfile,subprocess,collections,statistics as st,random,bisect
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
from common import unlock,api,BOOKS,LEFT
CT=ZoneInfo('America/Chicago');ET=ZoneInfo('America/New_York');rnd=random.Random(2);T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00')).timestamp();day=lambda t:datetime.fromtimestamp(t,ET).strftime('%Y-%m-%d')
def git(*a):return subprocess.run(['git',*a],check=True,capture_output=True).stdout
def br(b,f):git('fetch','-q','--depth','1','origin',b);return unlock(json.loads(git('show','FETCH_HEAD:'+f)))
Z=zipfile.ZipFile(io.BytesIO(br('history','history.json')));SL=json.loads(Z.read('log/slips.json'));CLV=json.loads(Z.read('log/clv.json'));LG=[r for n in Z.namelist() if n.startswith('log/lines-') for r in csv.DictReader(io.StringIO(Z.read(n).decode()))]
GM={(r['date'],r['pid']):r['game'] for r in LG if r['pid']};TMG={(r['date'],r['team']):r['game'] for r in LG}
gm=lambda s,l:GM.get((s['date'],l.get('pid'))) or TMG.get((s['date'],l['t']),l['t'])
kind=lambda s:'Best' if s['size']<9 else 'Hail Mary' if s['size'] in(9,94,95) else 'Price + Hot' if s['size']<200 else 'Game + Players' if s['size']<300 else 'Shuffle' if s['size']<400 else 'Game story'
N=[s for s in SL if s['sport']=='nfl'];print('LKN football slips saved',len(N),'graded',sum(bool(s['res']) for s in N),'days graded',len({s['date'] for s in N if s['res']}),'first',min(s['date'] for s in N),'last',max(s['date'] for s in N if s['res']))
AL={(e['d'],e['pid'],e['mk'],float(e['l'])):e for e in CLV if e['s']=='nfl' and e['c']>1 and e['k'] in('all','best','good','goodb')}
def line(n,Q):
  D=[s for s in Q if s['res'] in('won','lost')]
  if not D:return print(f'LKN {n}: saved {len(Q)}, none graded')
  L=[(s['date'],l) for s in D for l in s['legs'] if l.get('r') in('won','lost')];U={(d,l.get('pid') or l['p'],l['mk'],l['l'],l['s']):l for d,l in L};h=[(l['r']=='won',l['f']) for l in U.values()];C=[]
  for (d,i,mk,ln,sd),l in U.items():
    e=AL.get((d,i,mk,float(ln)))
    if e and e['f1'] is not None:C.append((e['f1']-e['f0'])*(1 if sd=='o' else -1))
  sh=sum(len({gm(s,l) for l in s['legs']})<len(s['legs']) for s in D)
  print(f"LKN {n}: graded {len(D)} on {len({s['date'] for s in D})} days, won {sum(s['res']=='won' for s in D)}, expected {sum(s['prob'] for s in D):.2f}, back per $1 {st.mean((s['ret'] or 0)/2 for s in D):.2f}, voided {sum(s['res'] not in('won','lost','') for s in Q)} | legs {len(L)} hit {sum(l['r']=='won' for _,l in L)}, different legs {len(h)} hit {sum(a for a,_ in h)} ({100*st.mean(a for a,_ in h):.1f}%) expected {sum(b for _,b in h):.1f} ({100*st.mean(b for _,b in h):.1f}%) | CLV on {len(C)} legs {100*st.mean(C) if C else 0:+.2f} points, better {sum(c>=.0095 for c in C)}, worse {sum(c<=-.0095 for c in C)} | with two legs from one game {sh}")
B=[s for s in N if kind(s)=='Best' and s['size'] in(3,4,5)];X=lambda s:len({gm(s,l) for l in s['legs']})==len(s['legs'])
line('Game story all',[s for s in N if kind(s)=='Game story'])
for z in(3,4,5):line(f'Game story {z}',[s for s in N if s['size']==400+z])
line('Best 3 to 5, every leg a different game',[s for s in B if X(s)])
for z in(3,4,5):line(f'Best {z}, different games',[s for s in B if X(s) and s['size']==z])
line('Best 3 to 5, a game shared',[s for s in B if not X(s)])
for k in('Shuffle','Price + Hot','Game + Players','Hail Mary'):line(k,[s for s in N if kind(s)==k and s['size']!=302])
SH=[s for s in N if kind(s)=='Shuffle' and s['size']!=302];line('Shuffle, different games',[s for s in SH if X(s)])
st_=[s for s in N if kind(s)=='Game story'];same=[s for s in B if s['date'] in {q['date'] for q in st_ if q['res']}];line('Best 3 to 5 on Game story days',same);print('LKN Game story quoted payout after our cut',[round(s['pay'],2) for s in st_ if s['size']==403 and s['res']])
# --- how long the screen shows something that is not graded
TIP=collections.defaultdict(set)
for sp,k in(('nfl','football_nfl'),('nba','basketball_nba')):
  for x in api(f'/sports/{k}/scores',ok404=True,days_from=14) or []:TIP[sp,day(T(x['commence_time']))].add(T(x['commence_time']))
for sp in('nfl','nba'):
  R=[];one=0
  for s in SL:
    if s['sport']!=sp or s['size'] not in(3,4,5) or not s['res'] or (sp,s['date']) not in TIP:continue
    P=sorted(TIP[sp,s['date']]);t0=T(s['t0']);d0=datetime.fromtimestamp(P[0],CT).replace(hour=8,minute=7,second=0).timestamp();a=max(0,P[-1]-t0)/3600;b=max(.01,(P[-1]-d0)/3600);one+=a==0;R.append((s['date'],s['size'],a,b))
  if R:print(f"LKN SCREEN {sp}: graded Best slips {len(R)} on {len({r[0] for r in R})} days, the last game starts after the slip's first leg on {sum(r[2]>0 for r in R)}, hours between {st.mean(r[2] for r in R):.1f} on average, {100*sum(r[2] for r in R)/sum(r[3] for r in R):.0f}% of the time from the first board to the last start")
  q=[s for s in SL if s['sport']==sp and kind(s)=='Shuffle' and s['res']];b=[s for s in SL if s['sport']==sp and s['size'] in(3,4,5) and s['res']];print(f"LKN SHUFFLES {sp}: graded {len(q)} next to {len(b)} main, in injury alerts 0")
print('LKN requests left',LEFT[0])
# --- real alerts: only the last day is kept
S=json.loads(br('news','news.json'));lo=S.get('low') or {};print('LKN last day of line alerts kept:',lo.get('d'),'buzzes',lo.get('n'),'lines',len(lo.get('sent') or {}))
c=collections.Counter(r['date'] for r in LG if r['sport']=='nfl' and r.get('lo')=='1');print('LKN lines the page list had at the last board, by day',dict(sorted(c.items())))
# --- replay both rules on saved prices
import hist,offs
U=hist.load()['g'];K=offs.load();exec(re.search(r"^LOWS=\{.*$",open('news.py').read(),re.M)[0]) if 0 else None
src=open('news.py').read();NAME=dict(eval(re.search(r'^NAME=(dict\(.*\))$',src,re.M)[1]));LOWS={a+b for a in list(NAME)[:4] for b in('','@q1','@h1')}|set(NAME)
nk=lambda x:re.sub('[^a-z]','',re.sub(r' (jr|sr|ii|iii|iv|v)\.?$','',re.sub(r' \([A-Z]+\)$','',x or '').lower()))
def at(seg,h):
  z=None
  for s in seg:
    if s[0]>=h-1e-9:z=s
    else:break
  return z
GR={}
E=[]
for gid,g in U.items():
  if gid not in K or not g.get('t'):continue
  t0=T(g['t']);BK=collections.defaultdict(dict)
  for p,mk,b,seg in K[gid]:BK[nk(p),mk][b]=seg
  for p,mk,seg in g['r']:
    if mk not in LOWS or (nk(p),mk) not in BK:continue
    bk=BK[nk(p),mk];e='@' in mk;ch=sorted({s[0] for s in seg}|{s[0] for v in bk.values() for s in v}|{3.0},reverse=True)
    def state(h,seg=seg,bk=bk):
      u=at(seg,h)
      if not u or u[4] is None and u[2] is None:return None
      n=[z[1] for v in bk.values() for z in [at(v,h)] if z];return (u[1],n)
    was=None;sent=1e9
    grid=sorted({t0-h*3600-((t0-h*3600)%300)+300 for h in ch if .02<h<48})
    for t in grid:
      h=(t0-t)/3600
      if not .017<h<48:continue
      x=state(h);hr=datetime.fromtimestamp(t,CT).hour
      if not x:was=None;continue
      pt,n=x;z=st.median(n) if n else 0;w=was;was=(pt,z)
      if not n or min(n)<=pt or hr<8 or hr>=22:continue
      big=(z-pt)>=(.3 if e else .1)*max(1,z)
      if e:y=1 if big else 0
      else:y=2 if len(n)>=3 and big and (h<3 or w and w[0]==pt and w[1]<z and w[1]-pt<.1*max(1,w[1])) else 0
      if y and pt<sent:sent=pt;E.append(dict(t=t,h=h,e=e,l=pt,gid=gid,st=state,t0=t0,gap=(z-pt)/max(1,z),n=len(n)))
def low(x,tb,l):  # would the page list it on a board made at tb
  h=(x['t0']-tb)/3600
  if h<=0:return 'game started'
  s=x['st'](h)
  if not s or s[0]!=l:return 'number changed'
  pt,n=s
  if len(n)<(1 if x['e'] else 3) or min(n)<=pt or st.median(n)-pt<(.3 if x['e'] else .1)*max(1,st.median(n)):return 'gap closed'
  return 'listed' if x['e'] or h<=3 else 'more than 3 hours out'
E.sort(key=lambda x:x['t']);BZ=[];cap=collections.Counter();redo=-1e9
for t in sorted({x['t'] for x in E}):
  d=str(datetime.fromtimestamp(t,CT).date())
  if cap[d]>=5:continue
  cap[d]+=1;q=sorted([x for x in E if x['t']==t],key=lambda x:-x['gap']);tb=t+180 if t-redo>=1500 else None
  if tb:redo=t
  else:
    n=datetime.fromtimestamp(t,CT);tb=t-(t%3600)+7*60;tb+=3600*(tb<=t);tb+=120
  BZ.append((t,q,tb))
R=[low(x,tb,x['l']) for t,q,tb in BZ for x in q];RT=[('early' if x['e'] else 'full',low(x,tb,x['l'])) for t,q,tb in BZ for x in q]
print(f"LKN REPLAY games {len({x['gid'] for x in E})}, days {len(cap)}, buzzes {len(BZ)}, lines in them {len(R)}: what the page list would show on the next board",dict(collections.Counter(R)))
print('LKN   early lines',dict(collections.Counter(b for a,b in RT if a=='early')),'full game',dict(collections.Counter(b for a,b in RT if a=='full')))
print('LKN   buzzes where none of the lines would be listed',sum(all(low(x,tb,x['l'])!='listed' for x in q) for t,q,tb in BZ),'some',sum(0<sum(low(x,tb,x['l'])=='listed' for x in q)<len(q) for t,q,tb in BZ),'because of the 3 hour rule only',sum(all(low(x,tb,x['l'])=='more than 3 hours out' for x in q) for t,q,tb in BZ));print('LKN   CHECK every alerted line shows its own number at the buzz',all((x['st']((x['t0']-t)/3600) or [None])[0]==x['l'] for t,q,tb in BZ for x in q));w=[(tb-t)/60 for t,q,tb in BZ];print('LKN   minutes to the next board: 3 or less on',sum(z<=3.1 for z in w),'of',len(w),'longest',round(max(w)))
print('LKN   lines with a board already up at the buzz (no wait)',dict(collections.Counter(low(x,t,x['l']) for t,q,tb in BZ for x in q)))
# book price sums between the two limits, on the board now
ip=lambda a:100/(a+100) if a>0 else -a/(100-a);v=collections.Counter()
for g in api('/sports/football_nfl/odds',ok404=True,markets=','.join(NAME),bookmakers=BOOKS,period='all') or []:
  for b in g['bookmakers']:
    if b['key']=='underdog':continue
    for m in b['markets']:
      if m.get('suspended_at') or (m.get('line_type') or 'main')!='main' or m['key']+(f"@{m['period']}" if m.get('period') else '') not in LOWS:continue
      x=collections.defaultdict(dict)
      for o in m['outcomes']:
        if o['name'] in('Over','Under') and o.get('point') is not None:x[o.get('description'),o['point']][o['name']]=ip(o['price'])
      for q in x.values():
        if len(q)==2:s=sum(q.values());v['both' if 1<=s<1.2 else 'gaps only' if 1.2<=s<1.25 else 'neither']+=1
print('LKN SUM LIMIT football two sided lines now',dict(v),'left',LEFT[0])
