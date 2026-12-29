"""Which teams had a locked playoff seed or were out before each week 17 and 18 game. Tiebreaks: head to head, division, conference, strength of victory. 4,000 coin flip seasons."""
import pandas as pd,numpy as np,collections,json,sys
g=pd.read_csv(sys.argv[1],low_memory=False);rs=np.random.default_rng(1)
DIV={'AE':'BUF MIA NE NYJ','AN':'BAL CIN CLE PIT','AS':'HOU IND JAX TEN','AW':'DEN KC LAC LV','NE':'DAL NYG PHI WAS','NN':'CHI DET GB MIN','NS':'ATL CAR NO TB','NW':'ARI LA SF SEA'}
D={t:d for d,v in DIV.items() for t in v.split()};O=[]
def order(ts,W,rec,div):  # rank tied teams one at a time
  ts=list(ts);out=[]
  while ts:
    best=max(rec[t][0] for t in ts);T=[t for t in ts if rec[t][0]==best]
    def cut(T,f):
      v={t:f(t) for t in T};m=max(v.values());return [t for t in T if v[t]==m]
    if len(T)>1:
      def h2h(t):
        q=[W[t,o] for o in T if o!=t and (t,o) in W];return sum(a for a,_ in q)/sum(b for _,b in q) if q else .5
      if div or len(T)==2 or any(all((t,o) in W and W[t,o][0]==W[t,o][1] for o in T if o!=t) for t in T):T=cut(T,h2h)
    if len(T)>1 and div:T=cut(T,lambda t:rec[t][1])
    if len(T)>1:T=cut(T,lambda t:rec[t][2])
    if len(T)>1:T=cut(T,lambda t:rec[t][3])
    t=T[0] if len(T)==1 else T[rs.integers(len(T))];out.append(t);ts.remove(t)
  return out
for y in(2024,2025):
  s=g[(g.season==y)&(g.game_type=='REG')];rows=[(r.gameday,r.week,r.home_team,r.away_team,(1 if r.home_score>r.away_score else 0 if r.home_score<r.away_score else .5)) for r in s.itertuples()]
  for day in sorted({r[0] for r in rows if r[1]>=17}):
    play=[r for r in rows if r[0]==day and r[1]>=17];kn=[r for r in rows if r[0]<day];un=[r for r in rows if r[0]>=day];C=collections.defaultdict(collections.Counter);N=4000
    for _ in range(N):
      R=[(h,a,x) for _,_,h,a,x in kn]+[(h,a,int(z)) for (_,_,h,a,_),z in zip(un,rs.integers(0,2,len(un)))];w=collections.Counter();dv=collections.Counter();cf=collections.Counter();W={};bt=collections.defaultdict(list)
      for h,a,x in R:
        for t,o,v in((h,a,x),(a,h,1-x)):
          w[t]+=v;p=W.get((t,o),(0,0));W[t,o]=(p[0]+v,p[1]+1)
          if D[t]==D[o]:dv[t]+=v
          if D[t][0]==D[o][0]:cf[t]+=v
          if v==1:bt[t].append(o)
      rec={t:(w[t],dv[t],cf[t],sum(w[o] for o in bt[t])/max(1,len(bt[t]))) for t in D}
      for c in 'AN':
        ch=[];rest=[]
        for d,v in DIV.items():
          if d[0]==c:k=order(v.split(),W,rec,1);ch.append(k[0]);rest+=k[1:]
        for i,t in enumerate(order(ch,W,rec,0)):C[t][i+1]+=1
        wc=order(rest,W,rec,0)
        for i,t in enumerate(wc):C[t][i+5 if i<3 else 0]+=1
    for r in play:
      for t in(r[2],r[3]):
        s_,n=C[t].most_common(1)[0]
        if n>=.999*N:O.append((y,r[1],day,t,'out' if s_==0 else f'seed {s_}'))
json.dump([o for o in O],open(sys.argv[2],'w'));
for y in(2024,2025):
  for w in(17,18):print(y,w,[(t,k) for a,b,_,t,k in O if a==y and b==w])
