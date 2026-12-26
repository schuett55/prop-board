"""Tests on Underdog's own numbers, every NFL game this season (hist.py saved them). Prints totals only.
"needs" is the hit rate that breaks even at the price Underdog showed (a 1x pick needs 53.7). "worth" over 1.00 beats it."""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));exec(open(HERE+'/study.py').read().split('print(f"Games used')[0])
import hist
U=hist.load()['g'];BEV=1/.5373/1.87;dec=lambda a:1+(a/100 if a>0 else 100/-a);LB=lambda m:LAB['nfl'].get(m,m)
MAIN={}  # sportsbooks' own numbers at the close: (game, player key, bet) -> [(number, over chance)]
for gid,g in S['g'].items():
  D=collections.defaultdict(lambda:collections.defaultdict(list))
  for b,mk,p,pt,o,u in g['r']:
    if b=='underdog' or mk.endswith('+') or o is None or u is None or pt is None:continue
    a,z=ip(o),ip(u)
    if 1<=a+z<1.25:D[key(p),mk][GR.get(b,b)].append((abs(a/(a+z)-.5),pt,a/(a+z)))
  for k,v in D.items():MAIN[(gid,)+k]=[min(x)[1:] for x in v.values()]
X=[]
for gid,g in U.items():
  t0=pd.Timestamp(g['t']);date=t0.tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')]
  for p,mk,seg in g['r']:
    k=key(p);w=WHO.get(('nfl',k,A)) or WHO.get(('nfl',k,H))
    if not w or date not in PLAY.get(('nfl',w[0]),{}):continue
    pid=w[0];pl=PLAY['nfl',pid];V=STAT.get(('nfl',mk,pid),{})
    if '@' in mk and not V:continue
    a=V.get(date,0);L=[V.get(z,0) for z in sorted(pl) if z<date][-10:];op=pl[date][0];rk=rank(mk,w[1],op,date) if 'sacks' not in mk and 'td' not in mk and 'targets' not in mk else None
    X.append(dict(g=gid,p=pid,d=date,mk=mk,pos=w[1],a=a,seg=seg,L=L,rk=rk,mt=0 if not rk else 1 if rk<=8 else -1 if rk>=25 else 0,late=date>='2026-11-10',bk=MAIN.get((gid,k,mk),[])))
def rec(x,i,side,last=False):  # the bet on number i, at the price when it went up (or the last price for that number)
  s=x['seg'][i];l=s[1];o,u=(s[4],s[5]) if last else (s[2],s[3]);pr=o if side=='o' else u
  if pr is None or x['a']==l:return None
  q=ip(pr);f=q/(q+ip(u if side=='o' else o)) if o is not None and u is not None else q*.93;return dict(x,l=l,dec=dec(pr),f=f,y=int((x['a']>l)==(side=='o')),i=i)
def sv(n,Q,least=40):
  Q=[r for r in Q if r]
  if len(Q)<least:return
  G=collections.defaultdict(list);[G[r['g']].append(r['y']*r['dec']*BEV) for r in Q];v=[(sum(z),len(z)) for z in G.values()];b=sorted((lambda s:sum(z for z,_ in s)/sum(c for _,c in s))(random.choices(v,k=len(v))) for _ in range(400));W_=lambda q:f"{st.mean(r['y']*r['dec']*BEV for r in q):.2f} ({len(q)})" if len(q)>=20 else f"  -  ({len(q)})"
  a,z=[r for r in Q if not r['late']],[r for r in Q if r['late']];w=[st.mean(r['y']*r['dec']*BEV for r in q) for q in(a,z) if len(q)>=20];t=st.mean(r['y']*r['dec']*BEV for r in Q)
  print(f"{n:50} n {len(Q):5} hit {100*st.mean(r['y'] for r in Q):4.1f} needs {100*st.mean(1/(r['dec']*BEV) for r in Q):4.1f} worth {t:.2f} [{b[10]:.2f} to {b[-11]:.2f}] | 1st half {W_(a)} | 2nd half {W_(z)}{'  BEATS IT' if len(w)==2 and min(w)>1 and b[10]>1 else ''}")
