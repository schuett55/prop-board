"""WHOLE ENTRIES, research only. Page price (one pick), actual payout (the checkout) and chance (sportsbooks) are kept apart. python entry.py entries.csv
entries.csv: sport,date,entry,player,game,stat,side,line,kind,page_x,feed_mult,std_page_x,std_mult,chance,actual_x
  kind = standard or alternate. page_x = the price on his player page. feed_mult = Underdog's multiplier from the feed, standard picks only (1.00 = a 1x line). std_page_x and std_mult = the same player's STANDARD pick on the same side, alternates only. actual_x = the checkout, Standard play, no boost, not placed.

VERSION 3, FROZEN Dec 29, 2026, before any alternate checkout. This file is the price math only, ledger.py is the order of things and the verdict. FREEZE.txt holds the fingerprint of both. Five formulas, b = 3.5, 6.5, 12, 20 for 2, 3, 4, 5 picks, n = picks:
 PAGE   every page price multiplied, standard ones too
 FEED   b x each pick's multiplier. Standard: the feed's. Alternate: page / 1.87
 SPLIT  b x each pick's multiplier. Standard: the feed's. Alternate: page / (b to the power 1/n), so an alternate pays exactly its page price
 LIFT   b x each pick's multiplier. Standard: the feed's. Alternate: page x std_mult / std_page_x, lifted as much as that player's standard pick
 SUBSET b of the STANDARD picks alone (1.87 for one, 1 for none) x their feed multipliers x the alternates' page prices
RIGHT on an entry: the checkout is inside what the formula gives when every shown price could be rounded by .005, plus .3% either way. A feed multiplier of exactly 1 is exact.
BACK per $1 of an entry = combined chance x checkout. Combined chance only for picks from different games. EXPERIMENTAL."""
import csv,sys,math,collections
BASE={0:1.,1:1.87,2:3.5,3:6.5,4:12,5:20};F=('PAGE','FEED','SPLIT','LIFT','SUBSET')
def span(L,how):
  b=BASE[len(L)];n=len(L);out=[]
  for k in(0,-1,1):  # as shown, lowest, highest
    e=.005*k;v=1. if how=='PAGE' else BASE[sum(r['kind']=='standard' for r in L)] if how=='SUBSET' else b
    for r in L:
      p=float(r['page_x'])+e;m=lambda x:float(x) if float(x)==1 else float(x)+e
      if how=='PAGE':v*=p
      elif r['kind']=='standard':v*=m(r['feed_mult'])
      elif how=='SUBSET':v*=p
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
def show(d):
  x=lambda v,u='x':'not known' if v is None else f'{v:.2f}{u}';p=lambda v:'not known' if v is None else f'{100*v:.1f}%'
  print(f"{d['sport']} {d['date']} {d['entry']}: {d['picks']} picks, {d['alts']} alternates, checkout {x(d['actual'])} | "+' '.join(f'{h} {v[0]:.2f}' for h,v in d['f'].items())+f" | right {d['right'] or 'none'} | combined chance {p(d['chance'])}, needs {p(d['need'])}, back per $1 {x(d['back'],'')}")
if __name__=='__main__':[show(d) for d in work(list(csv.DictReader(open(sys.argv[1]))))]
