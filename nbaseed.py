"""Fills the season once: every finished NBA game from PropLine, onto the locked branch `nbabox`, before the switch goes live. By hand, never on a schedule. Picks up where it stopped. Counts only.
Then: python nbaseed.py check   compares everything the app learns from the old source and the new, all games, no requests
python nbaseed.py [most requests]   needs FLOOR requests left for the day, 2,500 unless told otherwise"""
import gzip,json,os,subprocess,sys,time
import nbabox as N
from common import api,lock,unlock,LEFT
MOST=int(sys.argv[1]) if len(sys.argv)>1 else 700;FLOOR=int(os.environ.get('FLOOR') or 2500);F='nbabox.json'
def git(*a,**k):return subprocess.run(['git',*a],check=True,capture_output=True,**k).stdout
def old():
  try:git('fetch','-q','--depth','1','origin','nbabox');return json.loads(gzip.decompress(unlock(json.loads(git('show','FETCH_HEAD:'+F)))))
  except subprocess.CalledProcessError:return N.new()
def keep(S):
  d='/tmp/nbabox_out';subprocess.run(['rm','-rf',d]);os.makedirs(d);json.dump(lock(gzip.compress(json.dumps(S,separators=(',',':'),sort_keys=True).encode(),9)),open(f'{d}/{F}','w'));u=git('remote','get-url','origin').decode().strip()
  h=git('config','--get-all','http.https://github.com/.extraheader').decode().strip()
  for a in(['init','-q','-b','nbabox'],['config','user.name','board'],['config','user.email','board@users.noreply.github.com'],['add',F],['commit','-qm','NBA box scores, locked'],['-c','http.https://github.com/.extraheader='+h,'push','-qf',u,'nbabox']):git(*a,cwd=d)
def freeze(S):  # the positions the app uses today, one letter a man, so the matchup ranks stay as they are. Read once from the old file, kept locked
  import engine_old_names as E,pandas as pd
  b=pd.read_parquet(E.box());b=b[(b.season_type.isin([2,3]))&(pd.to_numeric(b.minutes,errors='coerce')>0)].sort_values('game_date',kind='stable');L={E.key(n):{'PG':'G','SG':'G','G':'G','C':'C'}.get(p,'F') for n,p in zip(b.athlete_display_name,b.athlete_position_abbreviation)}
  men={p:v[0] for g in S['g'].values() for p,v in g['p'].items()};S['pos']={p:L[E.key(n)] for p,n in men.items() if E.key(n) in L};print('SEED positions kept',len(S['pos']),'of',len(men))
def main():
  S=old();had=len(S['g']);I=json.load(open('nbaseed_ids.json'));now=time.time()
  ev=[dict(id=i,commence_time=t,home_team='New York Knicks',away_team='Boston Celtics') for i,t in I if i not in S['g'] or S['g'][i].get('n',1)<2]  # update() reads the real teams from the answer
  T={};used=0;stop=[0]
  def ask(*a,**k):
    if LEFT[0] is not None and LEFT[0]<=FLOOR:stop[0]=1;return None
    return api(*a,**k)
  for j in range(0,len(ev),40):
    if stop[0] or used>=MOST:break
    c=N.update(S,ev[j:j+40],ask,now,most=min(90,MOST-used));used+=c.get('requests',0)
    for k,v in c.items():
      if k!='games on file':T[k]=T.get(k,0)+v
    keep(S)
  freeze(S);keep(S)
  print('SEED games before',had,'now',len(S['g']),'of',len(I),'| with quarters',sum(bool(g['q']) for g in S['g'].values()),'| overtime',sum(g['ot']>0 for g in S['g'].values()),'| requests',used,'left today',LEFT[0],'| stopped to save requests',bool(stop[0]));print('SEED',T)
def check():
  import engine_old_names as E
  S=old();O='/tmp/chk/old/cache';W='/tmp/chk/new/cache';[os.makedirs(d,exist_ok=True) for d in(O,W)];gzip.open(W+'/nbabox.json.gz','wt').write(json.dumps(S));E.files(O);open('/tmp/chk/engine_old.py','wb').write(open('live_src/engine.py','rb').read())
  r=subprocess.run([sys.executable,'dev/nba_same.py','/tmp/chk/engine_old.py',os.path.abspath('engine.py'),'/tmp/chk/old','/tmp/chk/new'],capture_output=True,text=True);print(r.stdout);print(r.stderr[-300:] if r.returncode>1 else '')
if __name__=='__main__':check() if sys.argv[1:]==['check'] else main()
