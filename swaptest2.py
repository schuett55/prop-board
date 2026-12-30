"""SWAPTEST2.md, run (swaptest.py with its two faults fixed, and four ways to build a slip). Saved data only. python swaptest.py nba|nfl. Totals in the log, a table with no names, lines or prices in /tmp/out."""
import sys,io,os,json,contextlib,collections,math,random,statistics as st,subprocess,time,pickle
SP=sys.argv[1][:3];BARE='bare' in sys.argv[1];sys.argv=['x','nbawork'];HERE=os.getcwd();OUT='/tmp/out/swaptest2';os.makedirs(OUT,exist_ok=True);FL={}
assert os.environ.get('PROPLINE_KEY')=='none'
if SP=='nfl':  # the football rules that need a player's past, from the earlier month study
  s=open('sg_nfl.py').read()
  s=s[:s.index("Q=[r for r in pickle.load")]
  for a,b in(("hist.main();offs.pull()\n",""),("for y in(2024,2025,2026):","for y in():")):assert s.count(a)==1;s=s.replace(a,b)
  ck=open('check.py').read()
  with contextlib.redirect_stdout(io.StringIO()):exec(compile(s,'head','exec'),{'__name__':'x','__file__':HERE+'/sg_nfl.py'})
  open('check.py','w').write(ck)
  for r in pickle.load(open('/tmp/qm.pkl','rb'))[0]:
    if '@' in r['mk']:continue
    x=FL.setdefault((r['d'],str(r['p']),r['mk']),{});x['rk']=r['rk'];x['tp']=1 if r['tp'] else 2 if r.get('few') else x.get('tp',0)
    if r['ru']:x['ru']=1
    if r['s']=='u' and r['cu']:x['cu']=1
    if r['s']=='o' and r['cold']:x['cu']=x.get('cu') or 2
import pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
  if SP=='nba':s=open('nbastudy.py').read();exec(compile(s[:s.index('R,E=[],[]')],'nbastudy','exec'))
  else:exec(open('study.py').read().split('print(f"Games used')[0])
import clockpull as CP
m=open('movestudy.py').read();exec(compile(m[m.index('ip_=lambda'):m.index('def books_at')].replace("HERE+'/udmap.json'","'udmap.json'"),'move','exec'))
r_=open('replay9.py').read();exec(compile(r_[r_.index("ENG=open('engine.py')"):r_.index("ip=lambda a:100")],'labels','exec'))
J=CP.load(SP);NW=CP.load('news');STS=collections.defaultdict(list);BADS={'Out','Doubtful','Questionable','Day-To-Day','Day To Day','GTD','Game Time Decision'}
for c in NW.get(SP+'injuries') or []:STS[key(c['player_name'])].append((pd.Timestamp(c['changed_at']).timestamp(),c.get('old_status'),c.get('new_status')))
for v in STS.values():v.sort(key=lambda x:x[0])
def hurt(k,t):
  v=STS.get(k) or [];b=[x for x in v if x[0]<=t];return (b[-1][2] if b else v[0][1] if v else None) in BADS
done={(x[3],d) for (s,_),P in PLAY.items() if s==SP for d,x in P.items()};NT={};DAY=collections.defaultdict(list);seen=set();GMS=collections.defaultdict(dict);skip=collections.Counter()
for gid,g in sorted(J.items(),key=lambda x:-len(x[1]['r'])):
  t0=pd.Timestamp(g['t']);d=t0.tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')]
  if (d,A,H) in seen:continue
  seen.add((d,A,H))
  if (A,d) not in done or (H,d) not in done:skip['games with no box score']+=1;continue
  M=collections.defaultdict(dict);t0=t0.timestamp();GMS[d][gid]=t0
  for b,mk,p,seg in g['r']:M[key(p),mk][b]=seg
  for (k,mk),bs in M.items():
    if 'underdog' not in bs or 'td' in mk or 'sack' in mk:continue
    if SP=='nba':pid=k
    else:
      w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
      if not w:skip['players not matched']+=1;continue
      pid=w[0]
    P=PLAY.get((SP,pid),{});D=sorted(z for z in P if z<d);void=d not in P;tm=P[d][3] if not void else P[D[-1]][3] if D else None
    if tm not in(A,H):skip['no team known']+=1;continue
    op=H if tm==A else A;V=STAT.get((SP,mk,pid),{});L=[V.get(z,0) for z in D][-10:]
    try:lab=LAB_(SP,mk)
    except KeyError:skip['kinds the app does not show']+=1;continue
    pos=POS.get(pid) or ''
    fl={} if SP=='nba' else {'ns':1};rk=rank(mk,pos,op,d)
    if SP=='nfl':NT[d,str(pid),mk]=(pid,tm,D)
    DAY[d].append(dict(g=gid,p=str(pid),nk=k,t=tm,pos=pos,mk=mk,m=lab,lg=L,rk=int(rk) if rk else None,fl=fl,t0=t0,a=None if void else V.get(d,0),ud=bs['underdog'],bk={b:[(z[0],z[1],q) for z in s for q in [nv(z[2],z[3])] if q] for b,s in bs.items() if b!='underdog'}))
