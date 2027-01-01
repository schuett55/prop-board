"""Who moved? The forward test. The rules are in METHOD.md, frozen Dec 29, 2026. python movestudy.py discovery | collect | report"""
import sys,io,os,json,gzip,contextlib,collections,math,random,hashlib,time,statistics as st
MODE,SP_=sys.argv[1],(sys.argv[2] if len(sys.argv)>2 else '');sys.argv=['x','nbawork']
import pandas as pd
from common import lock,unlock
START='2026-12-30';LOOKS=(4,3,2,1,.5,.25)
HERE=os.path.dirname(os.path.abspath(__file__));SRC=open(os.path.abspath(__file__)).read()
FP=hashlib.sha256((SRC+open(HERE+'/METHOD.md').read().split('## Changes')[0]+open(HERE+'/udmap.json').read()).encode()).hexdigest()[:12]
ip_=lambda a:100/(a+100) if a>0 else -a/(-a+100);dec_=lambda a:1+(a/100 if a>0 else 100/-a);lt_=lambda x:math.log(x+.5)
MV_K={'player_rush_yds':1.5,'player_rush_attempts':2.25,'player_pass_attempts':3.75,'player_pass_completions':3,'player_pass_yds':4,'player_reception_yds':1,'player_receptions':2.75,'player_rush_reception_yds':.75,'player_reception_longest':.75,'player_points_rebounds':2.5,'player_points_rebounds_assists':3,'player_points_assists':2.5,'player_assists':2.25,'player_rebounds':2.25,'player_points':1.75,'player_threes':2.25,'player_rebounds_assists':3.25}
UM={k:sorted((ip_(int(a)),v) for a,v in m.items() if v) for k,m in json.load(open(HERE+'/udmap.json')).items()}
def slip(o,u,s):  # our estimate of what the leg pays on a slip, 1x = 1.87
  q=ip_(o)/(ip_(o)+ip_(u));return 1.87 if abs(q-.5)<=.0225 else 1.87*min(UM[s],key=lambda z:abs(z[0]-ip_(o if s=='o' else u)))[1]
def at_line(pt,q,l,mk):
  if pt==l:return q
  if not .03<q<.97 or abs(lt_(l)-lt_(pt))>=.45:return None
  return 1/(1+math.exp(MV_K.get(mk,2)*(lt_(l)-lt_(pt))-math.log(q/(1-q))))
def nv(o,u):
  a,z=ip_(o),ip_(u);return a/(a+z) if 1<=a+z<1.25 else None
def last(seg,t):
  z=None
  for s in seg:
    if s[0]<=t:z=s
    else:break
  return z
def swapped(seg,t):  # on a number and price it already showed 1 to 3 hours before
  z=last(seg,t)
  if not z:return False
  for i,s in enumerate(seg):
    e=seg[i+1][0] if i+1<len(seg) else 1e9
    if s[0]<=t-3600 and e>t-10800 and s[1]==z[1] and abs(s[2]-z[2])<=.01:return True
  return False
def value(seg,t,l,mk):z=last(seg,t);return None if not z else at_line(z[1],z[2],l,mk)
def books_at(b,t,l,now,sw):  # the books' middle chance at number l at time t. A book that only swapped back counts as unchanged
  v=[q for n,s in b['bk'].items() for q in [value(s,now if n in sw else t,l,b['mk'])] if q is not None];return st.median(v) if len(v)>=3 else None
def group(b,t,l):
  u=b['ud'];sw={n for n,s in b['bk'].items() if swapped(s,t)};su=swapped(u,t);un=value(u,t,l,b['mk']);bn=books_at(b,t,l,t,sw)
  U=[value(u,t-60*k,l,b['mk']) for k in(15,30,45,60)];K=[books_at(b,t-60*k,l,t,sw) for k in(15,30,45,60)]
  if un is None or bn is None or None in K or (None in U and not su):return 'uncertain',None,None
  um=not su and max(abs(x-un) for x in U)>=.03;bm=max(abs(x-bn) for x in K)>=.02;ut=kt=None
  if um:  # the moment it last came from 3 points away
    for s in reversed(u):
      if s[0]<=t and s[0]>t-3600:
        q=value(u,s[0]-1,l,b['mk'])
        if q is not None and abs(q-un)>=.03:ut=s[0];break
  if bm:
    for x in sorted({s[0] for n,q in b['bk'].items() if n not in sw for s in q if t-3600<s[0]<=t},reverse=True):
      q=books_at(b,x-1,l,t,sw)
      if q is not None and abs(q-bn)>=.02:kt=x;break
  if (um and ut is None) or (bm and kt is None):return 'uncertain',ut,kt
  if um and bm:return ('uncertain' if abs(ut-kt)<=120 else 'both'),ut,kt
  if um:return ('uncertain' if t-ut<=120 else 'Underdog only'),ut,kt
  if bm:return ('uncertain' if t-kt<=120 else 'books only'),ut,kt
  return 'neither',ut,kt
