"""Every test that runs without keys, without the internet and without real data. python kit/run_all.py   (ENGINE=webkit is Safari's engine; ENGINE=chromium EXE=/path/to/chrome also works; QUICK=1 skips the page tests)"""
import sys,os,subprocess,hashlib,time
K=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(K);env={**os.environ,'PROPLINE_KEY':'none','PYTHONDONTWRITEBYTECODE':'1'};bad=[]
print('TESTED FILES',' '.join(f"{f} {hashlib.sha256(open(R+'/'+f,'rb').read()).hexdigest()[:16]}" for f in('engine.py','news.py','index.html','run.py','common.py')))
T=[('kit/check_safety.py',),('tests/test_engine.py',),('tests/test_news.py',),('kit/run_sample.py','compare'),('kit/rollback_sample.py',)]+([] if os.environ.get('QUICK') else [('tests/test_page.py',),('kit/page_sample.py',)])
for a in T:
  t=time.time();r=subprocess.run([sys.executable,*a],cwd=R,env=env,capture_output=True,text=True);o=r.stdout+r.stderr;print(f"\n== {' '.join(a)}  {time.time()-t:.0f} s  {'PASS' if not r.returncode else 'FAIL'}");print('\n'.join(l for l in o.split('\n') if r.returncode or 'FAIL' in l or 'RESULT' in l or 'TESTS' in l or 'COMPARE' in l or 'worst' in l or '|' in l)[-3000:]);bad+=[a[0]]*bool(r.returncode)
print('\nALL TESTS','FAIL '+', '.join(bad) if bad else 'PASS');sys.exit(bool(bad))