print('SW',SP,'days',len(DAY),'games',sum(map(len,GMS.values())),'lines',sum(map(len,DAY.values())),'of them did not play',sum(b['a'] is None for v in DAY.values() for b in v),'left out',dict(skip),flush=True)
RN=('player_rush_yds','player_rush_attempts','player_rush_longest');TPX={}
def tpx(m,pid,tm,day,D):  # his usual catches or carries, from games before this day only
  c=(m,pid,day)
  if c not in TPX:
    z={'player_rush_attempts':'c','player_receptions':'t'}[m];T_=SHR[z+'n'];P=PLAY['nfl',pid];Q=[d for d in D if d<day and P[d][3]==tm and T_.get((tm,d))];TPX[c]=None
    if len(Q)>=5:
      v=[SHR[z].get((pid,tm,d),0)/T_[tm,d] for d in Q];G_=sorted(d for t,d in T_ if t==tm and d<day)[-6:];x=st.mean(T_[tm,d] for d in G_)*(.5*st.mean(v[-3:])+.5*st.mean(v[-10:]))
      if z=='t':n=sum(SHR[z].get((pid,tm,d),0) for d in Q[-10:]);k=sum(STAT.get(('nfl',m,pid),{}).get(d,0) for d in Q[-10:]);x*=(k+.66*25)/(n+25)
      TPX[c]=x
  return TPX[c]
def notes(d,b,l):
  pid,tm,D=NT[d,b['p'],b['mk']];m=b['mk'];o={}
  if m in RN and b['rk'] and b['rk']>=25:o['ru']=1
  if m=='player_reception_yds' and len(b['lg'])>=5 and sum(v>l for v in b['lg'])<=.3*len(b['lg']):o['cu']=1 if any(v>l for v in b['lg'][-3:]) else 2
  if m in('player_rush_attempts','player_receptions'):
    x=tpx(m,pid,tm,d,D)
    if x is not None and (x>=1.25*l if m=='player_rush_attempts' else x<=.75*l):o['tp']=1
  if m=='player_rush_yds' and len(D)>=4 and sum(STAT.get(('nfl','player_rush_attempts',pid),{}).get(z,0) for z in D[-4:])<12:o['tp']=2
  return o
# results the way today's live app reads them: a stat nobody can confirm is left ungraded, never 0
ASK=sorted({(SP,str(b['p']),b['mk'],b['t'],d) for d in DAY for b in DAY[d]});json.dump(ASK,open('/tmp/ask.json','w'))
r=subprocess.run([sys.executable,'truth.py'],capture_output=True,text=True)
if not os.path.exists('/tmp/ans.json'):sys.exit('SW truth failed '+r.stderr[-1500:])
ANS=dict(zip(map(tuple,ASK),json.load(open('/tmp/ans.json'))));Z0=collections.Counter()
if sum(v=='' for v in ANS.values())>.3*len(ANS):sys.exit('SW STOPPED: results not read')
for d in DAY:
  for b in DAY[d]:
    v=ANS[SP,str(b['p']),b['mk'],b['t'],d];o=b['a'];n='x' if v=='' else None if v=='void' else float(v);has=o is not None and d in STAT.get((SP,b['mk'],b['p']),{})
    Z0['lines']+=1;Z0['same']+=n==o;Z0['old said 0 with no stat listed']+=o==0 and not has;Z0['  of those: 0 confirmed']+=o==0 and not has and n==0;Z0['  of those: cannot be known']+=o==0 and not has and n=='x';Z0['  of those: did not play']+=o==0 and not has and n is None;Z0['  of those: really had a stat']+=o==0 and not has and isinstance(n,float) and n>0;Z0['a listed stat, now unknown']+=has and n=='x';Z0['a listed stat, now a different number']+=has and isinstance(n,float) and n!=o;Z0['old said sat, now has a number']+=o is None and isinstance(n,float);Z0['old said sat, now unknown']+=o is None and n=='x'
    if n=='x':Z0['unknown: '+b['mk']]+=1
    b['a']=n
