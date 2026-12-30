"""Can the live version take over from this one, and back, without losing anything? On the sample: yours builds and grades, the baseline takes over its files, then yours again. Run kit/run_sample.py first."""
import sys,os;K=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[K,os.path.dirname(K)]
src=open(K+'/run_sample.py').read();exec(src[:src.index("shutil.rmtree(O,ignore_errors=True)")]);bad=0
def lost(x,y):  # anything the first had that the second lacks or changed. gv and nv are only tags of who graded it
  if isinstance(x,dict):return any(k not in('gv','nv') and (k not in y or lost(v,y[k])) for k,v in x.items())
  if isinstance(x,list):return len(x)!=len(y) or any(lost(a,b) for a,b in zip(x,y))
  return x!=y
lines=lambda w:sum((pd.read_csv(f,dtype=str,keep_default_na=False).to_dict('records') for f in sorted(glob.glob(w+'/log/lines-*.csv'))),[]);J=lambda w,f:json.load(open(f'{w}/log/{f}')) if os.path.exists(f'{w}/log/{f}') else []
E={'baseline':eng(K+'/baseline/engine.py','base'),'yours':eng(R+'/engine.py','now')}
for app in('','pp'):
  w=f'{O}/work_rb{app}';shutil.rmtree(w,ignore_errors=True);shutil.copytree(f'{O}/work_now{app}',w);a,b,c=J(w,'slips.json'),lines(w),J(w,'star.json')
  for i,k in enumerate(('baseline','yours')):
    go(E[k],w,f'2026-12-29T{18+i}:00:00Z','after',[],app);n=dict(slips=lost(a,J(w,'slips.json')),lines=lost(b,lines(w)),prop=lost(c,J(w,'star.json')));ok=not any(n.values());bad+=not ok;print('ok  ' if ok else 'FAIL',app or 'underdog','taken over by',k,'|',len(a),'slips',len(b),'lines','' if ok else n)
print('ROLLBACK RESULT','FAIL' if bad else 'PASS');sys.exit(bool(bad))
