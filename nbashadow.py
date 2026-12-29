"""NBA TEST COPY (his ask, Dec 29, 2026). Never writes to the live app, the football copy or its log. Pulls its own NBA prices (3 requests or so a look) in a scratch folder, saves only to the `nbashadowlog` branch, locked.
python nbashadow.py watch      settle finished days, then follow today's games
python nbashadow.py report     totals only, safe for a public log
python nbashadow.py probe      one real look, saves only a time stamp
Rules: unders only, 3 and 4 legs, one leg a game always, nobody on more than 2 slips, 3+ books, no questionable players, chance x payout over 1, nothing 15%+ better than its price, no price = no pick, prices under 20 minutes old or no slips.
Recent form off. Matchup counts for rebounds only, and only for the order, never for the gate."""
import sys,os,json,time,csv,shutil,subprocess,collections,random,re,statistics as st
import nba_opt as S
from nba_opt import TSV,iso,day,who,lid,worth,HERE,git
FRESH=20*60;EARLY=(62*60,85*60);LOCK=22*60;LAST=8*60;CLOSE=7*60;SAME=10*60;FLOOR=1200;LOGW=.94;BR='nbashadowlog'
RB=.037;FM=.04;kk=lambda l:'|'.join(map(str,lid(l)))
def nudge(L,app=False):  # app=True: the live app's form and matchup, study only
  o=[]
  for l in L:
    k=1 if l['s']=='o' else -1;v=RB*k*l['ez']+FM*k*(l['h']-.5) if app else RB*k*l['ez'] if l['mk']=='player_rebounds' else 0;o.append(dict(l,nd=v*S.BE/l['x']))
  return o
# --- our own fresh prices
def look(cache={}):
  """Runs the live app's own code on fresh NBA prices in a scratch folder. Publishes nothing. Returns (when asked, games, legs, requests left) or None."""
  src=os.environ.get('LIVE_SRC') or os.path.join(HERE,'live_src');d='/tmp/nbalook';shutil.rmtree(d,ignore_errors=True);shutil.copytree(src,d,ignore=shutil.ignore_patterns('.git'));os.makedirs(d+'/history',exist_ok=True);os.makedirs('/tmp/nbacache',exist_ok=True)
  git('fetch','-q','--depth','1','origin','history');open(d+'/history/history.json','wb').write(git('show','FETCH_HEAD:history.json'));env={k:v for k,v in os.environ.items() if k not in('GH_TOKEN','GITHUB_TOKEN')};t=time.time()
  code="""import sys,subprocess;sys.path.insert(0,'.');import common;common.SP={'basketball_nba':'nba'};R=subprocess.run
class No:returncode=1
subprocess.run=lambda *a,**k:No() if (k.get('env') or {}).get('APP')=='pp' else R(*a,**k)
import runpy;runpy.run_path('run.py',run_name='__main__')"""
  r=subprocess.run([sys.executable,'-c',code],cwd=d,env=env,capture_output=True,text=True,timeout=600);m=re.search(r'Requests left today: (\d+)',r.stdout)
  if r.returncode:print('NB a look failed',(re.findall(r'^(\w+(?:Error|Exception))',r.stderr,re.M) or ['no answer'])[-1]);return None
  D=json.loads(open(d+'/work/data.js').read()[13:-1].replace('<\\/','</'))['sports'].get('nba') or {};LG=[x for f in os.listdir(d+'/work/log') if f.startswith('lines-') for x in csv.DictReader(open(d+'/work/log/'+f)) if x['sport']=='nba'];rows,miss=S.table(D.get('rows',[]),LG)
  return dict(at=t,games={g['k']:g['t'] for g in D.get('games',[]) if day(TSV(g['t']))==day(t)},L=S.legs(rows,day(t)),miss=miss,left=int(m[1]) if m else None)
def groups(G):  # tips within 10 minutes of each other
  o=[]
  for t,k in sorted((TSV(t),k) for k,t in G.items()):
    if o and t-o[-1]['t']<=SAME:o[-1]['g'].append(k)
    else:o.append(dict(t=t,g=[k]))
  return o
def due(D,GR,now):
  for g in GR:
    k=iso(g['t']);w=g['t']-now
    if 0<w<=CLOSE and k in D['at'] and k not in D['close'] and D['try'].get('c'+k,0)<2:return 'close',g
    if LAST-120<w<=LOCK and k not in D['at'] and D['try'].get('l'+k,0)<4:return 'lock',g
  for g in GR:
    k=iso(g['t']);w=g['t']-now
    if EARLY[0]<=w<=EARLY[1] and k not in D['early'] and D['try'].get('e'+k,0)<2:return 'early',g
  return None
