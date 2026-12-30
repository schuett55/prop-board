"""Point 5 of SWAPTEST2.md: four ways to build a slip on NEW days. Frozen Dec 30, 2026. python newdays.py
Reads the lines the app saves anyway (history branch), no odds requests, cannot write to the app. Prints only how many new days there are until 60 NBA days, then the one planned read."""
import io,csv,json,zipfile,subprocess,collections,os,sys,time,math,random,hashlib,statistics as st
START,NEED='2026-12-31',60
FP=hashlib.sha256(open(__file__,'rb').read()+open('live_index.html','rb').read()).hexdigest()[:12];FZ=open('NEWDAYS_FROZEN').read().split()[0] if os.path.exists('NEWDAYS_FROZEN') else None
print('ND fingerprint',FP,'frozen',FZ)
if FZ and FZ!=FP:sys.exit('ND STOPPED: not the frozen code')
from common import unlock
subprocess.run(['git','fetch','-q','--depth','1','origin','history'],check=True)
z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(subprocess.run(['git','show','FETCH_HEAD:history.json'],check=True,capture_output=True).stdout))))
R=[r for n in sorted(z.namelist()) if n.startswith('log/lines-') for r in csv.DictReader(io.StringIO(z.read(n).decode()))];F=lambda v:None if v in('',None) else float(v)
s=open('replay9.py').read();exec(compile(s[s.index("ENG=open('engine.py')"):s.index("ip=lambda a:100")],'labels','exec'))
def days(sp,new):
  D=collections.defaultdict(dict)
  for r in R:
    if r['sport']!=sp or (r['date']>=START)!=new or not r['pid'] or '@' in r['market'] or 'td' in r['market'] or 'sack' in r['market'] or r['market'] in('spreads','totals','h2h'):continue
    l,f,n=F(r['line']),F(r['fair']),F(r['books'])
    if l is None or not l%1 or f is None or not n:continue
    try:lab=LAB_(sp,r['market'])
    except KeyError:continue
    h=F(r['hit10']);k=0 if h is None else round(10*h) if h<=1 else round(h);rk=F(r['rank']);om,um=F(r['om']) or 0,F(r['um']) or 0
    x=dict(g=r['game'],p=r['pid'],t=r['team'],o='',pos=r.get('pos') or '',m=lab,l=l,f=f,n=int(n),om=om,um=um,lg=[] if h is None else [l+1]*k+[l-1]*(10-k),rk=int(rk) if rk else None,d=r['date'],q=0,_t=3600000,_a='x' if r['res']=='' else None if r['res']=='void' else float(r['res']))
    if sp=='nfl':
      x['ns']=1;x['tx']=tax(r['market'])
      if rk and rk>=25 and r['market'] in('player_rush_yds','player_rush_attempts','player_rush_longest'):x['ru']=1
      for c in('tp','cu'):
        if F(r.get(c)):x[c]=int(F(r[c]))
      if 'yds' in r['market'] and l<20:x['sy']=1
    D[r['date']][r['pid'],r['market']]=x
  return {d:list(v.values()) for d,v in D.items() if len({x['g'] for x in v.values()})>=3 and all(sum(x['_a']!='x' for x in v.values() if x['g']==g)>0 for g in {x['g'] for x in v.values()})}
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
def play(sp,D):
  os.makedirs('/tmp/site5',exist_ok=True);open('/tmp/site5/index.html','w').write(PAGE.replace(HOOK,HOOK+'window.__ev=c=>eval(c);'));K=os.environ['BOARD_PASS'];os.environ['BOARD_PASS']='practice-only-pass'
  import importlib,common;importlib.reload(common);D0=dict(games=[],rows=[],gl=[],swing={},swc=[],fits=[],hot={},mix={},story=[],rec=None);json.dump(dict(common.lock(json.dumps(dict(sports=dict(nfl=D0,nba=D0),cor=dict(rank=1,store=1,shown=False))).encode()),ver='x',at='2026-12-28T14:00:00Z'),open('/tmp/site5/board.json','w'))
  srv=subprocess.Popen([sys.executable,'-m','http.server','8955','-d','/tmp/site5'],stderr=-3,stdout=-3);time.sleep(1);O=[]
  try:
    with sync_playwright() as p:
      b=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=b.new_page();g.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort());g.clock.install(time='2026-12-28T14:00:00Z');g.add_init_script("localStorage.setItem('propboard-pass','practice-only-pass')");g.goto('http://localhost:8955/');g.wait_for_selector('#nav button',timeout=60000);g.clock.set_fixed_time('2026-12-28T14:00:01Z');g.evaluate('c=>window.__ev(c)',JS)
      for d,Q in sorted(D.items()):
        E=g.evaluate('a=>window.__run(a[0],a[1],[])',[sp,[{k:v for k,v in r.items() if k!='_a'} for r in Q]])
        for ss,x in E['a'].items():
          if any(v is None for v in x.values()):continue
          L={k:[(Q[i],s) for i,s in v[0]] for k,v in x.items()}
          if any(len({r['g'] for r,_ in v})<len(v) for v in L.values()):continue
          O.append((d,ss,{k:(x[k][1],v) for k,v in L.items()}))
  finally:srv.kill();os.environ['BOARD_PASS']=K
  return O
won=lambda r,s:int((r['_a']>r['l'])==(s=='o'))
def leg(v):
  if any(r['_a']=='x' for r,_ in v):return None
  y=[won(r,s)*(r['om'] if s=='o' else r['um'])/.5373 for r,s in v if r['_a'] is not None];return 100*st.mean(y) if y else None
for sp in('nba','nfl'):
  old=days(sp,False);new=days(sp,True);print(f'ND {sp} old days in the log {len(old)}, NEW days with 3+ games and all graded {len(new)} of {NEED if sp=="nba" else 30}')
  if '--check' in sys.argv and old:
    O=play(sp,old);print('ND works on old days, counts only: slips',len(O),'slips with every result known',sum(all(leg(v) is not None for _,v in x.values()) for _,_,x in O),'D differs from A',sum(sorted((r['p'],r['m'],s) for r,s in x['A'][1])!=sorted((r['p'],r['m'],s) for r,s in x['D'][1]) for _,_,x in O),'D estimated under A',sum(x['D'][0]<x['A'][0]-1e-9 for _,_,x in O))
  if len(new)<(NEED if sp=='nba' else 30):continue
  first=dict(sorted(new.items())[:NEED if sp=='nba' else 30]);O=play(sp,first);print(f'ND ===== {sp}, THE PLANNED READ, first {len(first)} new days')
  for a in 'BCD':
    G=collections.defaultdict(list)
    for d,ss,x in O:
      p,q=leg(x[a][1]),leg(x['A'][1])
      if p is not None and q is not None:G[d].append(p-q)
    m=[st.mean(v) for v in G.values()];rnd=random.Random(5);b=sorted(st.mean(rnd.choices(m,k=len(m))) for _ in range(4000));print(f"ND {a} against A, leg value by result: {st.mean(m):+.1f} [{b[100]:+.1f} {b[3899]:+.1f}], {len(m)} days"+(' <- MAIN QUESTION, pass only if the whole range is above 0' if a=='D' else ''))