def up(b,t,l,s):  # was Underdog's line really there? None when the feed did not say (the old sample)
  if b.get('seen') is None:return None
  return not any(a-30<=t<z for a,z in b['pulled']) and b['seen'].get((l,s),-1e9)>=t
def stays(b,t,s):  # minutes the same number and payout stayed up
  u=last(b['raw'],t);i=2 if s=='o' else 3
  for z in b['raw']:
    if z[0]>t and (z[1]!=u[1] or z[i]!=u[i]):return round((z[0]-t)/60,1)
  return round(-t/60,1)
def pick(b):  # the first look where a side is good enough, once per prop
  for h in LOOKS:
    t=-int(h*3600);u=last(b['raw'],t)
    if not u:continue
    l=u[1];v=[(q,z[1]==l) for s in b['bk'].values() for z in [last(s,t)] if z for q in [at_line(z[1],z[2],l,b['mk'])] if q is not None]
    if len(v)<3:continue
    f=st.median(q for q,_ in v);w,s=max((f*dec_(u[2]),'o'),((1-f)*dec_(u[3]),'u'))
    if w<1:continue
    g,ut,kt=group(b,t,l);ok=up(b,t,l,s);g='uncertain' if ok is False else g;e=[q for x in b['bk'].values() for z in [last(x,0)] if z for q in [at_line(z[1],z[2],l,b['mk'])] if q is not None];c=st.median(e) if len(e)>=3 else None;ue=last(b['raw'],0);x=dec_(u[2] if s=='o' else u[3]);sx=slip(u[2],u[3],s);sd=lambda q:None if q is None else round(q if s=='o' else 1-q,4)
    return dict(sp=b['sp'],g=b['g'],d=b['d'],p=b['p'],tm=b['tm'],mk=b['mk'],s=s,l=l,grp=g,min=round(-t/60),said=sd(f),close=sd(c),worth=round(w,3),listed=round(x,3),need=round(1/x,4),slip=round(sx,3),needslip=round(1.87*.5373/sx,4),n=len(v),same=sum(z for _,z in v),apart=round(max(q for q,_ in v)-min(q for q,_ in v),3),ut=ut,kt=kt,up=ok,stays=stays(b,t,s),ulast=ue[1] if ue else None,a=b['a'],y=None if b['a']==l else int((b['a']>l)==(s=='o')),news=[(k,round((x-b['t0'])/60),who) for x,k,who in b['news'] if -43200<=x-b['t0']<=0][:40])
  return None