def build(L):
  C,P=S.optimize(nudge(L));o=[S.slipof('Core',s) for s in C]
  for n,q,kw in(('Core, no gate',nudge(L),dict(gate=False)),('Core with 2 legs too',nudge(L),dict(sizes=(2,3,4))),('Core, overs too',nudge(L),dict(sides='ou')),('Core, price only',[dict(l,nd=0) for l in L],{}),("Core, app's form and matchup",nudge(L,True),{})):o+=[S.slipof(n,s,study=1) for s in S.optimize(q,**kw)[0]]
  U=[l for l in L if S.core(l) and l['s']=='u'];return o,dict(pool=len(P),unders=len(U),over97=sum(worth(l)>=.97 for l in U),over1=sum(worth(l)>1 for l in U),held=sum(l.get('held')=='held' for l in U),faded_out=sum(l.get('held')=='faded' for l in L),odd_out=sum(bool(l.get('odd')) for l in L),games=len({l['g'] for l in U}))
slim=lambda l:{a:l[a] for a in('p','pid','t','g','m','mk','l','s','x','f','n','ez','h','held','odd') if a in l}
def tick(D,now,look=look):
  """One pass. Returns seconds to sleep, None when today is finished."""
  if D.get('left') is not None and D['left']<FLOOR and now-D.get('left_at',0)<1800:return 300  # leave the live app its requests
  if not D['games'] or now-D.get('seen',0)>3*3600:
    v=look();D['seen']=now
    if v is None:
      D['fail']=D.get('fail',0)+1;D['seen']=0;return 120 if D['fail']<8 else None
    D['games'].update(v['games']);D['left']=v['left'];D['left_at']=now
    if not D['games']:return None
  GR=groups(D['games']);a=due(D,GR,now)
  if a:
    w,g=a;k=iso(g['t']);D['try'][w[0]+k]=D['try'].get(w[0]+k,0)+1;v=look()
    if v is None:return 20
    D['games'].update(v['games']);D['left']=v['left'];D['left_at']=now;now=max(now,v['at']) if now>1e9 else now;L=[l for l in v['L'] if l['g'] in v['games'] and TSV(v['games'][l['g']])>now];age=max(0,now-v['at']);mv={x for x in g['g'] if abs(TSV(D['games'][x])-g['t'])>SAME}
    if mv:return 5  # a tip moved: line the groups up again
    if w=='early':D['early'][k]=dict(g=g['g'],w={kk(l):[l['f'],l['x']] for l in L if l['g'] in g['g']});print('NB early look',len(D['early'][k]['w']))
    if w=='lock':
      if age>FRESH:return 20
      E={x:{q:f*xx/S.BE for q,(f,xx) in e['w'].items()} for e in D['early'].values() for x in e['g']};S.mark(L,E);D['at'][k]=iso(v['at']);G=[l for l in L if l['g'] in g['g'] and '@' not in l['mk'] and l['n']>=3 and not any(l.get(z) for z in('q','z','td','tm'))]
      D['one']+=[slim(l) for l in G if (S.core(l) or l.get('held')=='faded') and worth(l)>=LOGW];D['check']+=[slim(l) for l in G if l.get('odd')]
      if 'slips' not in D:
        if g is GR[0] or g['t']==GR[0]['t']:D['slips'],D['pool']=build(L)
        else:D['slips'],D['pool']=[],{};D['blocked']=1  # the first tip was missed
        D['locked']=iso(now)
      for s in D['slips']:
        for l in s['legs']:
          if l['g'] in g['g'] and not any(who(q)==who(l) for q in L):l['gone']=1  # ruled out after the slips were made
      print('NB lock look: price age s',round(age),'single unders .97+',sum(worth(l)>=.97 and l['s']=='u' and not l.get('odd') and l.get('held')!='faded' for l in G if S.core(l)),'| slips',sum(s['kind']=='Core' for s in D['slips']),D['pool'])
    if w=='close':D['close'][k]={f"{who(l)}|{l['mk']}|{l['s']}":[l['l'],l['f'],l['x']] for l in L if l['g'] in g['g'] and '@' not in l['mk'] and l['n']>=3};print('NB closing look',len(D['close'][k]))
    return 5
  if 'slips' not in D and GR and now>GR[0]['t']-LAST+120:D['slips'],D['pool'],D['blocked']=[],{},1  # no fresh prices in time: no slips today
  T=[g['t'] for g in GR if g['t']>now];N=[x for t in T for x in(t-EARLY[1]+60,t-LOCK+30,t-CLOSE+30) if x>now]
  return None if not T else min(300,max(10,min(N)-now)) if N else 20
