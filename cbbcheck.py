"""College basketball, five questions (Dec 30, 2026). Reads the kept copies of the saved files. Asks PropLine nothing, prints totals only."""
import sys,collections,statistics as st,json
src=open('othersports.py').read();exec(src[:src.index("B=boxes();")]);B=boxes();D,M=B['basketball_ncaab'];row.sp='cbb'
D=D.assign(k=D.nm.map(nosuf));raw=D;day=collections.defaultdict(list)
for z in D.itertuples():day[z.d,z.k].append(z)
q=lambda v:[round(x,2) for x in (min(v),*st.quantiles(v,n=4),max(v))] if len(v)>3 else v
print('##### A. THE WATCHER: lines saved before games');X=op('saved/research.json')['cbb'];G=collections.defaultdict(list)
for i,r in X.items():d,g,p,m,pt=i.split('|');G[g].append((d,p,m,float(pt),r))
note('lines, games, players',[len(X),len(G),len({(d,p) for L in G.values() for d,p,*_ in L})]);note('sportsbooks both sides on the exact number',dict(collections.Counter(r['n'] for r in X.values())));note('also on Underdog at that number',sum(bool(r.get('om')) for r in X.values()));note('Underdog under offered at that number',sum(bool(r.get('um')) for r in X.values()));note('by stat',dict(collections.Counter(i.split('|')[3] for i in X)))
lead=[];C=collections.Counter()
for i,r in X.items():
  d,g,p,m,pt=i.split('|');z=day.get((d,p.replace(' ','')),[])
  if len(z)!=1:C['no single box score row']+=1;continue
  t=pd.Timestamp(z[0].game_date_time);t=t.tz_localize(ET) if t.tzinfo is None else t;a=pd.Timestamp(r['at'],tz='UTC');lead.append((t.tz_convert('UTC')-a).total_seconds()/3600);C['before the start' if lead[-1]>0 else 'AFTER THE START']+=1
  y=sum(float(getattr(z[0],c) or 0) for c in M[m]) if z[0].mi>0 else None;C['would grade: '+('did not play' if y is None else 'push' if y==float(pt) else 'over' if y>float(pt) else 'under')]+=1
note('first seen against the real start time in the box score',dict(C));note('hours before the start: least, quarters, most',q(lead))
print('##### B. FINISHED GAMES: 128 saved');S=op('saved/sports.json',1)['basketball_ncaab'];C=collections.Counter();K=collections.Counter();mis=collections.Counter();U=[];have=0
for i,x in S.items():
  d=str(datetime.fromisoformat(x['t'].replace('Z','+00:00')).astimezone(ET).date())
  for p,m,l,o,u,w,f,n in x['r']:
    C['lines with a result from the feed']+=1;C['whole number line, a push is possible']+=l%1==0;C['saved as a push']+=w is None;C['over price']+=o is not None;C['under price']+=u is not None
    if o:U.append(('o',dec(o)/FULL,l))
    if u:U.append(('u',dec(u)/FULL,l))
    if m not in M:K['stat not in the box score file']+=1;continue
    z=day.get((d,nosuf(p)),[])
    if not z:K['MISSING: no such name in any game that day']+=1;continue
    if len(z)>1:K['WAIT: two players share the name that day']+=1;continue
    if z[0].mi==0:K['VOID: listed, did not play']+=1;continue
    y=sum(float(getattr(z[0],c) or 0) for c in M[m]);k='push' if y==l else 'over' if y>l else 'under';K[k]+=1
    if k!='push' and w is not None and (y>l)!=w:mis[f'{m[7:]}: off by {abs(y-l):.1f}']+=1
note('what the feed gave',dict(C));note('GRADED AGAIN, every kind apart',dict(K));note('feed and box score disagree on',dict(mis))
print('##### C. PRICES Underdog posted (its own feed price, 1.87x = standard in football and the NBA)')
for s,n in(('o','overs'),('u','unders')):
  v=[a for z,a,_ in U if z==s];b=collections.Counter('exactly standard' if abs(a-(1+100/112))<.004 else 'pays less' if a<1+100/112 else 'pays more' for a in v);note(n+': against -112',dict(b));note('   price x, least, quarters, most',q(v))
  for legs,pay in((2,3.5),(3,6.5),(4,12),(5,20)):pass
print('##### D. SAME WAITING BUG, how often it could bite: games of one night posted at different times is not saved, so not measured')
print('##### E. BOX SCORE FILE');note('rows, games, players',[len(D),D.game_id.nunique(),D.id.nunique()]);note('listed, did not play',int(D.did_not_play.fillna(False).sum()));note('points but no minutes',int(((D.mi==0)&(pd.to_numeric(D.points,errors='coerce').fillna(0)>0)).sum()));note('names shared by two or more players on one day',int((D.groupby(['d','k']).id.nunique()>1).sum()))
