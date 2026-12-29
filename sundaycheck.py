"""Locks: the app's saved board against the month test, pick by pick, on the days both have (Dec 28, 2026). The month test counted about 8 Locks picks a day, the saved Sunday board had none: which is right? Pulls the missing games, saves nothing. Totals only."""
import os,sys,io,json,csv,zipfile,subprocess,pickle,collections,statistics as st
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);os.chdir(H)
import hist,offs
hist.main();offs.pull()
s=open('check.py').read();a="n=len(h),ru=mk in RU";i=s.rindex(a);s=s[:i]+"ex=len(N.get(l,{})),st=x['seg'][-1][0],bs=min([v[-1][0] for p_,m_,b_,v in BKS.get(x['g'],[]) if v and m_==mk and key(p_)==NAMEK[x['g']].get(x['p'])] or [-1]),"+s[i:];open('check.py','w').write(s)
R6=open('rebuild6.py').read();h=R6[R6.index("HOOK='''")+8:];h=h[:h.index("'''")].replace("'ea','d')","'ea','d','ex','st','bs')")
T=open('twoleg.py').read();a="""  VER=[('now',{})""";assert T.count(a)==1
open('month_.py','w').write("import sys,os\n"+T.replace(a,"  import os\n"+'\n'.join('  '+l if l else l for l in h.split('\n'))+"\n"+a))
r=subprocess.run([sys.executable,'month_.py','month'],env=dict(os.environ,EXP='/tmp/qm.pkl'),capture_output=True,text=True);print('LK month','ok' if os.path.exists('/tmp/qm.pkl') else 'FAILED '+r.stderr[-900:])
Q=[r for r in pickle.load(open('/tmp/qm.pkl','rb'))[0] if '@' not in r['mk'] and r['s']=='u']
NO=('player_receptions','player_pass_interceptions');ok=lambda r:r['f']>=.56 and r['raw']>=.93 and r['mk'] not in NO
from common import unlock
subprocess.run(['git','fetch','-q','--depth','1','origin','history'],check=True)
z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(subprocess.run(['git','show','FETCH_HEAD:history.json'],check=True,capture_output=True).stdout))))
R=[r for n in z.namelist() if n.startswith('log/lines-') for r in csv.DictReader(io.StringIO(z.read(n).decode())) if r['sport']=='nfl' and r['line']];A={(r['date'],r['pid'],r['market']):r for r in R}
F=lambda v:float(v or 0)
for d in sorted({r['d'] for r in Q}):
  q=[r for r in Q if r['d']==d];c=[r for r in q if ok(r)];print(f"LK {d} games {len({r['g'] for r in q})} unders {len(q)} at 56%+ {sum(r['f']>=.56 for r in q)} fit {len(c)} hit {sum(r['y'] for r in c)}, rushing {sum('rush' in r['mk'] and 'reception' not in r['mk'] for r in c)}")
C=[r for r in Q if ok(r)]
print('LK all fits',len(C),'| no book on the same number',sum(r['ex']==0 for r in C),'| 1 or 2',sum(r['ex'] in(1,2) for r in C),'| 3+',sum(r['ex']>=3 for r in C),'| back: 0 books',*[f"{n}: {len(v)} hit {sum(r['y'] for r in v)} back {st.mean(r['y']*r['dec'] for r in v):.2f};" for n,v in((k,[r for r in C if g(r)]) for k,g in(('none',lambda r:r['ex']==0),('1-2',lambda r:r['ex'] in(1,2)),('3+',lambda r:r['ex']>=3))) if v])
q=[r for r in C if r['bs']>=0];print('LK books last moved within 30 min of kickoff',sum(r['bs']<.5 for r in q),'of',len(q),'| Underdog last moved, hours before, middle',round(st.median(r['st'] for r in C),1))
print('LK by kind',collections.Counter(r['mk'][7:] for r in C).most_common(12))
for nm,B in(('every under',Q),('fits',C)):
  m=[(r,A[r['d'],r['p'],r['mk']]) for r in B if (r['d'],r['p'],r['mk']) in A];same=[(r,a) for r,a in m if F(a['line'])==r['l'] and a['um'] and a['fair']]
  print(f"LK against the app, {nm}: {len(B)}, days both have {sum(r['d']>='2026-12-25' for r in B)}, found {len(m)}, same number {len(same)}")
  if same:print(f"   test chance {st.mean(r['f'] for r,a in same):.3f} app {st.mean(1-F(a['fair']) for r,a in same):.3f} | test pays {st.mean(r['dec'] for r,a in same):.3f} app {st.mean(1.87*F(a['um']) for r,a in same):.3f} | app 56%+ {sum(1-F(a['fair'])>=.56 for r,a in same)} | app fair price {sum((1-F(a['fair']))*F(a['um'])/.5373>=.93 for r,a in same)} | off by 3+ points {sum(abs(r['f']-1+F(a['fair']))>=.03 for r,a in same)} | app books 3+ {sum(F(a['books'])>=3 for r,a in same)}")
for d in('2026-12-25','2026-12-26','2026-12-27'):
  for n,g in(('as built',lambda r:0),('rushing first',lambda r:not('rush' in r['mk'] and 'reception' not in r['mk']))):
    K=sorted((r for r in C if r['d']==d),key=lambda r:(g(r),-r['f'],-r['dec'],r['p']));b=next((r for r in K if r['g']!=K[0]['g']),None)
    print('LK PAIR',d,n,f"{K[0]['y']+b['y']} of 2" if b else 'none')