def props(sp,J,NW,need_box=True):  # saved games -> props ready to look at, and the games whose box score is not in yet
  G=globals()
  with contextlib.redirect_stdout(io.StringIO()):
    if sp=='nba':s=open(HERE+'/nbastudy.py').read();exec(compile(s[:s.index('R,E=[],[]')],'nbastudy','exec'),G)
    else:exec(open(HERE+'/study.py').read().split('print(f"Games used')[0],G)
  done={(x[3],d) for (s,_),P in PLAY.items() if s==sp for d,x in P.items()};NEWS=collections.defaultdict(list)
  for w in('injuries','lineups'):
    for c in NW.get(sp+w) or []:
      t=pd.Timestamp(c['changed_at']).timestamp();tm=TM.get((c.get('team') or '').split()[-1] if c.get('team') else '',c.get('team_abbr'))
      if w=='injuries' and c['new_status']!=c['old_status']:NEWS[tm].append((t,'injury '+str(c['new_status']),c['player_name']))
      if w=='lineups' and (c['new_role'],c['new_status'])!=(c['old_role'],c['old_status']):NEWS[tm].append((t,f"lineup {c['new_role']} {c['new_status']}",c['player_name']))
  B=[];wait=[];seen={}
  for gid,g in sorted(J.items(),key=lambda x:-len(x[1]['r'])):
    d=pd.Timestamp(g['t']).tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')]
    if (d,A,H) in seen:continue
    seen[d,A,H]=gid
    if (A,d) not in done or (H,d) not in done:wait.append(gid);continue
    M=collections.defaultdict(dict);SN=collections.defaultdict(dict)
    for b,mk,p,seg in g['r']:M[key(p),mk][b]=seg
    for mk,p,pt,sd,t in g.get('seen') or []:SN[key(p),mk][pt,sd]=max(t,SN[key(p),mk].get((pt,sd),-1e9))
    for (k,mk),bs in M.items():
      if 'underdog' not in bs or 'td' in mk or 'sack' in mk or len(bs)<4:continue
      if sp=='nba':pid=k;P=PLAY.get(('nba',k),{})
      else:
        w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
        if not w:continue
        pid=w[0];P=PLAY.get(('nfl',pid),{})
      if d not in P:continue
      B.append(dict(sp=sp,g=gid,d=d,p=pid,mk=mk,a=STAT.get((sp,mk,pid),{}).get(d,0),tm=P[d][3],t0=pd.Timestamp(g['t']).timestamp(),raw=bs['underdog'],ud=[(z[0],z[1],ip_(z[2])/(ip_(z[2])+ip_(z[3]))) for z in bs['underdog']],bk={b:[(z[0],z[1],q) for z in s for q in [nv(z[2],z[3])] if q] for b,s in bs.items() if b!='underdog'},news=sorted(NEWS[P[d][3]]),seen=SN[k,mk] if 'seen' in g else None,pulled=[(a,z) for m,p_,a,z in g.get('pulled') or [] if m==mk and (p_ is None or key(p_)==k)]))
  return B,wait
rnd=random.Random(12)
def rng(q,f):  # 95% range, whole games and whole days redrawn, the wider one
  o=[]
  for k in('g','d'):
    G=collections.defaultdict(lambda:[0,0])
    for r in q:G[r[k]][0]+=f(r);G[r[k]][1]+=1
    v=list(G.values());b=sorted((lambda c:sum(a for a,_ in c)/sum(n for _,n in c))(rnd.choices(v,k=len(v))) for _ in range(1000));o.append((b[24],b[974]))
  return min(o,key=lambda z:z[0]-z[1])
GRPS=('books only','Underdog only','neither','both','uncertain')
def table(R,tag):
  o=[]
  for sp in('nba','nfl'):
    for g in GRPS:
      for s,n in(('ou','all'),('o','overs'),('u','unders')):
        z=[r for r in R if r['sp']==sp and r['grp']==g and r['s'] in s];q=[r for r in z if r['y'] is not None]
        if not z:continue
        if len(q)<20:o.append(f"{tag} {sp} {g}, {n}: {len(q)} picks, too few to show");continue
        m=lambda f:st.mean(f(r) for r in q);a=rng(q,lambda r:r['y']-r['need']);b=rng(q,lambda r:r['y']-r['needslip']);c=rng(q,lambda r:r['y']-r['said']);e=rng(q,lambda r:r['y']*r['listed']);e2=rng(q,lambda r:r['y']*r['slip']*.5373/.5373/1.0);cl=[r['close'] for r in q if r['close'] is not None]
        o.append(f"{tag} {sp} {g}, {n}: {len(q)} picks (pushes {len(z)-len(q)}), {len({(r['g'],r['p']) for r in q})} player games, {len({r['g'] for r in q})} games, {len({r['d'] for r in q})} days | said {100*m(lambda r:r['said']):.1f} at the start {100*st.mean(cl) if cl else 0:.1f} hit {100*m(lambda r:r['y']):.1f} | vs said {100*m(lambda r:r['y']-r['said']):+.1f} [{100*c[0]:+.1f} {100*c[1]:+.1f}] | LISTED needed {100*m(lambda r:r['need']):.1f}, over it by {100*m(lambda r:r['y']-r['need']):+.1f} [{100*a[0]:+.1f} {100*a[1]:+.1f}], back {m(lambda r:r['y']*r['listed']):.2f} [{e[0]:.2f} {e[1]:.2f}] | SLIP estimate needed {100*m(lambda r:r['needslip']):.1f}, over it by {100*m(lambda r:r['y']-r['needslip']):+.1f} [{100*b[0]:+.1f} {100*b[1]:+.1f}] | middle look {st.median(r['min'] for r in q):.0f} min out, price stayed {st.median(r['stays'] for r in q):.0f} min | news on his team that day {100*m(lambda r:bool(r['news'])):.0f}%")
  return o
