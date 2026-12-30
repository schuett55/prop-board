"""Fails unless this copy cannot touch the real app: one workflow, by hand, read only, no odds key, and the token it runs with is refused when it tries to write."""
import glob,re,sys
bad=[];F=sorted(glob.glob('.github/workflows/*'))
if F!=['.github/workflows/rulecheck.yml']:bad.append('other workflows are here')
for f in F:
  t='\n'.join(l for l in open(f).read().split('\n') if not l.lstrip().startswith('#'))
  for w,k in(('a write permission',r':\s*write\b'),('a schedule',r'\bschedule:|\bcron:'),('the odds key','PROPLINE'),('phone alerts','ALERT_'),('a push or deploy',r'git push|deploy-pages|upload-pages'),('another trigger',r'^\s*(push|pull_request|workflow_run|repository_dispatch):')):
    if re.search(k,t,re.M):bad.append(f'{w} in {f}')
  if not re.search(r'permissions:\s*\n\s*contents: read\s*\n(?!\s+\w+:)',t+'\n'):bad.append('permissions are not read only')
print('ISOLATION','PASS' if not bad else 'FAIL: '+'; '.join(bad));sys.exit(bool(bad))
