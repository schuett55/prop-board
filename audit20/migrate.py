"""Records graded by the engine that is live now, handed to the new one. Nothing already graded may change, and it has to say what it can't stand behind."""
import json,csv,glob,shutil,os,sys
import run;O=run.O;E={'old':O+'e_old/engine.py','new':O+'e_new/engine.py'}
for app in('','pp'):
  a,w=f'{O}w_old{app}',f'{O}mig{app}';shutil.rmtree(w,ignore_errors=True);shutil.copytree(a,w);D=run.go(E['new'],w,'2026-12-29T16:00:00Z',[],app)
  s0,s1=[json.load(open(d+'/log/slips.json')) for d in(a,w)];q=[(x,y) for x,y in zip(s0,s1) if x['res']]
  print(app or 'ud','graded slips',len(q),'changed',sum(x!=y for x,y in q),'| dropped',len(s0)-len(s1))
  L=lambda d:[r for f in sorted(glob.glob(d+'/log/lines-*.csv')) for r in csv.DictReader(open(f))];l0,l1=L(a),L(w);print('   graded lines',sum(r['res']!='' for r in l0),'changed',sum({k:v for k,v in y.items() if k!='gv'}!=x for x,y in zip(l0,l1) if x['res']!=''))
  for f in('star','clv','quiet'):
    if os.path.exists(f'{a}/log/{f}.json'):x,y=[json.load(open(f'{d}/log/{f}.json')) for d in(a,w)];print('   ',f,'graded entries changed',sum(p!=r for p,r in zip(x,y) if p.get('res')) if f!='clv' else 'same file' if x==y else 'differs')
  for sp in('nfl','nba'):print('   ',sp,'older results note:',D['sports'][sp]['rec']['older'],'| top',D['sports'][sp]['rec']['top'])
