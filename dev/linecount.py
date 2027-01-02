"""How many of the lines our boards really posted were whole numbers. Keeps only the sport, bet and number of each saved line: the result column is dropped as the file is read. Counts only. No PropLine request."""
import sys,os,csv,io,collections
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,os.path.join(H,'..')]
from gradeaudit import get
Z=get('history')
for pre,app in(('','underdog'),('pp/','prizepicks')):
  C=collections.defaultdict(lambda:[0,0]);M=collections.Counter()
  for f in sorted(Z):
    if f.startswith(pre+'log/lines-'):
      for r in csv.DictReader(io.StringIO(Z[f].decode())):
        sp,mk,l=r['sport'],r['market'],r['line'];del r
        try:w=float(l).is_integer()
        except ValueError:continue
        if mk.split('@')[0] in('h2h','spreads','totals'):continue
        C[sp][w]+=1;M[sp,mk]+=w
  print('LN',app,{k:dict(lines=sum(v),whole=v[1],share=f'{100*v[1]/sum(v):.1f}%') for k,v in C.items()},'| which bets',{f'{a} {b}':n for (a,b),n in M.most_common(8) if n})
