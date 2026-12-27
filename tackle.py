"""Tackle overs and unders: by line, price, our value and form. Uses check.py's rebuilt legs. Prints totals only. python tackle.py season|month"""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE_+'/check.py').read();assert SRC.count('def everything(tag):')==1
NEW='''
def everything(tag):
  T_=[r for q in D.values() for r in q if 'tackle' in r['mk'] or r['mk']=='player_assists']
  def go(n,q):
    if len(q)<25:return print(f'TACKLE {tag} {n}: too few ({len(q)})')
    h=lambda q:f"hit {100*st.mean(r['y'] for r in q):.1f} needed {100*st.mean(1/r['dec'] for r in q):.1f} back {st.mean(r['y']*r['dec'] for r in q):.2f} ({len(q)})" if len(q)>=12 else f'few ({len(q)})'
    G=collections.defaultdict(list);[G[r['d'],r['g']].append(r['y']*r['dec']) for r in q];v=[(sum(a),len(a)) for a in G.values()];b=two([(lambda s:sum(a for a,_ in s)/sum(c for _,c in s))(random.choices(v,k=len(v))) for _ in range(300)])
    print(f"TACKLE {tag} {n}: said {100*st.mean(r['f'] for r in q):.1f} {h(q)} [{b[0]:.2f} to {b[1]:.2f}] different bets {len({(r['g'],r['p'],r['mk'],r['l']) for r in q})} || first half {h([r for r in q if r['d']<MID])} || second half {h([r for r in q if r['d']>=MID])}")
  for s,nm in(('o','overs'),('u','unders')):
    A=[r for r in T_ if r['s']==s];go('all '+nm,A)
    for m in sorted({r['mk'] for r in A}):go(f'{nm} {m[7:]}',[r for r in A if r['mk']==m])
    for a,b in((0,1.6),(1.6,2.6),(2.6,3.6),(3.6,5.6),(5.6,20)):go(f'{nm} line {a} to {b}',[r for r in A if a<=r['l']<b])
    for a,b in((1,1.55),(1.55,1.75),(1.75,1.95),(1.95,9)):go(f'{nm} paying {a} to {b}',[r for r in A if a<=r['dec']<b])
    for a,b in((0,.91),(.91,.95),(.95,.98),(.98,9)):go(f'{nm} worth {a} to {b}',[r for r in A if a<=r['raw']<b])
    if s=='o':
      L_=[r for r in A if r['l'] in(1.5,2.5) and 1.3<=r['dec']<1.75];go('LEAD overs 1.5 or 2.5 paying 1.3 to 1.75',L_)
      go('LEAD and worth .95+',[r for r in L_ if r['raw']>=.95]);go('LEAD and over in 6+ of 10',[r for r in L_ if (r['hh'] or 0)>=.6])
      go('overs worth .95+ and over in 6+ of 10',[r for r in A if r['raw']>=.95 and (r['hh'] or 0)>=.6]);go('overs worth .95+ not over in 6',[r for r in A if r['raw']>=.95 and (r['hh'] or 0)<.6])
      go('overs with 5+ books',[r for r in A if r['n']>=5])
  sys.exit()
def everything_old(tag):'''
exec(compile(SRC.replace('def everything(tag):',NEW),'check.py','exec'))