# --- results
def settle(D,R):
  C={k:v for c in D['close'].values() for k,v in c.items()};E={k:v for e in D['early'].values() for k,v in e['w'].items()}
  def leg(l):
    v=R.get((who(l),l['mk']));l['res']='' if v in(None,'') else 'void' if v=='void' else 'push' if float(v)==float(l['l']) else 'won' if (float(v)>float(l['l']))==(l['s']=='o') else 'lost'
    c=C.get(f"{who(l)}|{l['mk']}|{l['s']}");l['l_close']=c[0] if c else None;l['p_close'],l['x_close']=(c[1],c[2]) if c and c[0]==float(l['l']) else (None,None);e=E.get(kk(l));l['p_early']=e[0] if e else None
  for s in D.get('slips',[]):
    for l in s['legs']:leg(l)
    v=[l['res'] for l in s['legs']];s['res']='lost' if 'lost' in v else '' if '' in v else 'void' if all(x in('void','push') for x in v) else 'won';k=[l for l in s['legs'] if l['res']=='won'];s['ret']=0 if s['res']=='lost' else None if not s['res'] else 1 if s['res']=='void' else s['quoted'] if len(k)==len(s['legs']) else S.quoted(k) if len(k) in S.STD else 1
  for l in D['one']+D['check']:leg(l)
def grade(A):
  if not any('slips' in D and d<day(time.time()) for d,D in A.items()):return 0
  _,LG=S.gethist();n=0
  for d,D in A.items():
    if d=='probe' or 'slips' not in D or d>=day(time.time()) or D.get('done'):continue
    settle(D,{(r['pid'] or r['player'],r['market']):r['res'] for r in LG if r['date']==d});n+=1
    if time.time()-max(map(TSV,D['games'].values()))>3*86400 or all(l['res'] for l in D['one']):D['done']=1
  return n
rnd=random.Random(5)
def singles(n,Q):  # Q: (day, leg), each bet once
  if not Q:return print(f'NB {n}: none yet')
  g=[(d,l) for d,l in Q if l.get('res') in('won','lost')];c=[l for _,l in Q if l.get('p_close') is not None];e=[l for l in c if l.get('p_early') is not None];t=f'NB {n}: bets {len(Q)}'
  if c:t+=f" | CLOSE same number {len(c)}, moved our way {100*st.mean(l['p_close']>l['f'] for l in c):.0f}%, against {100*st.mean(l['p_close']<l['f'] for l in c):.0f}%, average {100*st.mean(l['p_close']-l['f'] for l in c):+.2f} points, still worth .97+ {100*st.mean(l['p_close']*l['x_close']/S.BE>=.97 for l in c):.0f}%, number changed {sum(l.get('l_close') is not None and l['l_close']!=float(l['l']) for _,l in Q)}"
  if e:t+=f", since the early look {100*st.mean(l['p_close']-l['p_early'] for l in e):+.2f}"
  if g:
    pay=lambda l:(l['res']=='won')*S.STD[3]**(1/3)*l['x'];G=collections.defaultdict(list);[G[d,l['g']].append(pay(l)) for d,l in g];v=list(G.values());b=sorted((lambda z:sum(map(sum,z))/sum(map(len,z)))(rnd.choices(v,k=len(v))) for _ in range(500));t+=f" | RESULT graded {len(g)}, hit {100*st.mean(l['res']=='won' for _,l in g):.1f} said {100*st.mean(l['f'] for _,l in g):.1f} needed {100*st.mean(1/(S.STD[3]**(1/3)*l['x']) for _,l in g):.1f}, back {st.mean(pay(l) for _,l in g):.2f} [{b[12]:.2f} {b[-13]:.2f}]"
  print(t)
