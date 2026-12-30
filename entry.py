"""WHOLE ENTRIES, research only. Page price (one pick), actual payout (the checkout) and chance (sportsbooks) are kept apart. python entry.py entries.csv
entries.csv: sport,date,entry,player,game,stat,side,line,kind,page_x,feed_mult,std_page_x,std_mult,chance,actual_x
  kind = standard or alternate. page_x = the price on his player page. feed_mult = Underdog's multiplier from the feed, standard picks only (1.00 = a 1x line). std_page_x and std_mult = the same player's STANDARD pick on the same side, alternates only. actual_x = the checkout, Standard play, no boost, not placed.

FROZEN Dec 29, 2026, before any alternate checkout. FREEZE.txt holds this file's fingerprint. Four formulas, b = 3.5, 6.5, 12, 20 for 2, 3, 4, 5 picks, n = picks:
 PAGE   every page price multiplied, standard ones too
 FEED   b x each pick's multiplier. Standard: the feed's. Alternate: page / 1.87
 SPLIT  b x each pick's multiplier. Standard: the feed's. Alternate: page / (b to the power 1/n), so an alternate pays exactly its page price
 LIFT   b x each pick's multiplier. Standard: the feed's. Alternate: page x std_mult / std_page_x, lifted as much as that player's standard pick
RIGHT on an entry: the checkout is inside what the formula gives when every shown price could be rounded by .005, plus .3% either way. A feed multiplier of exactly 1 is exact.
A SITTING counts only if an all standard entry of the same sport and day is right by FEED.
CHOSEN, for each sport on its own: 5+ entries with an alternate in them, each pick from a different game, sizes 3, 4 and 5 all there, at least one mixed and one all alternates, 2+ days, no alternate pick used in more than two entries, the formula right on every one, and no other formula right on every one. One sport never vouches for the other.
ACCEPTED: after it is chosen, the next 3 entries of that sport (one of each size) with its number written down before the checkout is seen, right on all 3. So 8 a sport in all. A made-up test showed 5 alone let a close wrong rule through 32 times in 400. If none passes: no formula, Customize does not get alternates. A changed formula needs a new name and new entries.
BACK per $1 of an entry = combined chance x checkout. Combined chance only for picks from different games. EXPERIMENTAL."""
import csv,sys,math,collections
BASE={2:3.5,3:6.5,4:12,5:20};F=('PAGE','FEED','SPLIT','LIFT')
def span(L,how):
  b=BASE[len(L)];n=len(L);out=[]
  for k in(0,-1,1):  # as shown, lowest, highest
    e=.005*k;v=1. if how=='PAGE' else b
    for r in L:
      p=float(r['page_x'])+e;m=lambda x:float(x) if float(x)==1 else float(x)+e
      if how=='PAGE':v*=p
      elif r['kind']=='standard':v*=m(r['feed_mult'])
      elif how=='FEED':v*=p/1.87
      elif how=='SPLIT':v*=p/b**(1/n)
      else:v*=p*m(r['std_mult'])/(float(r['std_page_x'])-e)
    out.append(v)
  return out
def work(R):
  E=collections.OrderedDict();[E.setdefault((r['sport'],r['date'],r['entry']),[]).append(r) for r in R];o=[]
  for k,L in E.items():
    a=float(L[0]['actual_x']) if L[0]['actual_x'] else None;al=sum(r['kind']=='alternate' for r in L);d=dict(sport=k[0],date=k[1],entry=k[2],picks=len(L),alts=al,apart=len({r['game'] for r in L})==len(L),actual=a,f={h:span(L,h) for h in F},ids=[(r['player'],r['stat'],r['side'],r['line']) for r in L if r['kind']=='alternate'])
    d['right']=[h for h,(v,lo,hi) in d['f'].items() if a and lo*.997-.005<=a<=hi*1.003+.005]
    c=[float(r['chance']) for r in L if r['chance']];d['chance']=math.prod(c) if len(c)==len(L) and d['apart'] else None;d['need']=1/a if a else None;d['back']=d['chance']*a if a and d['chance'] else None;o.append(d)
  return o
def verdict(D,sport):
  D=[d for d in D if d['sport']==sport and d['actual'] and d['apart']];ok={d['date'] for d in D if not d['alts'] and 'FEED' in d['right']}-{d['date'] for d in D if not d['alts'] and 'FEED' not in d['right']};use=[];n=collections.Counter()
  for d in D:
    if d['alts'] and d['date'] in ok and all(n[i]<2 for i in d['ids']):use.append(d);n.update(d['ids'])
  W=[]
  if len(use)<5:W.append(f'{len(use)} of 5 entries')
  if {d['picks'] for d in use}<{3,4,5}:W.append('sizes 3, 4 and 5')
  if not any(0<d['alts']<d['picks'] for d in use):W.append('a mixed one')
  if not any(d['alts']==d['picks'] for d in use):W.append('an all alternates one')
  if len({d['date'] for d in use})<2:W.append('a second day')
  live=[h for h in F if use and all(h in d['right'] for d in use)]
  return use,live,('NO FORMULA' if use and not live else 'STILL NEEDS '+', '.join(W) if W else ('ACCEPTED ' if len(use)>=8 and {d['picks'] for d in use[5:8]}=={3,4,5} else 'CHOSEN, 3 blind ones to go ')+live[0] if len(live)==1 else 'CANNOT TELL APART '+', '.join(live))
def show(d):
  x=lambda v,u='x':'not known' if v is None else f'{v:.2f}{u}';p=lambda v:'not known' if v is None else f'{100*v:.1f}%'
  print(f"{d['sport']} {d['date']} {d['entry']}: {d['picks']} picks, {d['alts']} alternates, checkout {x(d['actual'])} | "+' '.join(f'{h} {v[0]:.2f}' for h,v in d['f'].items())+f" | right {d['right'] or 'none'} | combined chance {p(d['chance'])}, needs {p(d['need'])}, back per $1 {x(d['back'],'')}")
if __name__=='__main__':
  D=work(list(csv.DictReader(open(sys.argv[1]))));[show(d) for d in D]
  for s in sorted({d['sport'] for d in D}):u,l,v=verdict(D,s);print(s,len(u),'entries count, still standing',l,'|',v)
