"""Do play calling, coaching habits and player style beat the sportsbooks' number? Dec 28, 2026. Every measure uses only games before that day, needs both halves of the season, and is run on scrambled data to count what luck alone would find. Prints totals only. python style.py season|month"""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));SRC=open(HERE_+'/check.py').read();assert SRC.count('def everything(tag):')==1
NEW='''
import numpy as np,warnings;warnings.filterwarnings('ignore')
import styletab
def everything(tag):
  p_,N_=styletab.load();T_=styletab.build(p_,N_,{k[1] if False else w[0]:w[1] for k,w in WHO.items() if k[0]=='nfl'});get=styletab.asof(T_);U1=collections.defaultdict(list)
  for r in Q:
    if OV(r) and not r['ea']:U1[r['d'],r['g'],r['p'],r['mk']].append(r)
  B1=[dict(v[0],f=st.mean(x['f'] for x in v),y=st.mean(x['y'] for x in v),dec=st.mean(x['dec'] for x in v)) for v in U1.values()]
  for r in B1:r['op']=PLAY['nfl',r['p']][r['d']][0]
  GRP={'catches':{'player_receptions'},'receiving yards':{'player_reception_yds'},'longest catch':{'player_reception_longest'},'rush yards':{'player_rush_yds','player_rush_longest'},'rush attempts':{'player_rush_attempts'},'pass yards':{'player_pass_yds'},'pass attempts and completions':{'player_pass_attempts','player_pass_completions'},'interceptions':{'player_pass_interceptions'},'kickers':{'player_kicking_points','player_field_goals_made','player_extra_points_made'}}
  F_=[n for n in T_];day_=sorted({r['d'] for r in B1});M_=MID;rs=np.random.RandomState(5)
  look=lambda n,r:get(n,r['op'] if n[0]=='D' else r['t'] if n[0]=='O' else r['p'],r['d'])
  X_={};out=[];tests=0
  def score(v,res,h1,mult):  # top and bottom third: (points over the books' chance, first half, second half, z, how many)
    ok=~np.isnan(v);o=[]
    if ok.sum()<150:return o
    a,b=np.nanquantile(v,[1/3,2/3])
    for nm,m in(('low',v<=a),('high',v>=b)):
      m=m&ok;n1,n2=(m&h1).sum(),(m&~h1).sum()
      if n1<25 or n2<25:continue
      x,y=res[m&h1].mean(),res[m&~h1].mean();w=res[m];o.append((nm,w.mean(),x,y,w.mean()/(.5/len(w)**.5),len(w)))
    return o
  flag=lambda t:t[2]*t[3]>0 and abs(t[4])>=2.2 and min(abs(t[2]),abs(t[3]))>=.02
  luck=[0]*20;D_={}
  for gn,ms in GRP.items():
    q=[r for r in B1 if r['mk'] in ms]
    if len(q)<150:print('STYLE',gn,'too few',len(q));continue
    res=np.array([r['y']-r['f'] for r in q]);h1=np.array([r['d']<M_ for r in q]);z0=res.mean();print(f"STYLE {gn}: {len(q)} overs, run {100*z0:+.1f} points against the books' chance")
    res=res-z0  # against the same bet type as a whole, so a weak bet type does not make everything look bad
    V_={n:np.array([np.nan if (x:=look(n,r)) is None else x for r in q],float) for n in F_ if not(n[0]=='P' and sum(look(n,r) is not None for r in q[:60])<15)}
    # his offense and that defense together: how both rank
    rk_=lambda v:pd.Series(v).rank(pct=True).values
    for a in [n[2:] for n in V_ if n[0]=='O' and 'D '+n[2:] in V_]:V_['Both '+a]=rk_(V_['O '+a])+rk_(V_['D '+a])
    for a,b,nm in(('P depth of his targets','D depth of throws','Deep man, deep passing allowed'),('P depth of his targets','D blitzes','Deep man, blitzing defense'),('P screens','D blitzes','Screen man, blitzing defense'),('P how open he gets','D pressure on the passer','Gets open, pressure defense'),('P stacked boxes','D men in the box on runs','Sees big boxes, gets one'),('P blitzed','D blitzes','Blitzed a lot, blitzing defense'),('P pressured','D pressure on the passer','Pressured a lot, pressure defense'),('P time to throw','D pressure on the passer','Holds it, pressure defense')):
      if a in V_ and b in V_:V_[nm]=rk_(V_[a])+rk_(V_[b])
    keys={'O':[r['t'] for r in q],'D':[r['op'] for r in q],'P':[r['p'] for r in q]}
    for n,v in V_.items():
      for t in score(v,res,h1,0):
        tests+=1
        if flag(t):out.append((abs(t[4]),gn,n,t,z0))
      k=keys.get(n[0],keys['P']);uk=sorted(set(k));ix=np.array([uk.index(x) for x in k])
      for j in range(20):  # scrambled: every team or player gets another one's numbers, so only luck is left
        pm=rs.permutation(len(uk));val=np.full(len(uk),np.nan)
        for i in range(len(uk)):
          w=v[ix==i];val[i]=np.nanmean(w) if (~np.isnan(w)).any() else np.nan
        luck[j]+=sum(flag(t) for t in score(val[pm][ix],res,h1,0))
  print(f'STYLE looks {tests}, passed {len(out)}, luck alone passes {st.mean(luck):.1f} (from {min(luck)} to {max(luck)})')
  for _,g_,n,t,z0 in sorted(out,reverse=True)[:45]:print(f"  STYLE {g_:30} {t[0]:4} {n:46} over {100*t[1]:+5.1f} points against its bet type ({100*t[2]:+.1f} then {100*t[3]:+.1f}), all in {100*(t[1]+z0):+.1f}, z {t[4]:+.1f}, {t[5]} bets")
  sys.exit()
def everything_old(tag):'''
exec(compile(SRC.replace('def everything(tag):',NEW),'check.py','exec'))
