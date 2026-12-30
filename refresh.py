"""REFRESH.md, run. Totals only."""
import json,os,sys,subprocess,time,shutil,collections,statistics as st
from datetime import datetime
from playwright.sync_api import sync_playwright
KB='/tmp/kb';M=json.load(open(KB+'/MANIFEST.json'));B={}
for e in M['copies']:
  for n,f in e['files'].items():
    if n.endswith('board.json'):B.setdefault(f['board_made'],f'{KB}/files/'+f['sha256'])
for f in sys.argv[1:]:
  a=json.load(open(f)).get('at')
  if a not in B:B[a]=f
T=sorted(B);HOOK='function start(BOARD){\n';d='/tmp/site';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);t=open('index.html').read();assert t.count(HOOK)==1;open(d+'/index.html','w').write(t.replace(HOOK,HOOK+'window.__ev=c=>eval(c);'))
JS=r'''(P=>{const out={},set=(sp,x)=>{S.sp=sp;S.g={};S.own={};S.fx='';S.bo='';S.side={...(typeof S.side=='object'?S.side:{}),[sp]:x};sides();OM={}};book('ud');S.ap='ud';
const row=(sp,l)=>DATA[sp].rows.find(d=>d.id==l[0]),EV=(sp,L)=>{const X=L.map(l=>({d:row(sp,l),s:l[1],l:l[2]}));if(X.some(x=>!x.d||x.d.l!=x.l||live(x.d)||!mu(x.d,x.s)))return null;const w=worth(X,0,0);return w?w.W:null};
for(const sp of ['nba','nfl'])for(const side of ['b','o']){set(sp,side);const p=new Map(pool().map(x=>[x.d.id+'~'+x.s,1])),R={slips:{},day:day()};
 for(const z of [3,4,5]){let L=[];try{L=shuf(z)[0]||[]}catch(e){}if(L.length==z)R.slips[z]={L:L.map(x=>[x.d.id,x.s,x.d.l]),W:worth(L,0,0).W}}
 R.old=P.filter(o=>o.sp==sp&&o.side==side).map(o=>({k:o.k,W:EV(sp,o.L),legs:o.L.map(l=>{const q=DATA[sp].rows.filter(d=>d.id==l[0]),d=q.find(d=>d.l==l[2])||q[0];if(!d)return{r:'gone from the board'};const v=vs(d,l[1]),sc=pscore(d,l[1]);return{r:live(d)?'started':d.l!=l[2]?'number moved':d.q?'questionable':d.n<3?'under 3 books':p.has(l[0]+'~'+l[1])?'still allowed':'dropped by another rule',v,sc,f:fs(d,l[1]),x:mu(d,l[1])}})}));
 if(side=='b')R.rows=DATA[sp].rows.map(d=>[d.id,d.p,d.m,d.l,(DATA[sp].games.find(g=>g.k==d.g)||{}).t||'',d.f,d.om||0,d.um||0,d.q?1:0,d.n,d.d]);
 out[sp+side]=R}return out})'''
srv=subprocess.Popen([sys.executable,'-m','http.server','8941','-d',d,'--bind','127.0.0.1'],stderr=-3,stdout=-3);time.sleep(1);TAB={};PM={};H=[];S={}  # S: every slip ever made
try:
  with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    for i,a in enumerate(T):
      shutil.copy(B[a],d+'/board.json');c=b.new_context(viewport=dict(width=390,height=844),timezone_id='America/Chicago');g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(1));g.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url else r.abort());g.clock.install(time=a);g.add_init_script("localStorage.setItem('propboard-pass',"+json.dumps(os.environ['BOARD_PASS'])+")")
      g.goto('http://127.0.0.1:8941/');g.wait_for_selector('#nav button',timeout=60000);g.clock.run_for(1200);g.clock.set_fixed_time(a);ask=[dict(k=k,sp=k[0:3],side=k[3],L=v['L']) for k,v in S.items()]
      R=g.evaluate('([c,P])=>window.__ev(c)(P)',[JS,ask]);c.close()
      for sp in('nba','nfl'):TAB[i,sp]={r[0]+'~'+str(r[3]):r for r in R[sp+'b']['rows']};PM[i,sp]={(r[10],r[1],r[2]):r for r in R[sp+'b']['rows']}
      for ss,r in R.items():
        for z,s in r['slips'].items():S[f'{ss}|{z}|{i}']=dict(L=s['L'],W=s['W'],day=r['day'],i=i,ss=ss,z=z)
      H.append({o['k']:o for r in R.values() for o in r['old']});print('REFR board',i,'page errors',len(er),'slips',sum(len(r['slips']) for r in R.values()),flush=True)
    b.close()