print('SW',SP,'===== A. MISSING STATS',dict(Z0),flush=True)
def board(d,t):
  O=[]
  for b in DAY[d]:
    r=t-b['t0'];u=last(b['ud'],r)
    if r>=0 or not u or not u[1]%1:continue
    l=u[1];v=[q for s in b['bk'].values() for q in [value(s,r,l,b['mk'])] if q is not None]
    if not v:continue
    po,pu=ip_(u[2]),ip_(u[3]);x=dict(g=b['g'],p=b['p'],t=b['t'],o='',pos=b['pos'],m=b['m'],l=l,f=round(st.median(v),4),n=len(v),om=round(slip(u[2],u[3],'o')/1.87,4),um=round(slip(u[2],u[3],'u')/1.87,4),lg=b['lg'],rk=b['rk'],d=d,q=1 if hurt(b['nk'],t) else 0,**b['fl'])
    if SP=='nfl':
      x.update(notes(d,b,l));x['tx']=tax(b['mk'])
      if 'yds' in b['mk'] and l<20:x['sy']=1
      if po/(po+pu)<.425:x['lc']=1
    x['_a']=b['a'];x['_k']=b['p']+'|'+b['mk'];x['_t']=round((b['t0']-t)*1000);O.append(x)
  return O
PAGE=open('live_index.html').read();HOOK='function start(BOARD){\n';assert PAGE.count(HOOK)==1
SC_="+(d.id.split('|')[1]=='nba'?.04*((s=='o'?d.h:1-d.h)-.5):0)+(.037*ease(d)-(d.ru||d.cu==1||d.cu&&s=='o'?.07:0))*(s=='o'?1:-1)";assert PAGE.count(SC_)==1;PAGE=PAGE.replace(SC_,'+(window.__NB?0:('+SC_[1:]+'))')
JS=r'''(()=>{const EMPTY={games:[],rows:[],gl:[],swing:{},swc:[],fits:[],hot:{},mix:{},story:[],rec:null};
window.__whole=size=>{for(const P of pools())for(let more=0;more<=size;more++){let g=[];for(const x of P){if(g.length>=size)break;if(fits(g,x,size,more))g.push(x)}if(g.length<size)continue;
 const lv=x=>Math.log(Math.max(1e-6,pscore(x.d,x.s))),V=P.map(x=>({x,v:lv(x)})).sort((a,b)=>b.v-a.v);let B=g,bv=g.reduce((a,x)=>a+lv(x),0),n=0;
 const go=(L,i,v)=>{if(L.length==size){if(v>bv+1e-12){bv=v;B=L}return}const k=size-L.length;for(let j=i;j<=V.length-k;j++){let u=v;for(let q=0;q<k;q++)u+=V[j+q].v;if(u<=bv+1e-12)return;if(++n>400000)throw 'search too big';if(fits(L,V[j].x,size,more))go([...L,V[j].x],j+1,v+V[j].v)}};
 go([],0,0);return B}return []};
window.__arms=()=>{const o={};for(const nb of [0,1]){window.__NB=nb;for(const w of [0,1]){OM={};const z=S.sz,L=w?__whole(z):best(z);o['ABCD'[nb+2*w]]=L.length==z?[L.map(x=>[x.d.ix,x.s]),worth(L,0,0).W]:null}}window.__NB=0;OM={};return o};
window.__run=(sp,rows,ask)=>{window.__NB=0;COR.shown=false;const tt={};rows.forEach(r=>tt[r.g]=r._t);const K=Object.keys(tt);B0.sports={nfl:{...EMPTY},nba:{...EMPTY}};
B0.sports[sp]={...EMPTY,rows:rows.map((r,i)=>({...r,fa:null,ix:i,sn:[],vs:[],v:[],gi:0,av:0,se:[0,0],ha:[0,0],hm:1})),games:K.map(k=>({k,n:k+' at '+k,t:new Date(Date.now()+tt[k]).toISOString()}))};delete B0.pp;
AP='';S.ap='ud';S.bk='ud';book('ud');S.sp=sp;S.g={};S.both=false;S.v='picks';S.fx='';S.bo='';S.own={};S.card=[];const O={s:{},ok:{},ev:[],a:{}};
for(const sd of ['b','o']){S.side={...S.side,[sp]:sd};sides();SHX.c='';OM={};O.ok[sd]=pool().map(x=>x.d.ix+x.s);
 for(const z of [3,4,5]){S.sz=z;const A=shuf(z)[0]||[];if(A.length==z){O.s[sd+z]=[A.map(x=>[x.d.ix,x.s]),worth(A,0,0).W,odds(A).p];O.a[sd+z]=__arms()}}
 ask.forEach((a,i)=>{if(a[0]==sd)O.ev[i]=worth(a[1].map(l=>({d:DATA[sp].rows[l[0]],s:l[1]})),0,0).W})}
S.g={};return O}})()'''
from playwright.sync_api import sync_playwright
os.makedirs('/tmp/site4',exist_ok=True);open('/tmp/site4/index.html','w').write(PAGE.replace(HOOK,HOOK+'window.__ev=c=>eval(c);'))
os.environ['BOARD_PASS']='practice-only-pass';import importlib,common;importlib.reload(common)
D0=dict(games=[],rows=[],gl=[],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None);json.dump(dict(common.lock(json.dumps(dict(sports=dict(nfl=D0,nba=D0),cor=dict(rank=1,store=1,shown=False))).encode()),ver='x',at='2026-12-28T14:00:00Z'),open('/tmp/site4/board.json','w'))
srv=subprocess.Popen([sys.executable,'-m','http.server','8944','-d','/tmp/site4'],stderr=-3,stdout=-3);time.sleep(1);BASE={0:None,1:1.87,2:3.5,3:6.5,4:12,5:20};N={};bad=0;nev=0;pe=[];tz=time.time()
# N[d] = list of boards: t, rows by key, slips {ss:(legs,W)}, reasons and values for every older slip of the day
val=lambda x,s:(x['f']*x['om'] if s=='o' else (1-x['f'])*x['um'])/.5373
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=b.new_page();g.on('pageerror',lambda e:pe.append(str(e)[:200]));g.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());g.clock.install(time='2026-12-28T14:00:00Z');g.add_init_script("localStorage.setItem('propboard-pass','practice-only-pass')");g.goto('http://localhost:8944/');g.wait_for_selector('#nav button',timeout=60000);g.clock.set_fixed_time('2026-12-28T14:00:01Z');g.evaluate('c=>window.__ev(c)',JS)
    for d in sorted(DAY):
      T=sorted(GMS[d].values());first,lastg=T[0],T[-1];tt=[first-60*m for m in [*range(300,0,-30),10]];x=first+1800
      while x<lastg:tt.append(x);x+=1800
      N[d]=[];old={}
      for t in tt:
        R=board(d,t);ix={r['_k']:i for i,r in enumerate(R)};ask=[];ak=[]
        for k,(ss,L) in old.items():
          if all(l[0] in ix and R[ix[l[0]]]['l']==l[2] for l in L):ask.append([ss[0],[[ix[l[0]],l[1]] for l in L]]);ak.append(k)
        E=g.evaluate('a=>window.__run(a[0],a[1],a[2])',[SP,[{k:v for k,v in r.items() if k not in('_a','_k')} for r in R],ask]) if R else dict(s={},ok={'b':[],'o':[]},ev=[],a={})
        OK={sd:set(E['ok'][sd]) for sd in 'bo'};ev=dict(zip(ak,E['ev']));why={}
        for k,(ss,L) in old.items():
          w=[]
          for l in L:
            i=ix.get(l[0]);r=None if i is None else R[i];w.append(('game started' if l[3]<=t else 'line gone') if r is None else 'number moved' if r['l']!=l[2] else 'injury listed' if r['q'] else 'under 3 books' if r['n']<3 else 'still allowed' if f'{i}{l[1]}' in OK[ss[0]] else 'another rule')
          why[k]=w
        sl={}
        for ss,(L,W,pr) in E['s'].items():
          legs=tuple((R[i]['_k'],s,R[i]['l'],t+R[i]['_t']/1000) for i,s in L);pp=math.prod((R[i]['f'] if s=='o' else 1-R[i]['f']) for i,s in L);mm=math.prod((R[i]['om'] if s=='o' else R[i]['um']) for i,s in L);nev+=1
          if len({R[i]['g'] for i,_ in L})==len(L):bad+=abs(pp*mm*BASE[len(L)]-W)>1e-6
          k=ss+'|'.join(sorted(f'{l[0]}~{l[1]}~{l[2]}' for l in legs));sl[ss]=(k,W);old.setdefault(k,(ss,legs));ev[k]=W;why.setdefault(k,['still allowed']*len(legs))
        ar={ss:{k:([(R[i]['_k'],s_,R[i]['l']) for i,s_ in v[0]],v[1]) if v else None for k,v in x.items()} for ss,x in E['a'].items()}
        N[d].append(dict(ar=ar,t=t,m=round((first-t)/60),R={r['_k']:r for r in R},s=sl,ev=ev,why=why,ok={sd:[(R[int(z[:-1])]['_k'],z[-1]) for z in OK[sd]] for sd in 'bo'}))
      N[d][0]['legs']={k:v for k,v in old.items()};print('SW',SP,'day done, boards',len(tt),'minutes',round((time.time()-tz)/60,1),flush=True)
    b.close()
