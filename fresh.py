"""Fresh ideas from outside research, Dec 28, 2026. Prints totals only. python fresh.py season|month
month: Underdog's numbers right after a teammate is ruled out (outs.json, two weeks of status changes with times). season: one big game last week, public games, rest, stars, the calendar, on closing prices."""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));PART_=sys.argv.pop(1)
if PART_=='month':
  exec(open(HERE+'/moves.py').read().split("print('\\n1 UNDERDOG")[0])
  O=json.load(open(HERE+'/outs.json'));T0={g:pd.Timestamp(v['t']) for g,v in U.items()};C=collections.defaultdict(list)
  TMS={}
  for g,v in U.items():
    for x in('a','h'):TMS.setdefault(TM.get(v[x].split()[-1]),[]).append(g)
  byg=collections.defaultdict(list);[byg[x['g']].append(x) for x in X];n0=n1=0;gg=set();LAGS=[]
  for nmz,team,old,new,at,src in O:
    if new not in('out','injured_list') or old=='Out':continue
    tm=TM.get(team.split()[-1]);t=pd.Timestamp(at);w=WHO.get(('nfl',key(nmz),tm))
    if not w or w[1] not in('QB','RB','WR','TE'):continue
    G=[g for g in TMS.get(tm,[]) if 0<(T0[g]-t).total_seconds()<4*86400]
    if not G:continue
    g=min(G,key=lambda z:T0[z]);hr=(T0[g]-t).total_seconds()/3600;d=T0[g].tz_convert(ET).strftime('%Y-%m-%d');pid=w[0]
    if d in PLAY.get(('nfl',pid),{}):continue
    D=[z for z in sorted(PLAY.get(('nfl',pid),{})) if z<d][-5:];avg=lambda m:st.mean(STAT.get(('nfl',m,pid),{}).get(z,0) for z in D) if D else 0
    ro='QB' if w[1]=='QB' and avg('player_pass_attempts')>=15 else 'RB' if w[1]=='RB' and avg('player_rush_attempts')>=6 else 'catcher' if w[1] in('WR','TE') and avg('player_reception_yds')>=25 else None
    if not ro:continue
    # a regular who already sat out the last game is old news
    team_last=max((max((z for z in PLAY[k] if z<d and PLAY[k][z][3]==tm),default='') for k in PLAY if k[0]=='nfl'),default='');fresh_=bool(D) and D[-1]==team_last
    n0+=1;n1+=fresh_;gg.add(g)
    for x in byg[g]:
      if '@' in x['mk'] or 'td' in x['mk']:continue
      mate=PLAY['nfl',x['p']][x['d']][3]==tm;rm=x['mk'] in('player_receptions','player_reception_yds','player_reception_longest');ca=x['mk'] in('player_rush_attempts','player_rush_yds','player_rush_longest')
      for tag,h in(('before the news',hr+.05),('5 minutes after',hr-1/12),('30 minutes after',hr-.5),('2 hours after',hr-2),('last number',0)):
        if h<0:continue
        i=[j for j,s in enumerate(x['seg']) if s[0]>=h]
        if not i:continue
        i=i[-1];last=x['seg'][-1][1];kind=(ro,'catching' if rm and x['pos'] in('WR','TE','RB') else 'running' if ca and x['pos']=='RB' else 'passing' if x['mk'].startswith('player_pass') else 'other') if mate else (ro,'opponent')
        C[kind,fresh_,tag].append((x,i,last-x['seg'][i][1],hr))
  print('Regulars ruled out',n0,'new that week',n1,'games',len(gg))
  hrs=collections.Counter()
  for (kind,fr,tag),J in sorted(C.items(),key=str):
    if kind[1]=='other' or not fr:continue
    up=sum(m>0 for _,_,m,_ in J);dn=sum(m<0 for _,_,m,_ in J)
    print(f"\n{kind[0]} out, {kind[1]}, {tag}: bets {len(J)}, number later went up {up}, down {dn}")
    ds=sorted({x['d'] for x,*_ in J});cut=ds[len(ds)//2]
    for s,sn in(('o','over'),('u','under')):sv(f'   {sn}',[rec(dict(x,late=x['d']>=cut),i,s) for x,i,_,_ in J],20)
  A=collections.defaultdict(list)
  for (kind,fr,tag),J in C.items():
    if fr and kind in(('RB','running'),('catcher','catching')):A[tag]+=J
  print('\nTEAMMATES WHO SHOULD GAIN, both kinds together')
  for tag,J in A.items():
    ds=sorted({x['d'] for x,*_ in J});cut=ds[len(ds)//2]
    sv(f'{tag}, over',[rec(dict(x,late=x['d']>=cut),i,'o') for x,i,_,_ in J],20)
    sv(f'{tag}, over, the number went up later',[rec(dict(x,late=x['d']>=cut),i,'o') for x,i,m,_ in J if m>0],15)
  sys.exit()
src=open(HERE+'/check.py').read().replace('sys.argv.pop(1) if len(sys.argv)>1 else','')
exec(src.split("  dd=sorted({(r['d'],r['g']) for r in Q})")[0]+"  dd=sorted({(r['d'],r['g']) for r in Q});MID=dd[len(dd)//2][0]")
import datetime as dt
KO={g:pd.Timestamp(v['t']).tz_convert(ET) for g,v in S['g'].items()}
for r in Q:
  pl=PLAY['nfl',r['p']];D=[z for z in sorted(pl) if z<r['d']];V=STAT.get(('nfl',r['mk'],r['p']),{});r['v']=[V.get(z,0) for z in D[-6:]];r['gap']=(dt.date.fromisoformat(r['d'])-dt.date.fromisoformat(D[-1])).days if D else None
  t=KO[r['g']];w,h=t.weekday(),t.hour;r['slot']='Thursday' if w==3 else 'Saturday' if w==5 else 'Monday' if w==0 else 'Sunday morning' if w==6 and h<12 else 'Sunday noon' if w==6 and h<15 else 'Sunday late' if w==6 and h<19 else 'Sunday night' if w==6 else 'other'
def both(n,c):
  q=[r for r in Q if c(r)]
  legs(n+', over',[r for r in q if OV(r)]);legs(n+', under',[r for r in q if not OV(r)])
A5=lambda r:st.median(r['v'][:-1]) if len(r['v'])>=5 else None
def spike(r,big):  # last game against the median of the five before it
  m=A5(r);return m is not None and m>0 and (r['v'][-1]>=big*m if big>1 else r['v'][-1]<=big*m)
print('CHECK bets',len(Q));both('everything',lambda r:True)
print('\nCHECK ONE GAME CHANGED THE NUMBER')
for b in(1.5,2):
  both(f'last game {b}x his usual',lambda r:spike(r,b))
  for e in(1.08,1.2):both(f'  and the line is {round(100*e-100)}%+ over his usual',lambda r:spike(r,b) and r['l']>=e*A5(r))
for b in(.6,.4):
  both(f'last game {b} of his usual or less',lambda r:spike(r,b))
  for e in(.92,.8):both(f'  and the line is {round(100-100*e)}%+ under his usual',lambda r:spike(r,b) and r['l']<=e*A5(r))
both('the claim as written: catching only, spike 1.5x, line 8%+',lambda r:r['mk'] in('player_receptions','player_reception_yds') and spike(r,1.5) and r['l']>=1.08*A5(r))
print('\nCHECK WHEN THE GAME IS');[both(s,lambda r:r['slot']==s) for s in('Thursday','Saturday','Sunday morning','Sunday noon','Sunday late','Sunday night','Monday')]
both('one game on at a time (Thu, Sun night, Mon)',lambda r:r['slot'] in('Thursday','Sunday night','Monday'))
print('\nCHECK REST');both('5 days or less',lambda r:r['gap'] is not None and r['gap']<=5);both('6 to 8 days',lambda r:r['gap'] is not None and 6<=r['gap']<=8);both('9 to 11 days',lambda r:r['gap'] is not None and 9<=r['gap']<=11);both('12+ days',lambda r:r['gap'] is not None and r['gap']>=12)
print('\nCHECK STARS AND THE REST')
for n,m,a in(('receiving yards 65+','player_reception_yds',65),('rush yards 65+','player_rush_yds',65),('catches 5.5+','player_receptions',5.5),('pass yards 240+','player_pass_yds',240)):
  both(n,lambda r:r['mk']==m and r['l']>=a);both('  the smaller ones',lambda r:r['mk']==m and r['l']<a)
print('\nCHECK THE CALENDAR');ds=sorted({r['d'] for r in Q})
for a,b,n in(('2026-09-01','2026-10-01','September'),('2026-10-01','2026-11-01','October'),('2026-11-01','2026-12-01','November'),('2026-12-01','2027-02-01','December')):both(n,lambda r:a<=r['d']<b)
print('\nCHECK OUR GOOD PRICES (.95+) BY WHEN')
for s in('Thursday','Saturday','Sunday noon','Sunday late','Sunday night','Monday'):both(s+', worth .95+',lambda r:r['slot']==s and r['raw']>=.95)