LOG='movelog/log.json'
def load_log():return json.loads(gzip.decompress(unlock(json.load(open(LOG))))) if os.path.exists(LOG) else dict(rows=[],games=[],runs=[],fp=None)
def frozen():return open(HERE+'/FROZEN').read().strip() if os.path.exists(HERE+'/FROZEN') else None
def add(L,rows,games):  # rows are only ever added
  have={(r['sp'],r['d'],r['p'],r['mk']) for r in L['rows']};n=0
  for r in sorted(rows,key=lambda r:(r['d'],r['g'],str(r['p']),r['mk'])):
    k=(r['sp'],r['d'],r['p'],r['mk'])
    if k in have or r['g'] in L['games']:continue
    have.add(k);L['rows'].append(dict(r,fp=FP));n+=1
  L['games']+=[g for g in games if g not in L['games']];return n
def collect():  # its own names, because props() runs the study scripts, which reuse short names like k and L
  if frozen()!=FP:sys.exit('MS STOPPED: the method is not the frozen one')
  import movepull as MP
  L=load_log()
  if L['fp'] not in(None,FP):sys.exit('MS STOPPED: the log was started with another method')
  L['fp']=FP;old=json.dumps(L['rows']);k=len(L['rows']);J={i:g for i,g in MP.raw(SP_).items() if i not in L['games']}
  assert all(pd.Timestamp(g['t']).tz_convert('America/Chicago').strftime('%Y-%m-%d')>=START for g in J.values()) and not set(J)&MP.old_ids(),'an old game got in'
  if J:
    B,w=props(SP_,J,MP.news());R=[r for b in B for r in [pick(b)] if r];n=add(L,R,[i for i in J if i not in w]);print('MS NEW',SP_,'games',len(J)-len(w),'waiting for a box score',len(w),'props',len(B),'picks added',n)
  else:print('MS NEW',SP_,'no new games')
  assert json.dumps(L['rows'][:k])==old,'an old row changed'
  L['runs'].append(dict(at=time.strftime('%Y-%m-%dT%H:%MZ',time.gmtime()),sp=SP_,rows=len(L['rows'])));os.makedirs('movelog',exist_ok=True);json.dump(lock(gzip.compress(json.dumps(L,separators=(',',':')).encode())),open(LOG,'w'))
if __name__=='__main__':
  print('MS fingerprint',FP,'frozen',frozen())
  if MODE=='discovery':  # the old sample under the frozen rules, for comparison only, never saved with the new rows
    import clockpull as CP
    B,w=props(SP_,CP.load(SP_),CP.load('news'));R=[r for b in B for r in [pick(b)] if r];print('MS OLD',SP_,'props',len(B),'games waiting',len(w),'picks',len(R));[print('MS',x) for x in table(R,'OLD')]
    L=dict(rows=[],games=[]);n=add(L,R,list({r['g'] for r in R}));c=json.dumps(L['rows']);print('MS check: added',n,'added again',add(L,R,[]),'rows unchanged',c==json.dumps(L['rows']),'same prop twice',len(L['rows'])-len({(r['d'],r['p'],r['mk']) for r in L['rows']}))
  elif MODE=='collect':
    collect()
  elif MODE=='report':
    L=load_log();o=[f"Method {L['fp']}, games logged {len(L['games'])}, picks {len(L['rows'])}"]+table(L['rows'],'NEW');q=[r for r in L['rows'] if r['sp']=='nba' and r['grp']=='books only' and r['y'] is not None];o.append(f"Main test: {len(q)} of 300 NBA books only picks")
    if len(q)>=300:o+=['MAIN TEST, the first 300']+[x for x in table(q[:300],'FIRST 300') if ', all:' in x]
    os.makedirs('movelog',exist_ok=True);open('movelog/summary.txt','w').write('\n'.join(o)+'\n');[print('MS',x) for x in o]
