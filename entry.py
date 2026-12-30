"""WHOLE ENTRIES, research only. Three things kept apart: page price (one pick), actual payout (the checkout), chance (sportsbooks). python entry.py entries.csv
entries.csv: entry,player,game,stat,side,line,kind,page_x,feed_mult,chance,actual_x   kind = standard or alternate. feed_mult only for standard. actual_x the same on every row of an entry, no boost, Standard, not placed.
FORMULAS FOR ALTERNATES, written Dec 29, 2026, 9:45 PM, before any alternate checkout:
 PAGE   the page prices multiplied
 FEED   base x each multiplier, an alternate's taken as page / 1.87
 LIFT   base x each multiplier, an alternate's taken as page x (his standard pick's multiplier x 1.87 / his standard page price) / 1.87, so the slip lifts it as much as the standard one
A formula is right for an entry when it is within 1%. It is only accepted at 5+ entries from different games, 2+ days, both sports, right on every one, and no other formula right on them all. Standard picks must land within 1% of base x multipliers in the same sitting, or the sitting is not used.
Money back per $1 of an entry = combined chance x actual payout. Combined chance is only worked out for picks from different games. A per pick figure is never shown as an entry figure."""
import csv,sys,math,collections
BASE={2:3.5,3:6.5,4:12,5:20}
def work(R):
  o=[];STD={(r['player'],r['stat'],r['side']):r for r in R if r['kind']=='standard'}
  E=collections.OrderedDict();[E.setdefault(r['entry'],[]).append(r) for r in R]
  for n,L in E.items():
    b=BASE[len(L)];a=float(L[0]['actual_x']) if L[0]['actual_x'] else None;pg=[float(r['page_x']) for r in L];d=dict(entry=n,picks=len(L),actual=a,games=len({r['game'] for r in L}))
    fm,lf=[],[]
    for r,p in zip(L,pg):
      if r['kind']=='standard':fm.append(float(r['feed_mult']));lf.append(float(r['feed_mult']))
      else:
        fm.append(p/1.87);s=STD.get((r['player'],r['stat'],r['side']));lf.append(p*float(s['feed_mult'])/float(s['page_x']) if s else None)
    d['PAGE']=math.prod(pg);d['FEED']=b*math.prod(fm);d['LIFT']=b*math.prod(lf) if None not in lf else None
    d['right']=[k for k in('PAGE','FEED','LIFT') if a and d[k] and abs(d[k]/a-1)<=.01]
    c=[float(r['chance']) for r in L if r['chance']];d['chance']=math.prod(c) if len(c)==len(L)==d['games'] else None;d['need']=1/a if a else None;d['back']=d['chance']*a if a and d['chance'] else None;o.append(d)
  return o
def show(d):
  f=lambda x,u='x':'not known' if x is None else f'{x:.2f}{u}'
  print(f"{d['entry']}: {d['picks']} picks, actual {f(d['actual'])} | PAGE {f(d['PAGE'])} FEED {f(d['FEED'])} LIFT {f(d['LIFT'])} | right {d['right'] or 'none'} | combined chance "+('not known' if d['chance'] is None else f"{100*d['chance']:.1f}%")+' needs '+('not known' if d['need'] is None else f"{100*d['need']:.1f}%")+f" back per $1 {f(d['back'],'')}")
if __name__=='__main__':
  for d in work(list(csv.DictReader(open(sys.argv[1])))):show(d)
