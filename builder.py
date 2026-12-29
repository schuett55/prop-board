"""Feasibility only: could tonight's board fill a slip at a chosen chance? Counts only, no names."""
import json,urllib.request,itertools,time,collections,random,gzip
from common import unlock
d=json.loads(urllib.request.urlopen('https://schuett55.github.io/prop-board/board.json?x=1').read());b=unlock(d);b=json.loads(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b);print('BLD keys',list(b)[:30])
def walk(o,p=''):
  if isinstance(o,list) and len(o)>60 and isinstance(o[0],dict):print('BLD list',p,len(o),sorted(o[0])[:45])
  elif isinstance(o,dict):
    for k,v in o.items():walk(v,p+'/'+str(k))
walk(b)
