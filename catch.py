"""Do the small names pay off on Underdog's over .5 1st quarter catches and yards? The owner's question, Dec 26, 2026, after Gesicki, Endries, Sample and Gould all hit. Underdog's own prices, last number before the game. Prints totals only.
Unlike moves.py, players with no 1st quarter catch all season count too (as 0): leaving them out would flatter the small names."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'moves.py')).read().split("fin=lambda x,s:")[0])
MKS=('player_receptions@q1','player_reception_yds@q1','player_receptions@h1','player_reception_yds@h1');DONE={mk:{d for (sp,m,i),V in STAT.items() if sp=='nfl' and m==mk for d in V} for mk in MKS};Y=[];skip=0;never=0
for gid,g in U.items():
  t0=pd.Timestamp(g['t']);date=t0.tz_convert(ET).strftime('%Y-%m-%d');A,H=[TM.get(g[x].split()[-1]) for x in('a','h')]
  for p,mk,seg in g['r']:
    if mk not in MKS:continue
    w=WHO.get(('nfl',key(p),A)) or WHO.get(('nfl',key(p),H))
    if not w or date not in PLAY.get(('nfl',w[0]),{}) or date not in DONE[mk]:skip+=1;continue
    pid=w[0];pl=PLAY['nfl',pid];V=STAT.get(('nfl',mk,pid),{});never+=not V
    s=seg[-1];o,u=s[4] if s[4] is not None else s[2],s[5] if s[5] is not None else s[3]
    if o is None or s[1]!=.5:continue
    L=[V.get(z,0) for z in sorted(pl) if z<date][-10:];Y.append(dict(g=gid,d=date,mk=mk,pos=w[1],pid=pid,o=o,u=u,a=V.get(date,0),h=sum(z>0 for z in L)/len(L) if len(L)>=5 else None,op=seg[0][2]))
DS=sorted({(x['d'],x['g']) for x in Y});CUT=DS[len(DS)//2][0];one=lambda x,s='o':dict(g=x['g'],y=int((x['a']>0)==(s=='o')),dec=dec(x['o'] if s=='o' else x['u']),late=x['d']>=CUT) if (x['o'] if s=='o' else x['u']) is not None else None
print('Games',len({x['g'] for x in Y}),'lines at .5',len(Y),'did not play or not matched',skip,'never had one all season',never)
def table(mk):
  Z=[x for x in Y if x['mk']==mk];print(f"\n{LAB['nfl'].get(mk,mk)} over .5");sv('all overs',[one(x) for x in Z]);sv('all unders',[one(x,'u') for x in Z])
  for a,b in((1,1.6),(1.6,1.9),(1.9,2.3),(2.3,2.8),(2.8,3.6),(3.6,5),(5,99)):sv(f'over pays {a} to {b}x',[one(x) for x in Z if a<=dec(x['o'])<b]);sv('   the under',[one(x,'u') for x in Z if a<=dec(x['o'])<b])
  S_=[x for x in Z if dec(x['o'])>=2];sv('SMALL NAMES, pays 2x+',[one(x) for x in S_]);sv('   the under',[one(x,'u') for x in S_])
  for ps in('TE','WR','RB'):sv(f'  {ps}',[one(x) for x in S_ if x['pos']==ps])
  for n,c in(('had one in 0 or 1 of last 10',lambda h:h<=.15),('2 or 3 of 10',lambda h:.15<h<=.35),('4+ of 10',lambda h:h>.35)):sv('  '+n,[one(x) for x in S_ if x['h'] is not None and c(x['h'])])
  sv('  his last 10 beat the price by 10+ points',[one(x) for x in S_ if x['h'] is not None and x['h']>=1/(dec(x['o'])*BEV)+.1]);sv('  his last 10 are 10+ points short of it',[one(x) for x in S_ if x['h'] is not None and x['h']<=1/(dec(x['o'])*BEV)-.1])
for mk in MKS:table(mk)
