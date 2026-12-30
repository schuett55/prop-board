"""Development branches must not be able to publish the page, send alerts or spend PropLine requests. python kit/check_safety.py"""
import os,re,sys,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bad=[]
W=glob.glob(R+'/.github/workflows/*')
for f in W:
  t=open(f).read();n=os.path.basename(f)
  if n!='tests.yml':bad.append(f'{n}: only tests.yml may be here');continue
  for w,why in((r'secrets\.','uses a secret'),(r'\bwrite\b','can write'),(r'^\s*schedule:|cron:','has a timer'),(r'deploy-pages|upload-pages','can publish the page'),(r'dispatches','can start another workflow'),(r'git push','pushes')):
    if re.search(w,t,re.M):bad.append(f'{n}: {why}')
KEYS=(r'gh[pousr]_[A-Za-z0-9]{20,}',r'github_pat_\w{20,}',r'sk-[A-Za-z0-9]{20,}',r'-----BEGIN [A-Z ]*PRIVATE KEY',r'"endpoint"\s*:\s*"https://web\.push',r'(?i)propline_key\s*=\s*["\'][^"\']{12,}',r'pl_[a-z]*_?[A-Za-z0-9]{24,}')
for d,ds,fs in os.walk(R):
  ds[:]=[x for x in ds if x not in('.git','out','__pycache__','node_modules')]
  for f in fs:
    if f.endswith(('.png','.gz','.parquet')):continue
    t=open(os.path.join(d,f),errors='replace').read()
    for k in KEYS:
      if re.search(k,t) and f!='check_safety.py':bad.append(f'{os.path.relpath(os.path.join(d,f),R)}: looks like a key or token')
sys.path.insert(0,R+'/kit');import offline,urllib.request
for u in('https://api.prop-line.com/v1/sports','https://api.github.com','https://web.push.apple.com'):
  try:urllib.request.urlopen(u,timeout=5);bad.append(u+' could be reached')
  except Exception as e:
    if 'BLOCKED' not in str(e):bad.append(f'{u}: {e}')
[print('FAIL',b) for b in bad];print('SAFETY RESULT','FAIL' if bad else 'PASS');sys.exit(bool(bad))