fin=lambda x,s:rec(x,len(x['seg'])-1,s,True);FG=[x for x in X if '@' not in x['mk'] and 'td' not in x['mk']];EA=[x for x in X if '@' in x['mk']]
DD=sorted({(x['d'],x['g']) for x in X});CUT=DD[len(DD)//2][0];[x.update(late=x['d']>=CUT) for x in X]  # two halves of what was saved
hh=lambda x,l:sum(z>l for z in x['L'])/len(x['L']) if len(x['L'])>=5 else None
print('Games',len(U),'from',DD[0][0],'to',DD[-1][0],'split at',CUT,'bets',len(X),'full game',len(FG),'early',len(EA),'number changes',sum(len(x['seg'])-1 for x in X))
print('\n1 UNDERDOG LAST NUMBER BEFORE THE GAME');sv('all overs',[fin(x,'o') for x in FG]);sv('all unders',[fin(x,'u') for x in FG]);sv('early overs',[fin(x,'o') for x in EA]);sv('early unders',[fin(x,'u') for x in EA])
for m in sorted({x['mk'] for x in X}):
  for s,n in(('o','over'),('u','under')):sv(f'  {LB(m)} {n}',[fin(x,s) for x in X if x['mk']==m])
print('\n2 OUR TWO UNDERS ON UNDERDOG NUMBERS')
RUN={'player_rush_yds','player_rush_attempts','player_rush_longest'}
T1=[x for x in FG if x['mk'] in RUN and x['mt']<0];C1=[x for x in FG if x['mk']=='player_reception_yds' and (lambda h:h is not None and h<=.3)(hh(x,x['seg'][-1][1]))]
sv('rushing under, tough run defense',[fin(x,'u') for x in T1]);sv('  the over',[fin(x,'o') for x in T1])
for m in RUN:sv(f'  {LB(m)} under',[fin(x,'u') for x in T1 if x['mk']==m])
sv('receiving yards under, cold',[fin(x,'u') for x in C1]);sv('  the over',[fin(x,'o') for x in C1])
sv('either one at 1x or better',[r for x in T1+C1 for r in [fin(x,'u')] if r and r['dec']>=1.83])
print('\n3 WHEN UNDERDOG CHANGES THE NUMBER, right after the change')
for lab,Z in(('full game',FG),('early',EA)):
  for n,c in(('dropped',lambda x,i:x['seg'][i][1]<x['seg'][i-1][1]),('raised',lambda x,i:x['seg'][i][1]>x['seg'][i-1][1])):
    for tn,lo,hi in(('any time',0,999),('last 3 hours',0,3),('3 to 12 hours',3,12),('12 to 48 hours',12,48),('earlier',48,999)):
      J=[(x,i) for x in Z for i in range(1,len(x['seg'])) if c(x,i) and lo<=x['seg'][i][0]<hi]
      for s,sn in(('o','over'),('u','under')):sv(f'{lab}, {n}, {tn}, {sn}',[rec(x,i,s) for x,i in J])
print('\n4 THE HARVEY PATTERN: a number lower than one it already posted on him')
back=lambda x,i:max(z[1] for z in x['seg'][:i])>x['seg'][i][1] if i else False
for lab,Z in(('full game',FG),('early',EA)):
  J=[(x,i) for x in Z for i in range(1,len(x['seg'])) if back(x,i)];sv(f'{lab}, over',[rec(x,i,'o') for x,i in J]);sv(f'{lab}, over, game day',[rec(x,i,'o') for x,i in J if x['seg'][i][0]<12])
  sv(f'{lab}, over, down 20%+',[rec(x,i,'o') for x,i in J if x['seg'][i][1]<=.8*max(z[1] for z in x['seg'][:i])]);sv(f'{lab}, over, down 20%+ on game day',[rec(x,i,'o') for x,i in J if x['seg'][i][0]<12 and x['seg'][i][1]<=.8*max(z[1] for z in x['seg'][:i])])
  sv(f'{lab}, dipped then went back up, the low over',[rec(x,i,'o') for x,i in J if i+1<len(x['seg']) and x['seg'][i+1][1]>x['seg'][i][1]]);sv(f'{lab}, dipped and stayed down, the low over',[rec(x,i,'o') for x,i in J if i+1==len(x['seg'])])
  D_=[x['seg'][i][0]-x['seg'][i+1][0] for x,i in J if i+1<len(x['seg']) and x['seg'][i+1][1]>x['seg'][i][1]];print(f'   dips {len(J)}, came back up {len(D_)}'+(f', half of those within {st.median(D_):.1f} hours' if D_ else ''))
J=[(x,i) for x in EA for i in range(1,len(x['seg'])) if back(x,i)]
for m in sorted({x['mk'] for x in EA}):sv(f'  {LB(m)}, dipped, over',[rec(x,i,'o') for x,i in J if x['mk']==m],25);sv(f'  {LB(m)}, dipped to .5, over',[rec(x,i,'o') for x,i in J if x['mk']==m and x['seg'][i][1]==.5],25)
print('\n5 UNDERDOG BELOW OR ABOVE THE SPORTSBOOKS at the close (books whose own number is on the other side)')
for lab,Z in(('full game',FG),('early',EA)):
  for nb in(1,2,3,4):
    for gap,gn in((0,'any gap'),(.1,'10%+ gap'),(.2,'20%+ gap')):
      lo_,hi_=[],[]
      for x in Z:
        l=x['seg'][-1][1];B=[z for z,_ in x['bk']]
        if len(B)<nb:continue
        m_=st.median(B)
        if min(B)>l and (m_-l)/max(1,m_)>=gap:lo_.append(fin(x,'o'))
        if max(B)<l and (l-m_)/max(1,l)>=gap:hi_.append(fin(x,'u'))
      sv(f'{lab}, {nb}+ books all higher, {gn}, over',lo_,25);sv(f'{lab}, {nb}+ books all lower, {gn}, under',hi_,25)
print('\n6 NUMBER FAR FROM WHAT HE USUALLY DOES (middle of his last 10), over')
for lab,Z in(('full game',FG),('early',EA)):
  for n,c in(('usual is 1.5 times the number or more',lambda m,l:m>=1.5*l),('usual is 2 times or more',lambda m,l:m>=2*l),('usual is under .7 of it, UNDER',lambda m,l:m<=.7*l)):
    sv(f'{lab}, {n}',[fin(x,'u' if 'UNDER' in n else 'o') for x in Z if len(x['L'])>=6 and c(st.median(x['L']),x['seg'][-1][1])])
for m in sorted({x['mk'] for x in EA}):sv(f'  {LB(m)}, number .5, usual 2+ times',[fin(x,'o') for x in EA if x['mk']==m and x['seg'][-1][1]==.5 and len(x['L'])>=6 and st.median(x['L'])>=1],25)
print('\n7 HOW MANY WE SHOULD EXPECT BY LUCK: with this many looks, a few lines marked BEATS IT can be chance.')
