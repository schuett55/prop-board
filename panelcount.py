"""For the 12 hour protocol: how many NBA lines qualify when the SAME books are used at both moments? Coverage only: no results, no signals, no direction of any move, nothing asked from any provider."""
import collections,gzip,json,subprocess
import pandas as pd
from common import unlock
src=open('nbasignal.py').read().split('NAMES=[')[0].split("SYN=len")[0];exec(src);SRC=open('nbasignal.py').read();i=SRC.index('GR={');exec(SRC[i:SRC.index('COLS=dict')]);exec(SRC[SRC.index('ip=lambda'):SRC.index('NAMES=[')])
g_=lambda *a:subprocess.run(['git',*a],capture_output=True,check=True).stdout
g_('fetch','-q','--depth','1','origin','clockpast');C=json.loads(gzip.decompress(unlock(json.loads(g_('show','FETCH_HEAD:nba.json')))))
N=collections.Counter();D=collections.defaultdict(set);mk=collections.Counter();late=collections.Counter()
H=12*3600
for g,v in C.items():
  t=pd.Timestamp(v['t']);d=str(t.tz_convert('America/New_York').date());N['games']+=1;D['games days'].add(d);N['tips before 3 PM Central, cutoff reaches into last night']+=t.tz_convert('America/Chicago').hour<15;P=collections.defaultdict(dict)
  for b,m,p,seg in v['r']:
    mk[m.startswith('player_')]+=1
    if b in SKIP or m not in PARTS:continue
    q=[(z[0],z[1],ip(z[2])/(ip(z[2])+ip(z[3]))) for z in seg if z[0]<0 and z[1]%1 and 1<=ip(z[2])+ip(z[3])<1.2];e=[z for z in q if z[0]<=-H]
    if q:P[p,m][GR.get(b,b)]=(e[-1] if e else None,q[-1])
  for k,B in P.items():
    N['lines with any book']+=1;A={b for b,(e,l) in B.items() if e}
    if len(A)<3:continue
    N['3+ books by the cutoff']+=1;nums=collections.Counter(B[b][0][1] for b in A);L,n=max(nums.items(),key=lambda z:(z[1],-z[0]));N['books at the start, average x100']+=100*len(B);N['of those, there at the cutoff x100']+=100*len(A)
    N['a book joined after the cutoff']+=len(B)>len(A)
    if n<3:continue
    N['3+ of the same books on one number at the cutoff']+=1;D['days'].add(d);D['pg'].add((g,k[0]));S=[b for b in A if B[b][0][1]==L];same=[b for b in S if B[b][1][1]==L];N['still 3+ of those same books on that number at the start']+=len(same)>=3;N['none of them on that number any more']+=not same;N['some moved off, under 3 left']+=0<len(same)<3
    for b in A:late[b]+=1
print('PC',dict(N));print('PC days',len(D['days']),min(D['days']),max(D['days']),'player games',len(D['pg']));print('PC kinds of markets in the file: player',mk[True],'other (spread, total)',mk[False])
c=N['3+ books by the cutoff'];print('PC average books at the start',round(N['books at the start, average x100']/c/100,1),'of them at the cutoff',round(N['of those, there at the cutoff x100']/c/100,1))
