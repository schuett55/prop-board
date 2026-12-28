"""Follow-up to fresh.py, Dec 28, 2026: star receivers' overs, rush yards unders beyond the tough defenses, receivers with a backup quarterback. Bets, then whole slips. Prints totals only. python fresh2.py season|month"""
import os
S_=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'twoleg.py')).read()
a='''  VER=[('now',{})''';assert S_.count(a)==1
b="have={(r['p'],r['mk'],r['s']) for r in P};P+=[dict(r,v=r['raw']+w*(r['f']-.5),sc=r['raw']) for r in q if not OV(r) and r['raw']>=un and"
assert S_.count(b)==1
S_=S_.replace(b,b+' UNF[0](r) and')
NEW='''  BK_={}
  for g_,v in S['g'].items():
    d=pd.Timestamp(v['t']).tz_convert(ET).strftime('%Y-%m-%d')
    for tm in[TM.get(v[x].split()[-1]) for x in('a','h')]:
      L_=set()
      for bk,mk,p,pt,o,u in v['r']:
        if mk=='player_pass_yds' and (WHO.get(('nfl',key(p),tm)) or (0,0))[1]=='QB':L_.add(WHO['nfl',key(p),tm][0])
      if len(L_)!=1:continue  # the one passer the books posted before the game
      me=next(iter(L_));T_=collections.Counter();ds=sorted({z for (kp,pid),P_ in PLAY.items() if kp=='nfl' and pid in QBS.setdefault(tm,{k[1] for k,w in [(('nfl',w[0]),w) for kk,w in WHO.items() if kk[0]=='nfl' and kk[2]==tm and w[1]=='QB']}) for z in P_ if z<d and P_[z][3]==tm})[-4:]
      for pid in QBS[tm]:
        for z in ds:T_[pid]+=STAT.get(('nfl','player_pass_attempts',pid),{}).get(z,0) if PLAY.get(('nfl',pid),{}).get(z,(0,0,0,''))[3]==tm else 0
      if len(ds)>=3 and sum(T_.values())>60:BK_[g_,tm]=T_[me]<.25*sum(T_.values())
  al=[r for q in D.values() for r in q if not r['ea']]
  print('CHECK games with a backup quarterback',sum(BK_.values()),'of',len(BK_))
  def both(n,c):
    q=[r for r in al if c(r)];legs(n+', over',[r for r in q if OV(r)]);legs(n+', under',[r for r in q if not OV(r)])
  CA=('player_receptions','player_reception_yds','player_reception_longest')
  star=lambda r:r['mk']=='player_receptions' and r['l']>=5.5 or r['mk']=='player_reception_yds' and r['l']>=65
  for n,c in(('STAR RECEIVERS, catches 5.5+ or yards 65+',star),('  catches 5.5+',lambda r:r['mk']=='player_receptions' and r['l']>=5.5),('  catches 4.5',lambda r:r['mk']=='player_receptions' and r['l']==4.5),('  yards 65+',lambda r:star(r) and 'yds' in r['mk']),('  yards 50 to 65',lambda r:r['mk']=='player_reception_yds' and 50<=r['l']<65),('  stars worth .95+',lambda r:star(r) and r['raw']>=.95),('  stars, not cold',lambda r:star(r) and not r['cold'])):both(n,c)
  ry=lambda r:r['mk']=='player_rush_yds'
  for n,c in(('RUSH YARDS under 65',lambda r:ry(r) and r['l']<65),('  not a top 8 run defense',lambda r:ry(r) and r['l']<65 and not r['ru']),('  not top 8, running backs only',lambda r:ry(r) and r['l']<65 and not r['ru'] and r['pos']=='RB'),('    line 20 to 40',lambda r:ry(r) and 20<=r['l']<40 and not r['ru'] and r['pos']=='RB'),('    line 40 to 65',lambda r:ry(r) and 40<=r['l']<65 and not r['ru'] and r['pos']=='RB'),('  not top 8, quarterbacks',lambda r:ry(r) and not r['ru'] and r['pos']=='QB'),('  not top 8, worth .95+',lambda r:ry(r) and r['l']<65 and not r['ru'] and r['raw']>=.95),('  attempts, not top 8',lambda r:r['mk']=='player_rush_attempts' and not r['ru'])):both(n,c)
  qb=lambda r:BK_.get((r['g'],r['t']))
  for n,c in(('BACKUP QB, his catchers',lambda r:qb(r) and r['mk'] in CA),('  usual QB, his catchers',lambda r:qb(r) is False and r['mk'] in CA),('BACKUP QB, his own passing',lambda r:qb(r) and 'pass' in r['mk'] and r['pos']=='QB'),('BACKUP QB, his backs running',lambda r:qb(r) and 'rush' in r['mk'] and r['pos']=='RB')):both(n,c)
  # whole slips
  yes=lambda r:True
  for top in(1,2):
    for z in(2,3,4,5):
      for oo,V_ in((1,(('now',yes,0,yes),('no star receivers',lambda r:not(OV(r) and star(r)),0,yes))),(0,(('now',yes,0,yes),('no star receivers over',lambda r:not(OV(r) and star(r)),0,yes),('+ rush yards unders .95+',yes,.95,lambda r:ry(r) and r['l']<65),('+ rush yards unders .97+',yes,.97,lambda r:ry(r) and r['l']<65),('+ star receivers unders .97+',yes,.97,star),('+ both unders .97+',yes,.97,lambda r:star(r) or ry(r) and r['l']<65)))):
        B0=None
        for n,c,u,f_ in V_:
          UNF[0]=f_;X=[];dd=set()
          for k,q in D.items():
            Ls=build([r for r in q if c(r)],z,oo,top=top,un=u);X+=[(k[0],)+grade(L,z) for L in Ls];dd|={k[0]} if Ls else set()
          B0=B0 or X;line(f"SLIPS first {top} {'overs' if oo else 'both '}",z,n,X,B0,len(dd))
  sys.exit()
'''
exec(compile(S_.replace(a,NEW+a).replace('def everything(tag):\n','UNF=[None];QBS={}\ndef everything(tag):\n',1),'twoleg.py','exec'))
