"""How long a Customize search takes on full boards, and whether anything in it changes. Processor slowed 4 times."""
import sys;src=open('/home/claude/fx/pagetest.py').read().split("bad=0\n")[0].replace('8981','8975');exec(src);import glob
P={'live':'/home/claude/prop-board/index.html','cap3':'/tmp/cap3.html','cap24':'/tmp/cap24.html'}
for k,f in P.items():os.makedirs(f'{ROOT}/{k}',exist_ok=True);t=open(f).read();open(f'{ROOT}/{k}/index.html','w').write(t.replace(H,H+'window.__ev=c=>eval(c);'))
D27=json.loads(open('/home/claude/fx/unit/data.js').read()[13:-1].replace('<\\/','</'))
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for name,(D,at),sps in(('practice, 9 NBA games',plain('/tmp/nine.json'),('nba',)),('Dec 27 test board',(D27,'2026-12-27T15:00:00Z'),('nba','nfl'))):
    put(D,at);R={}
    for k in P:
      c,g,er,E=opn(b,k,at);cd=c.new_cdp_session(g);cd.send('Emulation.setCPUThrottlingRate',{'rate':4});g.evaluate("(()=>{const i=document.createElement('iframe');document.body.append(i);const p=i.contentWindow.performance;window.__pf=()=>p.now()})()")
      for sp in sps:
        o=[];tt=[]
        for side in('b','o'):
          for z in(3,4,5):
            for by in('h','p'):
              v=E(f"(()=>{{S.sp='{sp}';S.g={{}};S.side={{...S.side,{sp}:'{side}'}};S.sz={z};sides();OM={{}};CZM={{}};Object.assign(cz(),{{m:'{by}',h:20,p:8,lk:[],k:0,hd:null,mn:0,us:false}});czbase();const t=window.__pf(),V=czall('{by}'),d=window.__pf()-t;const T=czstops('{by}',V);const L=T.map(t=>{{cz()['{by}']=t;const w=cur();return w.map(x=>x.d.id).sort().join()+'|'+(w.length?worth(w,0,0).p.toFixed(5)+'|'+worth(w,0,0).full.toFixed(3):'')}});return [d,L,V.length]}})()");tt.append(v[0]);o+=v[1]
        R[k,sp]=o;print(name,sp,k,f'search {sorted(tt)[len(tt)//2]:.0f} ms middle, {max(tt):.0f} ms slowest | stops {len(o)}',f"| different from live {sum(x!=y for x,y in zip(o,R['live',sp]))}" if len(o)==len(R['live',sp]) else '| number of stops differs',er[:1],flush=True)
      c.close()
finally:srv.kill()
