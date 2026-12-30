"""Bigger boards against EVERY allowed slip, counted one by one. How close the page's search gets at each slider stop. python big.py GAMES LINES_A_GAME LEGS BOARDS DAYS"""
import sys,random;ARG=[int(x) for x in sys.argv[1:6]];src=open('/home/claude/fx/pagetest.py').read().split("bad=0\n")[0].replace('8981',str(8900+ARG[0]*3+ARG[2]));exec(src)
F=open('/tmp/fixdir').read().strip();T=open(F+'/tests/test_page.py').read();ns={};i=T.index("D1,D2=");j=T.index("root=tempfile");exec("import json,math,itertools\n"+T[i:j],ns);row,board,gm=ns['row'],ns['board'],ns['gm'];M=['Points','Rebounds','Assists','Threes made','Steals','Blocks','Pts + reb','Pts + ast','Reb + ast','Turnovers']
P={'fix':F+'/index.html'};os.makedirs(f'{ROOT}/fix',exist_ok=True);t=open(F+'/index.html').read();open(f'{ROOT}/fix/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'))
ng,per,z,NB,days=ARG;rnd=random.Random(ng*100+per+z);W=[];tops=[];ms=[];tot=0
ALL='''((by,z,T)=>{const B=czbase(),G={};for(const x of B)(G[x.d.g]=G[x.d.g]||[]).push([fs(x.d,x.s),mu(x.d,x.s),x.d.p,x.d.m,x.d.t]);const K=Object.values(G),pay=BASE[z],best=T.map(()=>0);let n=0,top=0;const f=[1],x=[pay],st=[];
const go=(i,d)=>{if(d==z){n++;const F=f[d],X=x[d];const v=by=='h'?F:F>=.01?X:0;if(v>top)top=v;for(let k=0;k<T.length;k++)if(by=='h'?Math.abs(100*F-T[k])<=.6:Math.abs(X/T[k]-1)<=.03){const w=by=='h'?X:F;if(w>best[k])best[k]=w}return}
for(let j=i;j<=K.length-(z-d);j++)for(const y of K[j]){let c=0,bad=0;for(let q=0;q<d;q++){if(st[q][2]==y[2]){bad=1;break}c+=st[q][3]==y[3]}if(bad||c>1)continue;st[d]=y;f[d+1]=f[d]*y[0];x[d+1]=x[d]*y[1];go(j+1,d+1)}};go(0,0);return[n,top,best]})'''
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for n in range(NB):
    K=[f'{chr(65+i)*2}@{chr(78+i)*2}' for i in range(ng)];dy=['2026-12-29' if i<(ng if days==1 else ng//2+1) else '2026-12-30' for i in range(ng)];st=[f'Star {a}' for a in 'abcdefghijkl'];R=[]
    for i,g in enumerate(K):
      for j in range(per):
        nm=rnd.choice(st) if days>1 and rnd.random()<.3 else f'Man {chr(97+i)}{chr(97+j//2)}'
        if any(r['p']==nm and r['d']==dy[i] and r['g']!=g for r in R):continue
        m=rnd.choice(M)
        if any(r['p']==nm and r['g']==g and r['m']==m for r in R):continue
        R.append(row(nm,g,m,round(rnd.uniform(.44,.62),3),om=round(rnd.uniform(.84,1.04),3),side=j%2,d=dy[i]))
    put(board(R,[gm(g,dy[i]) for i,g in enumerate(K)]+[gm('YY@ZZ','2026-12-31')]),'2026-12-29T15:00:00Z');c,g,er,E=opn(b,'fix','2026-12-29T15:00:00Z',dict(sp='nba',v='picks',g=dict(nba=K),side=dict(nfl='b',nba='o')))
    for by in('h','p'):
      v=E(f"(()=>{{S.sz={z};S.side={{...S.side,nba:'o'}};sides();OM={{}};CZM={{}};Object.assign(cz(),{{m:'{by}',h:20,p:8,lk:[],k:0,hd:null,mn:0,us:false}});const t=performance.now(),V=czall('{by}'),d=performance.now()-t,T=czstops('{by}',V);return [d,T,T.map(t=>V.reduce((a,o)=>{'Math.abs(100*o.f-t)<=.6' if by=='h' else 'Math.abs(o.x/t-1)<=.03'}?Math.max(a,{'o.x' if by=='h' else 'o.f'}):a,0)),V.reduce((a,o)=>Math.max(a,o.{'f' if by=='h' else 'x'}),0)]}})()")
      a=E(ALL+f"('{by}',{z},{json.dumps(v[1])})");tot+=a[0];ms.append(v[0]);tops.append(1-v[3]/a[1]);W+=[1-x/y for x,y in zip(v[2],a[2]) if y]
    assert not er,er;c.close()
  W.sort();q=lambda f:100*W[int(f*(len(W)-1))];print(f'BIG {ng} games, {per} lines each, {z} legs, {days} day: {NB} boards, {tot:,} slips counted | {len(W)} slider stops, short of the true best: middle {q(.5):.2f}%, 95 of 100 under {q(.95):.2f}%, worst {q(1):.2f}% | ends of the slider worst {100*max(tops):.2f}% | search slowest {max(ms):.0f} ms',flush=True)
finally:srv.kill()
