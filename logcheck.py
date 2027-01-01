"""Looks at the saved who-moved log, read only. Counts only, never a hit rate. python logcheck.py"""
import json,gzip,subprocess,collections
from common import unlock
g=lambda *a:subprocess.check_output(['git',*a],text=True)
subprocess.check_call(['git','fetch','-q','--depth','1','origin','movelog']);F=g('ls-tree','--name-only','FETCH_HEAD').split()
rd=lambda f:json.loads(gzip.decompress(unlock(json.loads(g('show','FETCH_HEAD:'+f)))))
L=rd('log.json');R=L['rows'];K=[(r['sp'],r['d'],r['p'],r['mk']) for r in R];raw={s:{} for s in('nba','nfl')};twice=0
for f in F:
  if f.startswith('raw-'):
    D=rd(f);s=f[4:7];twice+=len(set(D)&set(raw[s]));raw[s].update(D)
print('LC commit',g('rev-parse','--short','FETCH_HEAD').strip(),'files',len(F))
print('LC log fingerprint',L['fp'],'history',json.dumps(L.get('fp_history')))
print('LC picks',len(R),'games',len(L['games']),'EMPTY' if not R and not L['games'] else '')
print('LC picks by sport',dict(collections.Counter(r['sp'] for r in R)),'by day',dict(sorted(collections.Counter(r['d'] for r in R).items())))
for s in('nba','nfl'):
  q=[r for r in R if r['sp']==s];print('LC group',s,{g:sum(r['grp']==g for r in q) for g in('books only','Underdog only','neither','both','uncertain')},'| missing: price at the start',sum(r['close'] is None for r in q),'result',sum(r['y'] is None for r in q),'line still up unknown',sum(r['up'] is None for r in q))
print('LC graded NBA books only picks',sum(r['sp']=='nba' and r['grp']=='books only' and r['y'] is not None for r in R),'of 300')
print('LC pick fingerprints',dict(collections.Counter(r['fp'] for r in R)))
print('LC same pick twice',len(K)-len(set(K)),'same game listed twice',len(L['games'])-len(set(L['games'])),'same game saved twice',twice)
ids=set(raw['nba'])|set(raw['nfl']);print('LC games saved nba',len(raw['nba']),'nfl',len(raw['nfl']),'| logged but not saved',len(set(L['games'])-ids),'| waiting for a box score',len(ids-set(L['games'])),'| picks from a game not logged',sum(r['g'] not in L['games'] for r in R))
print('LC before the start date',sum(r['d']<'2026-12-30' for r in R),'| no side graded (pushes)',sum(r['y'] is None for r in R))
print('LC runs',[(x['at'],x['sp'],x['rows']) for x in L['runs']])
N=rd('news.json')
for k,c in N.items():J=[json.dumps(x,sort_keys=True) for x in c];print('LC news',k,len(J),'repeated',len(J)-len(set(J)))