finally:srv.kill()
print('SW',SP,'slips made',nev,'slip values that did not match',bad,'page errors',len(pe),pe[:1])
pickle.dump(N,open('/tmp/swap.pkl','wb'))
rnd=random.Random(5);UNK=lambda q:any(r['_a']=='x' for r,_ in q);won=lambda r,s,l:None if r['_a'] is None or r['_a']=='x' else int((r['_a']>l)==(s=='o'))
def ci(G,n=2000):  # G: day -> list of numbers, average with whole days redrawn
  z=[(sum(v),len(v)) for v in G.values() if v]
  if len(z)<3:return float('nan'),float('nan')
  x=sorted((lambda k:sum(a for a,_ in k)/sum(c for _,c in k))(rnd.choices(z,k=len(z))) for _ in range(n));return x[int(.025*n)],x[int(.975*n)-1]
pct=lambda a,b:100*(a/b-1);avg=lambda v:st.mean(v) if v else float('nan')
CH=[];n=same=0;why=collections.Counter()
for di,d in enumerate(sorted(N)):
  LG_=N[d][0]['legs'];lockb=max((i for i,x in enumerate(N[d]) if x['m']>0),default=0)
  for i in range(len(N[d])-1):
    A,B=N[d][i],N[d][i+1]
    for ss in A['s']:
      if ss not in B['s']:continue
      n+=1;a,b=A['s'][ss][0],B['s'][ss][0]
      if a==b:same+=1;continue
      la,lb=LG_[a][1],LG_[b][1];kb={x[:3] for x in lb};ka={x[:3] for x in la};w=B['why'][a];out=[(l,y) for l,y in zip(la,w) if l[:3] not in kb];inn=[l for l in lb if l[:3] not in ka];why.update(y for _,y in out)
      c=dict(day=di,board=i,m=B['m'],ss=ss,forced=int(any(y!='still allowed' for y in w)),why=';'.join(sorted({y for _,y in out if y!='still allowed'})) or 'choice',nout=len(out),gain=None);CH.append(c)
      if c['forced']:continue
      c['gain']=pct(B['ev'][b],B['ev'][a]);X=[(B['R'][l[0]],l) for l,_ in out];Y=[(B['R'][l[0]],l) for l in inn];c['id']=hash((d,i,tuple(sorted(l[:3] for l,_ in out)),tuple(sorted(l[:3] for l in inn))))
      sgx=lambda L:len({B['R'][l[0]]['g'] for l in L})<len(L)
      c['sg']=int(sgx(la) or sgx(lb));c['pred']=100*(avg([val(r,l[1]) for r,l in Y])-avg([val(r,l[1]) for r,l in X]))
      f=lambda q:[(won(r,l[1],l[2]),r['om'] if l[1]=='o' else r['um'],r['f'] if l[1]=='o' else 1-r['f']) for r,l in q if r['_a'] not in(None,'x')];p,q=f(X),f(Y);c['vo'],c['vi']=len(X)-len(p),len(Y)-len(q)
      c['real']=100*(avg([y*m/.5373 for y,m,_ in q])-avg([y*m/.5373 for y,m,_ in p])) if p and q and not UNK(X) and not UNK(Y) else None
      c['ho'],c['hi'],c['so'],c['si']=[round(100*v,2) for v in(avg([z[0] for z in p]),avg([z[0] for z in q]),avg([z[2] for z in p]),avg([z[2] for z in q]))]
      mv=set()
      for r,l in X:
        o=A['R'].get(l[0])
        if o and val(r,l[1])-val(o,l[1])<=-.01:
          if (o['f']-r['f'])*(1 if l[1]=='o' else -1)>=.004:mv.add('books')
          if (o['om']-r['om'] if l[1]=='o' else o['um']-r['um'])>=.01:mv.add('Underdog')
      c['moved']='both' if len(mv)>1 else mv.pop() if mv else 'old legs held their value'
      nx=N[d][i+2] if i+2<len(N[d]) else None;c['next']=pct(nx['ev'][b],nx['ev'][a]) if nx and nx['ev'].get(a) and nx['ev'].get(b) else None
      z=N[d][lockb];c['lock']=pct(z['ev'][b],z['ev'][a]) if i+1<lockb and z['ev'].get(a) and z['ev'].get(b) else None
