"""Which kinds of picks get better when the number moves, easier or harder? His numbers game, Dec 28, 2026. Real lines and results. The new number's fair chance = the books' chance plus how often that bet type lands in the gap; its price keeps what Underdog kept on his phone that day (about .92 per $1 on catches, yards and carries, .865 on kicks and throws; 1.0 fair). Totals only. python movenum.py season|month"""
import os
S_=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'twoleg.py')).read()
a='''  VER=[('now',{})''';assert S_.count(a)==1
NEW='''  CNT={'player_rush_attempts','player_receptions','player_pass_attempts','player_pass_completions','player_kicking_points','player_field_goals_made'};HARD={'player_kicking_points','player_field_goals_made','player_pass_attempts','player_pass_completions'}
  def step(m):return 1 if m in CNT else 10 if 'pass' in m and 'yds' in m else 5 if 'yds' in m else 2
  real=lambda r:STAT.get(('nfl',r['mk'],r['p']),{}).get(r['d'],0)
  U={}
  for r in Q0:U[r['d'],r['g'],r['p'],r['mk'],r['l']]=(r['mk'],r['l'],real(r))
  BM=collections.defaultdict(list);[BM[m].append((l,v)) for m,l,v in U.values()];GP={}
  def over_gain(m,l,d):  # how much likelier the over gets when the number drops by d (d below 0: rises)
    c=(m,round(l),d)
    if c not in GP:
      B=BM.get(m,[]);q=[x for x in B if .7*l<=x[0]<=1.4*l];q=q if len(q)>=80 else B
      GP[c]=st.mean((v>a-d)-(v>a) for a,v in q) if len(q)>=80 else None
    return GP[c]
  O={}
  for r in Q:
    if '@' in r['mk'] or 'td' in r['mk'] or 'sacks' in r['mk'] or 'interception' in r['mk']:continue
    O.setdefault((r['d'],r['g'],r['p'],r['mk'],r['s']),[]).append(r)
  R=[]
  for v in O.values():
    r=dict(v[len(v)//2]);r['x']=real(r);r['f']=st.median(z['f'] for z in v if z['l']==r['l']);r['sc']=max(z['raw'] for z in v);R.append(r)
  k_=lambda m:lambda r:r['mk']==m and OV(r)
  GR_=[('ALL overs',OV),('ALL unders',lambda r:not OV(r)),
   ('STUDY rushing under, top 8 run defense',lambda r:not OV(r) and r['ru']),('STUDY receiving yards under, cold',lambda r:not OV(r) and r['cu']),('both study unders',lambda r:not OV(r) and (r['ru'] or r['cu'])),
   ('overs scored .95+',lambda r:OV(r) and r['sc']>=.95 and not r['ru'] and not r['cold']),('overs, no bad flags',lambda r:OV(r) and not r['ru'] and not r['cold'] and not r['tp'] and not r['few'] and not r['sml'])]+[(n+' over',k_('player_'+m)) for n,m in(('catches','receptions'),('receiving yards','reception_yds'),('rush yards','rush_yds'),('carries','rush_attempts'),('pass yards','pass_yds'),('throws','pass_attempts'),('completions','pass_completions'),('kicking points','kicking_points'),('longest catch','reception_longest'),('rush + rec yards','rush_reception_yds'))]+[(n+' under',(lambda m:lambda r:r['mk']==m and not OV(r))('player_'+m)) for n,m in(('catches','receptions'),('receiving yards','reception_yds'),('rush yards','rush_yds'),('carries','rush_attempts'),('pass yards','pass_yds'))]+[
   ('star catches 5.5+ over',lambda r:OV(r) and r['mk']=='player_receptions' and r['l']>=5.5),('star catches 5.5+ under',lambda r:not OV(r) and r['mk']=='player_receptions' and r['l']>=5.5),('catches 2.5 or less over',lambda r:OV(r) and r['mk']=='player_receptions' and r['l']<=2.5),('catches 3.5 or 4.5 over',lambda r:OV(r) and r['mk']=='player_receptions' and 3<=r['l']<=5)]
  def look(q,n):  # n steps easier (below 0 harder): bets, fair chance, hit, back per $1
    o=[]
    for r in q:
      s=step(r['mk'])*n*(1 if OV(r) else -1);g=over_gain(r['mk'],r['l'],s) if n else 0
      if g is None or r['l']-s<=0 and OV(r):continue
      f=r['f']+(g if OV(r) else -g)
      if not .08<f<.93:continue
      nl=r['l']-s;y=(r['x']>nl)==OV(r);h=.93 if not n else .865 if r['mk'] in HARD else .92;o.append((r['d'],f,y,h/f))
    return o
  print('MOVE',tag,'bets',len(R))
  for n,c in GR_:
    q=[r for r in R if c(r)]
    if len(q)<(60 if PART=='season' else 25):print(f'  MOVE {n:42} too few ({len(q)})');continue
    t=[]
    for k in(-2,-1,0,1,2,3):
      o=look(q,k)
      if len(o)<25:t.append('few');continue
      b=lambda z:st.mean(y*d for _,_,y,d in z);A=[z for z in o if z[0]<MID];B=[z for z in o if z[0]>=MID]
      t.append(f"{'reg' if not k else ('easier ' if k>0 else 'harder ')+str(abs(k))}: said {100*st.mean(z[1] for z in o):.0f} hit {100*st.mean(z[2] for z in o):.0f} pays {1/st.mean(1/z[3] for z in o):.2f}x back {b(o):.2f} ({b(A) if A else 0:.2f} {b(B) if B else 0:.2f})")
    print(f"  MOVE {n:42} {len(q):5} | "+' | '.join(t))
  sys.exit()
'''
exec(compile(S_.replace(a,NEW+a),'twoleg.py','exec'))
