"""Dry run of the whole path on 6 OLD games pulled fresh, nothing saved. Counts only."""
import sys;SP=sys.argv[1];sys.argv=['x','dry',SP]
import movestudy as M,movepull as MP,clockpull as CP,collections
from common import api
import nbapast,hist
K,MK=('basketball_nba',nbapast.MK) if SP=='nba' else ('football_nfl',hist.MK);old=CP.load(SP);I=sorted(old,key=lambda i:old[i]['t'])[-6:];J={}
for i in I:d=api(f'/sports/{K}/events/{i}/odds/history',ok404=True,bookmakers=MP.BOOKS,markets=MK,changes_only='true',relative_from='-24h',relative_to='1m');J[i]=dict(CP.compact(d),**MP.seen(d))
B,w=M.props(SP,J,CP.load('news'));R=[r for b in B for r in [M.pick(b)] if r];B2,_=M.props(SP,{i:old[i] for i in I},CP.load('news'));R2=[r for b in B2 for r in [M.pick(b)] if r]
k=lambda r:(r['g'],r['p'],r['mk']);O={k(r):r for r in R2}
print('DRY',SP,'games',len(J),'waiting',len(w),'props',len(B),'picks',len(R),'line up',dict(collections.Counter(str(r['up']) for r in R)),'groups',dict(collections.Counter(r['grp'] for r in R)),'| old copy picks',len(R2),'same pick',sum(k(r) in O and O[k(r)]['s']==r['s'] and O[k(r)]['l']==r['l'] for r in R),'same group',sum(k(r) in O and O[k(r)]['grp']==r['grp'] for r in R),'with news',sum(bool(r['news']) for r in R))