print(f'\nSW {SP} ===== 1. BOARD TO BOARD: {n} comparisons, same slip {same} ({100*same/max(1,n):.0f}%), a leg no longer allowed {sum(c["forced"] for c in CH)}, pure choices {sum(1-c["forced"] for c in CH)}');print('SW legs swapped out, why',dict(why.most_common()))
U={}
for c in CH:
  if not c['forced']:U.setdefault(c['id'],c)
U=list(U.values());BINS=[('worse, under -1%',-999,-1),('near-tie, -1 to 1%',-1,1),('small, 1 to 3%',1,3),('meaningful, 3%+',3,9999),('ALL',-9999,9999)]
def line(tag,q):
  r=[c for c in q if c['real'] is not None]
  if len(r)<8:return print(f'SW   {tag}: {len(r)}, too few')
  G=collections.defaultdict(list);[G[c['day']].append(c['real']) for c in r];lo,hi=ci(G);k=[c for c in q if c['next'] is not None];z=[c for c in q if c['lock'] is not None]
  print(f"SW   {tag}: {len(r)} swaps, {len(G)} days | slip gain {avg([c['gain'] for c in r]):+.1f}% | leg value difference expected {avg([c['pred'] for c in r]):+.1f}, RESULT {avg([c['real'] for c in r]):+.1f} [{lo:+.1f} {hi:+.1f}] | in: said {avg([c['si'] for c in r]):.1f} hit {avg([c['hi'] for c in r]):.1f} | out: said {avg([c['so'] for c in r]):.1f} hit {avg([c['ho'] for c in r]):.1f}"+(f" | next board {len(k)}: said {avg([c['gain'] for c in k]):+.1f}% kept {avg([c['next'] for c in k]):+.1f}%" if k else '')+(f" | last board before the first game {len(z)}: said {avg([c['gain'] for c in z]):+.1f}% kept {avg([c['lock'] for c in z]):+.1f}%" if z else ''))
