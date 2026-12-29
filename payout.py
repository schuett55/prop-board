"""Real Underdog slip payouts read off his screenshots, against the full price (per-pick multipliers times 3.5, 6.5, 12 or 20). No names, the repo is public. He sends the screenshot in chat, never types it in the app.
python payout.py            the table
python payout.py add DATE SPORT LEGS GAMES yes|no "KIND" SHOWN_X M1 M2 M3   M = each pick's x in the feed (1 = Underdog's 1.87x). Take a boost off SHOWN_X first."""
import csv,sys,os,math,statistics as st
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'payouts.csv');BASE={2:3.5,3:6.5,4:12,5:20}
if sys.argv[1:2]==['add']:
  d,sp,n,g,sg,k,x,*M=sys.argv[2:];n=int(n);assert len(M)==n and sg in('yes','no');full=round(BASE[n]*math.prod(map(float,M)),3)
  with open(F,'a',newline='') as f:csv.writer(f,lineterminator='\n').writerow([d,sp,n,g,sg,k,full,x])
R=list(csv.DictReader(open(F)));cut=lambda r:1-float(r['shown_x'])/float(r['full_x'])
print('date,legs,games,kind,full_x,shown_x,haircut_pct')
for r in R:print(f"{r['date']},{r['legs']},{r['games']},{r['kind']},{r['full_x']},{r['shown_x']},{max(0,100*cut(r)):.1f}")
for n,s in(('all different games','no'),('a game shared','yes')):
  v=[max(0,100*cut(r)) for r in R if r['same_game']==s];print(f"{n}: {len(v)} slips, average haircut {st.mean(v):.1f}%, from {min(v):.1f} to {max(v):.1f}")
