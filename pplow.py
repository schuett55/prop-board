"""Does a PrizePicks number well under the sportsbooks mean anything, and which plain picks are worth a buzz? Dec 28, 2026. Prints totals only. python pplow.py"""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));sys.argv=['shopprice.py','test'];SRC_=open(HERE_+'/shopprice.py').read().split("APL=sorted(")[0]
SRC_=SRC_.replace("R.append(dict(g=gid,","R.append(dict(mn=st.median([min(((abs(q[bb]-.5),pp) for pp,q in N[k,mk].items() if bb in q))[1] for bb in {z for q in N[k,mk].values() for z in q}]),nb=len({z for q in N[k,mk].values() for z in q}),g=gid,")
HERE=HERE_;__file__=HERE_+'/shopprice.py';exec(compile(SRC_,'shopprice.py','exec'))
for app in('prizepicks','underdog'):
  Q=[r for r in R if r['b']==app and r['nb']>=3];print('\nPPLOW',app,'plain picks')
  for s,n in(('o','over'),('u','under')):
    show(f'{app} every {n}',[r for r in Q if r['s']==s])
    for g_ in(.05,.1,.15,.2):
      low_=lambda r:(r['mn']-r['l'])/max(1,r['mn'])>=g_;hi_=lambda r:(r['l']-r['mn'])/max(1,r['l'])>=g_
      show(f'{app} {round(100*g_)}%+ {"under" if s=="o" else "over"} the books, {n}',[r for r in Q if r['s']==s and (low_(r) if s=='o' else hi_(r))])
    for a,b in((.53,.55),(.55,.57),(.57,.7),(.55,.7)):show(f'{app} {n}, books say {a} to {b}',[r for r in Q if r['s']==s and a<=r['f']<b])
