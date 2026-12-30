"""Keeps every published board still held by GitHub, exactly as published. The boards are locked with the passcode and are not opened here. Prints counts only."""
import os,json,hashlib,zipfile,io,urllib.request,tarfile,collections,time
R=os.environ['GITHUB_REPOSITORY'];T=os.environ['GH_TOKEN'];H={'Authorization':'Bearer '+T,'Accept':'application/vnd.github+json'}
class NoAuth(urllib.request.HTTPRedirectHandler):
  def redirect_request(s,q,f,c,m,h,u):return urllib.request.Request(u)  # the file host refuses our token
op=urllib.request.build_opener(NoAuth);g=lambda u:op.open(urllib.request.Request(u,headers=H),timeout=120).read()
A=[];p=1
while 1:
  d=json.loads(g(f'https://api.github.com/repos/{R}/actions/artifacts?per_page=100&page={p}'))['artifacts'];A+=d;p+=1
  if len(d)<100:break
A=[a for a in A if a['name'] in('github-pages','locked')];A.sort(key=lambda a:(a['expires_at'],a['id']));os.makedirs('files',exist_ok=True);M=[];first={};bad=[]
for a in A:
  if a['expired']:bad.append(a['id']);continue
  try:b=g(a['archive_download_url'])
  except Exception as e:bad.append(a['id']);print('KEEP failed one',type(e).__name__);continue
  F={};z=zipfile.ZipFile(io.BytesIO(b))
  for n in z.namelist():
    x=z.read(n)
    if n.endswith('.tar'):
      t=tarfile.open(fileobj=io.BytesIO(x))
      for m in t.getmembers():
        if m.isfile():F[m.name.lstrip('./')]=t.extractfile(m).read()
    elif not n.endswith('/'):F[n]=x
  e=dict(artifact=a['id'],kind='published page' if a['name']=='github-pages' else 'test copy',made=a['created_at'],expires=a['expires_at'],run=a['workflow_run']['id'],branch=a['workflow_run']['head_branch'],commit=a['workflow_run']['head_sha'],zip_sha256=hashlib.sha256(b).hexdigest(),github_digest=a.get('digest'),files={})
  for n,x in F.items():
    h=hashlib.sha256(x).hexdigest();f=dict(sha256=h,bytes=len(x))
    if h in first:f['same_as_artifact']=first[h]
    else:
      first[h]=a['id'];open('files/'+h,'wb').write(x)
    if n.endswith('board.json'):
      j=json.loads(x);f['board_made']=j.get('at');f['page_version']=j.get('ver');f['locked']=set(j)>={'salt','iv','data'}
    if n.endswith('history.json'):f['locked']=set(json.loads(x))>={'salt','iv','data'}
    e['files'][n]=f
  e['digest_ok']=None if not e['github_digest'] else e['github_digest']=='sha256:'+e['zip_sha256'];M.append(e)
B=[f for e in M for n,f in e['files'].items() if n.endswith('board.json')];open_=[1 for e in M for n,f in e['files'].items() if n.endswith(('board.json','history.json')) and not f['locked']]
s=dict(copied_at=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),found=len(A),kept=len(M),failed=len(bad),digest_checked=sum(e['digest_ok'] is True for e in M),digest_wrong=sum(e['digest_ok'] is False for e in M),board_files=len(B),different_board_files=len({f['sha256'] for f in B}),different_board_times=len({f['board_made'] for f in B}),files_kept=len(first),bytes_kept=sum(os.path.getsize('files/'+h) for h in first),not_locked=len(open_))
times=collections.defaultdict(list)
for e in M:
  for n,f in e['files'].items():
    if n.endswith('board.json'):times[f['board_made']].append(dict(artifact=e['artifact'],kind=e['kind'],sha256=f['sha256'][:16]))
json.dump(dict(summary=s,boards_by_time=dict(sorted(times.items(),key=lambda x:str(x[0]))),copies=M),open('MANIFEST.json','w'),indent=1);print('KEEP',s);print('KEEP kinds',collections.Counter(e['kind'] for e in M));print('KEEP board times',[(k,len(v),len({x['sha256'] for x in v})) for k,v in sorted(times.items(),key=lambda x:str(x[0]))]);print('KEEP file names',collections.Counter(n for e in M for n in e['files']))
assert not open_,'a board is not locked, nothing kept'