def report(A):
  D={d:v for d,v in A.items() if 'slips' in v};print('NB days',{d:dict(v['pool'],looks=len(v['at']),closing=sum(bool(c) for c in v['close'].values()),blocked=v.get('blocked',0)) for d,v in D.items()});O=[(d,l) for d,v in D.items() for l in v['one']];U=lambda l:l['s']=='u' and worth(l)>=.97 and l.get('held')!='faded'
  print('NB == THE THIN EDGE: single bets, noted about 20 minutes before each tip. Before today: 55.2 hit, needed 54.2, back 1.02 [.95 to 1.08] on 833')
  for n,c in(('UNDERS worth .97+, the one to judge',U),('unders .94 to .97',lambda l:l['s']=='u' and worth(l)<.97 and l.get('held')!='faded'),('overs .97+',lambda l:l['s']=='o' and worth(l)>=.97 and l.get('held')!='faded'),('unders .97+, held from the early look',lambda l:U(l) and l.get('held')=='held'),('unders .97+, new',lambda l:U(l) and l.get('held')=='new'),('unders faded, left out',lambda l:l['s']=='u' and l.get('held')=='faded'),('unders .97+, rebounds, tough matchup',lambda l:U(l) and l['mk']=='player_rebounds' and l['ez']<0),('unders .97+, rebounds, soft matchup',lambda l:U(l) and l['mk']=='player_rebounds' and l['ez']>0)):singles(n,[x for x in O if c(x[1])])
  singles('15%+ too good, held out',[(d,l) for d,v in D.items() for l in v['check']]);print('NB == SLIPS')
  for n in('Core','Core, price only',"Core, app's form and matchup",'Core with 2 legs too','Core, overs too','Core, no gate'):
    q=[(d,s) for d,v in D.items() for s in v['slips'] if s['kind']==n];g=[s for _,s in q if s.get('res') in('won','lost')];mx=max(collections.Counter((d,who(l)) for d,s in q for l in s['legs']).values(),default=0);print(f"NB {n}{'' if n=='Core' else ' (study only)'}: slips {len(q)}, graded {len(g)}, won {sum(s['res']=='won' for s in g)}, expected {sum(s['prob'] for s in g):.1f}, back {st.mean(s['ret'] for s in g) if g else 0:.2f}, most slips one player is on {mx}, two from one game {sum(len({l['g'] for l in s['legs']})<len(s['legs']) for _,s in q)}, legs ruled out later {sum(bool(l.get('gone')) for _,s in q for l in s['legs'])}")
# --- our own branch
def load():
  from common import unlock
  if not git('ls-remote','origin','refs/heads/'+BR).strip():return {}
  git('fetch','-q','--depth','1','origin',BR);return json.loads(unlock(json.loads(git('show',f'FETCH_HEAD:{BR}.json'))))
def save(A):
  from common import lock
  d='/tmp/'+BR;shutil.rmtree(d,ignore_errors=True);os.makedirs(d);json.dump(lock(json.dumps(A,separators=(',',':')).encode()),open(f'{d}/{BR}.json','w'));r=lambda *a:subprocess.run(['git','-C',d,*a],check=True,capture_output=True);r('init','-q','-b',BR);r('config','user.name','shadow');r('config','user.email','shadow@users.noreply.github.com');r('add','-A');r('commit','-qm','NBA test log');r('push','-qf',f"https://x-access-token:{os.environ['GH_TOKEN']}@github.com/{os.environ['GITHUB_REPOSITORY']}.git",BR)
new=lambda:dict(games={},early={},at={},close={},one=[],check=[],**{'try':{}})
def main(w):
  A=load()
  if w=='report':return report(A)
  if w=='probe':
    t=time.time();v=look()
    if v is None:return sys.exit('no look')
    L=S.mark(v['L']);o,p=build(L);C=[s for s in o if s['kind']=='Core'];print('NB probe: took s',round(time.time()-t),'games',len(v['games']),'tip groups',len(groups(v['games'])),'sides with a price',len(L),'rows not matched',v['miss'],'requests left',v['left'],'| would make',len(C),'slips',p,'| any over',any(l['s']!='u' for s in C for l in s['legs']),'two from one game',any(len({l['g'] for l in s['legs']})<len(s['legs']) for s in C),'most on one player',max(collections.Counter(who(l) for s in C for l in s['legs']).values(),default=0));v2=look();print('NB probe: requests one look used, with everything else running',v['left']-v2['left'] if v2 else None);A['probe']=dict(at=iso(time.time()));save(A);print('NB probe: saved and read back',load().get('probe')==A['probe']);return
  if w=='grade':print('NB days settled',grade(A));save(A);return report(A)
  try:
    if grade(A):save(A)
    report(A)
  except Exception as e:print('NB grading failed, following games anyway',type(e).__name__)
  t0=time.time();lim=float(os.environ.get('MAXMIN','330'))*60;bad=0;last=None
  while time.time()-t0<lim:
    d=day(time.time());D=A.setdefault(d,new())
    try:n=tick(D,time.time());bad=0
    except Exception as e:
      bad+=1;print('NB a pass failed',type(e).__name__);n=60
      if bad>20:raise
    b=json.dumps([D['early'].keys().__len__(),len(D['at']),len(D['close']),'slips' in D])
    if b!=last:save(A);last=b
    if n is None:print('NB today is finished');save(A);return
    time.sleep(n)
  save(A);open('/tmp/again','w').write('1')
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'report')
