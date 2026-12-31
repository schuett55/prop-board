"""The old NBA files, for the one time comparison only (nbaseed.py). Goes away with the old source."""
import re,unicodedata,urllib.request,os
SD='https://github.com/sportsdataverse/sportsdataverse-data/releases/download/'
def key(x):
  x=re.sub(r' \([A-Z]+\)$','',x or '');x=unicodedata.normalize('NFKD',x).encode('ascii','ignore').decode().lower();return re.sub('[^a-z]','',re.sub(r' (jr|sr|ii|iii|iv|v)\.?$','',x))
def files(d):
  for u,f in(('espn_nba_player_boxscores/player_box_2027.parquet','nba2027.parquet'),('espn_nba_pbp/play_by_play_2027.parquet','nbapbp2027.parquet')):
    if not os.path.exists(f'{d}/{f}'):urllib.request.urlretrieve(SD+u,f'{d}/{f}')
def box():os.makedirs('/tmp/oldnba',exist_ok=True);files('/tmp/oldnba');return '/tmp/oldnba/nba2027.parquet'
