"""Counts only: how many saved 2024 and 2025 touchdown prices have both sides, how many books, and how old they are. No names, lines, prices or results are printed. Asks nobody for anything."""
import json,gzip,collections,subprocess
from common import unlock
subprocess.run(['git','clone','-q','--depth','1','-b','lastyear','https://github.com/schuett55/prop-board','/tmp/ly'],check=True)
S=json.loads(gzip.decompress(unlock(json.load(open('/tmp/ly/lines.json')))));S=S.get('g',S) if isinstance(S,dict) else S
print('TDC games',len(S),'by season',dict(collections.Counter(str(k)[:4] for k in S)));M=collections.Counter(r[2] for v in S.values() for r in v);print('TDC markets',{k:v for k,v in M.items() if 'td' in k.lower() or 'touch' in k.lower()},'others',len(M))
FAM={'elabet':'bet99','sevenbet':'bet99','sportzino':'bet99','lowvig':'betonlineag','ballybet':'betrivers','unibet':'betrivers','betparx':'betrivers'}
for m in ['player_tds_over']:
  B=collections.defaultdict(lambda:collections.defaultdict(set));T=collections.Counter();bk=collections.defaultdict(lambda:[0,0])
  for g,v in S.items():
    for pid,n,mk,b,l,o,u,mn in v:
      if mk!=m:continue
      y=str(g)[:4];B[y][g,pid or n];T['no time' if mn is None else '0 to 60 min' if mn<60 else '60 to 75' if mn<=75 else 'over 75']+=1;bk[b][0]+=1
      if o is not None and u is not None:bk[b][1]+=1;B[y][g,pid or n].add(FAM.get(b,b))
  for y in sorted(B):c=collections.Counter(len(x) for x in B[y].values());print('TDC',m,y,'player games',len(B[y]),'by number of two-sided books',dict(sorted(c.items())))
  print('TDC',m,'saved this long before the scheduled start',dict(T));print('TDC books: rows, two-sided',{k:tuple(v) for k,v in sorted(bk.items())})

print('TDC tds_over lines',dict(collections.Counter(str(r[4]) for v in S.values() for r in v if r[2]=='player_tds_over')))
