"""8 and 1: the chance saved with a slip against the one the page shows, and the payout ranges, on the test boards."""
import sys,json,glob,os
sys.path.insert(0,'/home/claude/fx');src=open('/home/claude/fx/pagetest.py').read().split("bad=0\n")[0].replace('8981','8999');exec(src)
import shutil,importlib.util as iu;sp_=iu.spec_from_file_location('fxrun','/home/claude/fx/run.py');run=iu.module_from_spec(sp_);sp_.loader.exec_module(run)
E={'new':run.eng(run.NEW,'new')};run.C=run.O+'cache_before28'
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for now,d in(('2026-12-28T15:00:00Z','d28'),('2026-12-27T15:00:00Z','d27')):
    if d=='d27':run.C=run.O+'cache'
    w=run.O+'unit';shutil.rmtree(w,ignore_errors=True);os.makedirs(w+'/log');json.dump({'games':{}},open(w+'/notes.json','w'));D=run.go(E['new'],w,now,sorted(glob.glob(run.O+d+'/odds-*.json')));SL=json.load(open(w+'/log/slips.json'));put(D,now);c,g,er,E_=opn(b,'new',now)
    import collections;C=collections.Counter();ex=[]
    for s in SL:
      if not s.get('how'):C['no method saved, already started or graded']+=1;continue
      if s['how']=='tested':C['Game story, tested rate']+=1;continue
      r=E_("(()=>{S.sp='%s';OM={};const L=%s.map(([p,m,l,s])=>({d:DATA[S.sp].rows.find(d=>d.p==p&&d.m==m&&d.l==l),s}));if(L.some(x=>!x.d))return null;return [unp(L)?null:+odds(L).p.toFixed(4),+L.reduce((a,x)=>a*fs(x.d,x.s),1).toFixed(4),shares(L.map(x=>x.d.g))]})()"%(s['sport'],json.dumps([[l['p'],l['m'],l['l'],l['s']] for l in s['legs']])))
      if r is None and s['how']=='multiplied':r=[None,None,s['basis']=='shared']
      if r is None:C['row not found']+=1;continue
      if s['how']=='multiplied':r[1]=round(D['sports'][s['sport']]['swing'][''][str({9:3,94:4,95:5}[s['size']])]['prob'],4);s['shown']=round(s['shown'],4)
      want=r[1] if s['how']=='multiplied' else r[0];ok=(s['shown'] is None and want is None) or (want is not None and s['shown'] is not None and abs(want-s['shown'])<=.0002)
      C[f"{s['sport']} {s['how']} {'matches the page' if ok else 'DIFFERS'}"]+=1;C['game sharing agrees' if (s['basis']=='shared')==r[2] else 'game sharing DIFFERS']+=1
      if s['how']=='linked' and r[0]!=r[1]:C['slips where a tested pair moved the chance']+=1
      if not ok:ex.append((s['size'],s['shown'],want))
    print(d,dict(C),ex[:4],er);c.close()
finally:srv.kill()
