"""Copies new locked looks from the `injuries` branch into this private project. Adds only: a file that is here is never changed, and one that differs stops the job. Counts only in the log."""
import hashlib,json,os,sys,urllib.request
SRC=os.environ.get('INJ_SRC','schuett55/prop-board');BR=os.environ.get('INJ_BRANCH','injuries');HERE=os.path.dirname(os.path.abspath(__file__));OUT=os.environ.get('INJ_OUT',os.path.join(HERE,'looks'))
blob=lambda b:hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
def get(u):
  h={'User-Agent':'prop-archive'}
  if 'api.github.com' in u and os.environ.get('GH_TOKEN'):h['Authorization']='Bearer '+os.environ['GH_TOKEN']
  return urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=60).read()
def main(get=get,opener=None):
  T=json.loads(get(f'https://api.github.com/repos/{SRC}/git/trees/{BR}?recursive=1'))
  if T.get('truncated'):sys.exit('INJ STOPPED: the list of files was cut short')
  new=same=0;bad=[]
  for x in T['tree']:
    p=x['path']
    if x['type']!='blob' or not p.endswith('.json') or p.startswith('/') or '..' in p:continue
    q=os.path.join(OUT,p)
    if os.path.exists(q):
      if blob(open(q,'rb').read())!=x['sha']:sys.exit('INJ STOPPED: a saved look is different on the branch, nothing changed here')
      same+=1;continue
    try:
      b=get(f'https://raw.githubusercontent.com/{SRC}/{BR}/{p}')
      if blob(b)!=x['sha']:raise ValueError
      o=opener(p,b)
      if o['file']!=p:raise ValueError
    except Exception as e:bad.append(type(e).__name__);continue
    os.makedirs(os.path.dirname(q),exist_ok=True)
    with open(q,'xb') as f:f.write(b)
    new+=1
  print('INJ new',new,'| already here',same,'| could not be opened or fetched, tried again next time',len(bad));return new,same,len(bad)
if __name__=='__main__':
  sys.path.insert(0,HERE);from unseal import opener;from key import key
  sys.exit(1 if main(opener=opener(key()))[2] else 0)