finally:srv.kill()
json.dump(dict(T=T,S=S,H=H),open('/tmp/refresh.json','w'))
def reason(ss,i,l,r):  # i: the older board
  if r!='gone from the board':return r
  a=TAB[i,ss[:3]].get(l[0]+'~'+str(l[2]))
  if not a:return r
  if a[4] and a[4]<=T[i+1]:return 'game started'
  b=PM[i+1,ss[:3]].get((a[10],a[1],a[2]));return 'number moved' if b and b[3]!=a[3] else 'line taken down' if not b else 'other'
val=lambda r,s:(r[5]*r[6] if s=='o' else (1-r[5])*r[7])/.5373
def legmoves(name,keep):
  C=collections.Counter();A=collections.defaultdict(list)
  for ss in sorted({v['ss'] for v in S.values()}):
    if not keep(ss):continue
    for z in '345':
      for i in range(len(T)-1):
        a,b=f'{ss}|{z}|{i}',f'{ss}|{z}|{i+1}'
        if a not in S or b not in S or S[a]['day']!=S[b]['day'] or mins(i,i+1)>65:continue
        if any(x['r']!='still allowed' for x in H[i+1][a]['legs']):continue
        o,n=set(map(tuple,key(S[a]['L']))),set(map(tuple,key(S[b]['L'])));P,Q=TAB[i,ss[:3]],TAB[i+1,ss[:3]];mv=lambda l:(val(Q[l[0]+'~'+str(l[2])],l[1])-val(P[l[0]+'~'+str(l[2])],l[1])) if l[0]+'~'+str(l[2]) in P and l[0]+'~'+str(l[2]) in Q else None
        if o==n:continue
        out,inn=[(l,mv(l)) for l in o-n],[(l,mv(l)) for l in n-o]
        for l,m in out:
          C['dropped legs']+=1;C['dropped: worth fell 1%+' if m<=-.01 else 'dropped: worth rose 1%+' if m>=.01 else 'dropped: about the same']+=1;x,y=P[l[0]+'~'+str(l[2])],Q[l[0]+'~'+str(l[2])]
          if m<=-.01:u=6 if l[1]=='o' else 7;C['  fell because of: '+('both' if abs(x[5]-y[5])>=.004 and abs(x[u]-y[u])>=.01 else 'sportsbooks' if abs(x[5]-y[5])>=.004 else 'Underdog price')]+=1
        for l,m in inn:C['added legs']+=1;C['added: not on the board before' if m is None else 'added: worth rose 1%+' if m>=.01 else 'added: worth fell 1%+' if m<=-.01 else 'added: about the same']+=1
        fell=any(m<=-.01 for _,m in out);rose=any(m is None or m>=.01 for _,m in inn);k='an old pick got worse and a new one got better' if fell and rose else 'only an old pick got worse' if fell else 'only a new pick got better or appeared' if rose else 'no price moved 1%: a near-tie or a spread rule';A[k].append(pct(S[b]['W'],H[i+1][a]['W']))
  if A:
    print(f'\nREFR ===== WHICH PRICES MOVED, {name}, pure choices only');print('REFR',dict(C));[print(f'REFR   {k}: {len(v)} changes, gain {q(v)}') for k,v in sorted(A.items(),key=lambda x:-len(x[1]))]
