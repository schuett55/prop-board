"""The locked checkpoint of the season fill, on its own branch. Never overwritten blindly: it is read first, a new one is added on top of exactly that one, and then read back.
A branch that is not there and a read that failed are two different things. Only the first may start empty, and only when told to."""
import gzip,json,os,shutil,subprocess,tempfile
class Bad(RuntimeError):pass
class Store:
  def __init__(s,remote,branch,lock,unlock,file='nbabox.json',auth='',seal=None,known='refs/heads/main'):s.remote,s.branch,s.lock,s.unlock,s.file,s.auth,s.seal,s.known=remote,branch,lock,unlock,file,auth,seal,known;s.at=None;s.dir=tempfile.mkdtemp();s.git('init','-q');s.git('config','user.name','board');s.git('config','user.email','board@users.noreply.github.com')
  def git(s,*a,ok=(0,)):
    r=subprocess.run(['git',*(['-c','http.https://github.com/.extraheader='+s.auth] if s.auth else []),*a],cwd=s.dir,capture_output=True)
    if r.returncode not in ok:raise Bad('git '+a[0]+' failed, code %d'%r.returncode)
    return r
  def tip(s):  # '' only when the server answered and has no such branch
    r=s.git('ls-remote','--exit-code',s.remote,'refs/heads/'+s.branch,ok=(0,2))
    if r.returncode==2:
      s.git('ls-remote','--exit-code',s.remote,s.known);return ''  # a branch we know is there can be seen, so this one really is not
    return r.stdout.split()[0].decode()
  def open(s,at):
    s.git('fetch','-q',s.remote,at)
    try:return json.loads(gzip.decompress(s.unlock(json.loads(s.git('show',f'{at}:{s.file}').stdout))))
    except Bad:raise
    except Exception as e:raise Bad('the checkpoint is there but does not open: '+type(e).__name__)
  def load(s,start=None):
    s.at=s.tip()
    if not s.at:
      if start is None:raise Bad('no checkpoint, and not told to start one')
      return start
    return s.open(s.at)
  def save(s,S,last=False):
    b=json.dumps(S,separators=(',',':'),sort_keys=True,allow_nan=False).encode();now=s.tip()
    if now!=s.at:raise Bad('somebody else saved in between, nothing written')
    if s.at:s.git('checkout','-q','-f','--detach',s.at)
    else:s.git('checkout','-q','--orphan','start');
    with open(os.path.join(s.dir,s.file),'w') as f:json.dump(s.lock(gzip.compress(b,9)),f)
    names=[s.file]
    if s.seal and last:
      with open(os.path.join(s.dir,'sealed.json'),'w') as f:json.dump(s.seal(gzip.compress(b,9)),f)
      names.append('sealed.json')
    s.git('add',*names);s.git('commit','-qm','NBA box scores, locked, staging');new=s.git('rev-parse','HEAD').stdout.strip().decode()
    s.git('push','-q','--force-with-lease=refs/heads/%s:%s'%(s.branch,s.at),s.remote,f'{new}:refs/heads/{s.branch}')  # goes through only when the branch is still where we read it, and it is on top of that, so the old one stays in the history
    if s.tip()!=new or json.dumps(s.open(new),separators=(',',':'),sort_keys=True).encode()!=b:raise Bad('saved, but it does not read back the same')
    s.at=new;return new