print(f'\nSW {SP} ===== 2. PURE CHOICES, each swap once, by RESULT')
for t,a,b in BINS:line(t,[c for c in U if a<=c['gain']<b])
for t,k in(('Overs + unders','b'),('Overs only','o')):line(t+', 3%+',[c for c in U if c['ss'][0]==k and c['gain']>=3])
for t,f in(('before the first game',lambda c:c['m']>0),('after it',lambda c:c['m']<=0)):line(t+', 3%+',[c for c in U if f(c) and c['gain']>=3])
line('all different games, 3%+',[c for c in U if not c['sg'] and c['gain']>=3]);line('a shared game, 3%+',[c for c in U if c['sg'] and c['gain']>=3]);line('all different games, ALL',[c for c in U if not c['sg']])
h=sorted({c['day'] for c in U});H1=set(h[:len(h)//2])
line('first half of the days, 3%+',[c for c in U if c['day'] in H1 and c['gain']>=3]);line('second half, 3%+',[c for c in U if c['day'] not in H1 and c['gain']>=3])
print(f'\nSW {SP} ===== 3. WHAT MOVED on the legs that left')
for k in('books','Underdog','both','old legs held their value'):line(k,[c for c in U if c['moved']==k])
print('SW   void legs in swaps: out',sum(c['vo'] for c in U),'in',sum(c['vi'] for c in U))
sg_=lambda R,L:len({R[l[0]]['g'] for l in L})<len(L)
def settle(R,L):
  y=[(won(R[l[0]],l[1],l[2]),R[l[0]]['om'] if l[1]=='o' else R[l[0]]['um']) for l in L];y=[z for z in y if z[0] is not None]
  if any(R[l[0]]['_a']=='x' for l in L):return None
  return 1 if not y else 0 if any(z[0]==0 for z in y) else BASE[len(y)]*math.prod(z[1] for z in y)
AR=[]
for di,d in enumerate(sorted(N)):
  I=[i for i,x in enumerate(N[d]) if x['m']>0]
  for i in I:
    for ss,x in N[d][i]['ar'].items():
      if any(v is None for v in x.values()):continue
      R_=N[d][i]['R']
      for k,(L,W_) in x.items():
        y=[(won(R_[l[0]],l[1],l[2]),R_[l[0]]['om'] if l[1]=='o' else R_[l[0]]['um'],R_[l[0]]['f'] if l[1]=='o' else 1-R_[l[0]]['f']) for l in L if R_[l[0]]['_a'] not in(None,'x')]
        AR.append(dict(day=di,m=N[d][i]['m'],last=i==I[-1],ss=ss,arm=k,W=W_,sg=int(sg_(R_,L)),any_sg=int(any(sg_(R_,v[0]) for v in x.values())),back=settle(R_,L),leg=100*avg([a*b/.5373 for a,b,_ in y]) if y else None,hit=100*avg([a for a,_,_ in y]) if y else None,said=100*avg([c for _,_,c in y]) if y else None,legs=tuple(sorted(L)),n=len(L)))
NAME=dict(A='A Auto now',B='B Auto, no matchup or form',C='C whole slip',D='D whole slip, no matchup or form')
def arms(tag,q):
  K=collections.defaultdict(dict);[K[x['day'],x['m'],x['ss']].__setitem__(x['arm'],x) for x in q if x['leg'] is not None and x['back'] is not None];K={k:v for k,v in K.items() if len(v)==4}
  if len(K)<10:return print(f'SW  {tag}: {len(K)} slips, too few')
  print(f"SW  {tag}: {len(K)} slips an arm, {len({k[0] for k in K})} days")
  def dm(f):
    G=collections.defaultdict(list);[G[k[0]].append(f(v)) for k,v in K.items()];return {d:[st.mean(v)] for d,v in G.items()}
  for a in 'ABCD':
    v=[x[a] for x in K.values()];df=sum(x[a]['legs']!=x['A']['legs'] for x in K.values());g=dm(lambda x:x[a]['leg']-x['A']['leg']);lo,hi=ci(g);h_=dm(lambda x:x[a]['back']);bl,bh=ci(h_)
    print(f"SW    {NAME[a]}: differs from A {100*df/len(K):.0f}% | estimated back {avg([x['W'] for x in v]):.3f} | legs said {avg([x['said'] for x in v]):.1f} hit {avg([x['hit'] for x in v]):.1f}, leg value {avg([x['leg'] for x in v]):.1f}, against A by day {avg([z[0] for z in g.values()]):+.1f} [{lo:+.1f} {hi:+.1f}] | won {sum(x['back']>0 for x in v)}, real back {avg([z[0] for z in h_.values()]):.2f} [{bl:.2f} {bh:.2f}]")
print(f'\nSW {SP} ===== 4. FOUR WAYS TO BUILD A SLIP')
for t,f in(('last board, ALL slips',lambda x:x['last']),('last board, different games',lambda x:x['last'] and not x['any_sg']),('last board, a shared game (full price, too high)',lambda x:x['last'] and x['any_sg']),('all boards before the first game, different games',lambda x:not x['any_sg']),('last board, different games, Overs + unders',lambda x:x['last'] and not x['any_sg'] and x['ss'][0]=='b'),('last board, different games, Overs only',lambda x:x['last'] and not x['any_sg'] and x['ss'][0]=='o')):arms(t,[x for x in AR if f(x)])
if SP=='nfl':
  C8=collections.Counter()
  for d in N:
    for tag,bd in(('last board',[x for x in N[d] if x['m']>0][-1]),('5 hours early',N[d][0])):
      for k,r in bd['R'].items():
        o=FL.get((d,*k.split('|',1)))
        if o is None:continue
        C8[tag+' lines']+=1;C8[tag+' different']+=any((r.get(z) or 0)!=(o.get(z) or 0) for z in('ru','cu','tp'));C8[tag+' matchup different']+=(r.get('rk') or 0)!=(o.get('rk') or 0)
  print('\nSW nfl ===== B. OLD NOTES AGAINST NOTES FROM THE BOARD',dict(C8))
print(f'\nSW {SP} ===== 5. CHECK: every allowed leg on the last board before the first game')
for sd,t in(('b','Overs + unders'),('o','Overs only')):
  q=[(N[d][i]['R'][k],s,di) for di,d in enumerate(sorted(N)) for i in [max(j for j,x in enumerate(N[d]) if x['m']>0)] for k,s in N[d][i]['ok'][sd]];q=[(r,s,x) for r,s,x in q if r['_a'] not in(None,'x')]
  for w in(('all','ou'),('overs','o'),('unders','u')):
    z=[x for x in q if x[1] in w[1]]
    if len(z)>30:
      G=collections.defaultdict(list);[G[x].append(100*(won(r,s,r['l'])-(r['f'] if s=='o' else 1-r['f']))) for r,s,x in z];lo,hi=ci(G);print(f"SW   {t}, {w[0]}: {len(z)}, said {100*avg([r['f'] if s=='o' else 1-r['f'] for r,s,_ in z]):.1f} hit {100*avg([won(r,s,r['l']) for r,s,_ in z]):.1f}, off {avg([y for v in G.values() for y in v]):+.1f} [{lo:+.1f} {hi:+.1f}], back {avg([won(r,s,r['l'])*(r['om'] if s=='o' else r['um'])/.5373 for r,s,_ in z]):.3f}")
v=[c['real'] for c in U if c['real'] is not None and c['gain']>=3]
if len(v)>20:
  G=collections.defaultdict(list);[G[c['day']].append(c['real']) for c in U if c['real'] is not None and c['gain']>=3];lo,hi=ci(G);w=(hi-lo)/2;pr=avg([c['pred'] for c in U if c['real'] is not None and c['gain']>=3]);print(f"SW   to settle an expected difference of {pr:+.1f} at this spread takes about {len(G)*((w*1.43)/pr)**2:.0f} days (80 of 100 tries)" if pr>0 else 'SW   no expected difference')
# 7 leak check, added after the football picks looked too good
LK=collections.defaultdict(dict);nt=collections.Counter();NOTE={}
for d in DAY:
  for b in DAY[d]:
    h_=SP=='nba' or (d,b['p'],b['mk']) in FL;NOTE[d,b['p']+'|'+b['mk']]=h_
    if SP=='nfl':nt[b['mk'],'notes' if h_ else 'NONE']+=1
for d in N:
  gm=len(GMS[d])
  for k,(ss,L) in N[d][0]['legs'].items():
    for l in L:
      r=next((x['R'][l[0]] for x in N[d] if l[0] in x['R'] and x['R'][l[0]]['l']==l[2]),None)
      if r and r['_a'] not in(None,'x'):LK[d,l[0],l[1]]=dict(y=won(r,l[1],l[2]),f=r['f'] if l[1]=='o' else 1-r['f'],n=NOTE[d,l[0]],gm=gm,s=l[1],d=d)
def lk(t,q):
  if len(q)<10:return print('SW   ',t,len(q),'too few')
  G=collections.defaultdict(list);[G[x['d']].append(100*(x['y']-x['f'])) for x in q];lo,hi=ci(G);print(f"SW   {t}: {len(q)} different legs, {len(G)} days, said {100*avg([x['f'] for x in q]):.1f} hit {100*avg([x['y'] for x in q]):.1f}, off by [{lo:+.1f} {hi:+.1f}]")
Q=list(LK.values());print(f'\nSW {SP} ===== 7. EVERY DIFFERENT LEG AUTO EVER PICKED, counted once')
lk('all',Q);lk('overs',[x for x in Q if x['s']=='o']);lk('unders',[x for x in Q if x['s']=='u']);lk('with rule notes',[x for x in Q if x['n']]);lk('without',[x for x in Q if not x['n']]);lk('days with one game',[x for x in Q if x['gm']==1]);lk('2 to 4 games',[x for x in Q if 1<x['gm']<5]);lk('5+ games',[x for x in Q if x['gm']>4])
import csv
ids={c['id']:j+1 for j,c in enumerate(U)}
with open(f'{OUT}/{SP}_changes.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('sport day_number board_number minutes_before_first_game slip leg_not_allowed reason legs_swapped swap_number slip_gain_pct leg_value_expected_diff leg_value_result_diff out_said out_hit in_said in_hit void_out void_in what_moved gain_kept_next_board_pct gain_kept_last_board_pct shared_game'.split())
  F=lambda v:'' if v is None or v!=v else round(v,2) if isinstance(v,float) else v
  for c in CH:w.writerow([SP,c['day']+1,c['board']+1,c['m'],c['ss'],c['forced'],c['why'],c['nout'],ids.get(c.get('id'),'')]+[F(c.get(k)) for k in('gain','pred','real','so','ho','si','hi','vo','vi','moved','next','lock','sg')])
with open(f'{OUT}/{SP}_arms.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('sport day_number minutes_before_first_game last_board slip arm shares_a_game any_arm_shares_a_game same_legs_as_A estimated_back legs_said legs_hit leg_value_result real_back'.split());A1={(x['day'],x['m'],x['ss']):x['legs'] for x in AR if x['arm']=='A'}
  for x in AR:w.writerow([SP,x['day']+1,x['m'],int(x['last']),x['ss'],x['arm'],x['sg'],x['any_sg'],int(x['legs']==A1[x['day'],x['m'],x['ss']])]+[F(x[k]) for k in('W','said','hit','leg','back')])
