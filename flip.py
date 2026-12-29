"""Check of the clock data: are Underdog's number changes real or the feed swapping between two main numbers? Counts only."""
import clockpull as CP,collections,statistics as st
for s in('nba','nfl'):
  D=CP.load(s);C=collections.Counter();gap=[]
  for g in D.values():
    for b,mk,p,seg in g['r']:
      if b not in('underdog','draftkings','fanduel','fanatics','betmgm','pinnacle'):continue
      n=[(z[0],z[1]) for i,z in enumerate(seg) if not i or z[1]!=seg[i-1][1]]
      C[b,'lines']+=1;C[b,'number changes']+=len(n)-1
      for i in range(1,len(n)-1):
        if n[i+1][1]==n[i-1][1]:C[b,'back again']+=1;C[b,'back within 5 min']+=n[i+1][0]-n[i][0]<300;C[b,'back within 60 s']+=n[i+1][0]-n[i][0]<=60
        if n[i+1][0]-n[i][0]<=5:C[b,'next change within 5 s']+=1
  for b in sorted({k[0] for k in C}):print('CLK flip',s,b,{k[1]:v for k,v in C.items() if k[0]==b})