mins=lambda a,b:(datetime.fromisoformat(T[b].replace('Z','+00:00'))-datetime.fromisoformat(T[a].replace('Z','+00:00'))).total_seconds()/60
key=lambda L:sorted((l[0],l[1],l[2]) for l in L);W=lambda k,i:S[k]['W'] if S[k]['i']==i else (H[i].get(k) or {}).get('W')
pct=lambda a,b:100*(a/b-1);q=lambda v:'none' if not v else f"n {len(v)} average {st.mean(v):+.2f}% middle {st.median(v):+.2f}% range {min(v):+.1f} to {max(v):+.1f}"
def study(name,keep):
  ch=[];n=same=0;why=collections.Counter()
  for ss in sorted({v['ss'] for v in S.values()}):
    if not keep(ss):continue
    for z in '345':
      for i in range(len(T)-1):
        a,b=f'{ss}|{z}|{i}',f'{ss}|{z}|{i+1}'
        if a not in S or b not in S or S[a]['day']!=S[b]['day'] or mins(i,i+1)>65:continue
        n+=1
        if key(S[a]['L'])==key(S[b]['L']):same+=1;continue
        o=H[i+1][a];nk=set(map(tuple,key(S[b]['L'])));dr=[(l,x) for l,x in zip(S[a]['L'],o['legs']) if tuple(l) not in nk];[why.update([reason(ss,i,l,x['r'])]) for l,x in dr]
        ch.append(dict(a=a,b=b,i=i,m=mins(i,i+1),z=z,ss=ss,n=len(dr),forced=any(x['r']!='still allowed' for x in o['legs']),old=o['W'],new=S[b]['W'],r=[x['r'] for _,x in dr]))
  if not n:return
  print(f'\nREFR ===== {name}: boards compared {n}, same slip {same}, changed {n-same}');print('REFR legs swapped out, why',dict(why.most_common()))
  F=[c for c in ch if c['forced']];C=[c for c in ch if not c['forced'] and c['old']]
  print('REFR changes with a leg no longer allowed',len(F),'| pure choices',len(C))
  g=lambda c:pct(c['new'],c['old']);print('REFR gain of a pure choice, priced on the board that made it:',q([g(c) for c in C]))
  bins=[('worse, under -1%',-99,-1),('near-tie, -1 to 1%',-1,1),('small, 1 to 3%',1,3),('meaningful, 3%+',3,999)]
  def later(c,j):
    if j is None or j>=len(T):return None
    x,y=(H[j].get(c['a']) or {}).get('W'),(H[j].get(c['b']) or {}).get('W');return pct(y,x) if x and y else None
  def last(c):
    for j in range(len(T)-1,c['i']+1,-1):
      if S[c['a']]['day']==S.get(f"{c['ss']}|{c['z']}|{j}",{}).get('day',S[c['a']]['day']):
        v=later(c,j)
        if v is not None:return v
  for nm,lo,hi in bins+[('ALL pure choices',-999,9999)]:
    G=[c for c in C if lo<=g(c)<hi];x=[(g(c),later(c,c['i']+2)) for c in G];x=[v for v in x if v[1] is not None];y=[(g(c),last(c)) for c in G];y=[v for v in y if v[1] is not None]
    print(f"REFR   {nm}: {len(G)} ({100*len(G)/max(1,len(C)):.0f}%)"+(f" | on the next board, {len(x)}: said {st.mean(a for a,_ in x):+.2f}%, kept {st.mean(b for _,b in x):+.2f}%" if x else '')+(f" | on the last open board, {len(y)}: said {st.mean(a for a,_ in y):+.2f}%, kept {st.mean(b for _,b in y):+.2f}%, still ahead {100*sum(b>0 for _,b in y)/len(y):.0f}%" if y else ''))
  # what moved: the old legs got worse, the new ones got better, or the new slip was already as good before
  D=[]
  for c in C:
    wo,wn=S[c['a']]['W'],None  # the new slip on the older board cannot be asked in time order, so split by the old slip only
    D.append(pct(c['old'],wo))
  if D:print('REFR the old slip itself, from its own board to this one:',q(D),'| lost 1% or more',sum(x<=-1 for x in D),'of',len(D))
  for lo,hi in((0,5),(5,20),(20,40),(40,66)):
    G=[c for c in ch if lo<=c['m']<hi]
    if G:print(f'REFR   boards {lo} to {hi} minutes apart: changed {len(G)}, legs swapped on average {st.mean(c["n"] for c in G):.1f}')
def hold(name,keep):
  R=collections.defaultdict(list)
  for ss in sorted({v['ss'] for v in S.values()}):
    if not keep(ss):continue
    for z in '345':
      for dy in sorted({v['day'] for v in S.values()}):
        I=[i for i in range(len(T)) if (s:=S.get(f'{ss}|{z}|{i}')) and s['day']==dy]
        if len(I)<6:continue
        for th in(0,1,2,3,5,None):
          cur=f'{ss}|{z}|{I[0]}';chg=forced=legs=0;V=[]
          for i in I[1:]:
            now=f'{ss}|{z}|{i}';o=H[i][cur];bad=o['W'] is None or any(x['r']!='still allowed' for x in o['legs']);diff=key(S[cur]['L'])!=key(S[now]['L'])
            if diff and (th is None or bad or pct(S[now]['W'],o['W'])>=th):forced+=bad;chg+=1;legs+=len(set(map(tuple,key(S[cur]['L'])))-set(map(tuple,key(S[now]['L']))));cur=now
            V.append(pct(W(cur,i),S[now]['W']))
          R[th].append((chg,forced,W(cur,I[-1]),legs,st.mean(V)))
  if not R:return
  print(f'\nREFR ===== HOLDING THE SLIP, {name}, {len(R[None])} slip paths')
  for th in(None,0,1,2,3,5):
    v=R[th];w=[x[2] for x in v if x[2]];print(f"REFR   {'Auto as now' if th is None else f'switch only for {th}%+ or when forced'}: changes {st.mean(x[0] for x in v):.1f} a slip (forced {st.mean(x[1] for x in v):.1f}), legs swapped {st.mean(x[3] for x in v):.1f}, on an average board {st.mean(x[4] for x in v):+.2f}% against Auto")
for nm,k in(('NBA, all',lambda s:s[:3]=='nba'),('NBA, Overs + unders',lambda s:s=='nbab'),('NBA, Overs only',lambda s:s=='nbao'),('NFL, all',lambda s:s[:3]=='nfl')):study(nm,k);legmoves(nm,k);hold(nm,k)
