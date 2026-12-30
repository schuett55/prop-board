"""WHOLE ENTRIES, research only. Page price (one pick), actual payout (the checkout) and chance (sportsbooks) are kept apart. python entry.py entries.csv
entries.csv: sport,date,entry,player,game,stat,side,line,kind,page_x,feed_mult,std_page_x,std_mult,chance,actual_x,pred_x
  kind = standard or alternate. page_x = the price on his player page. feed_mult = Underdog's multiplier from the feed, standard picks only (1.00 = a 1x line). std_page_x and std_mult = the same player's STANDARD pick on the same side, alternates only. actual_x = the checkout, Standard play, no boost, not placed.

VERSION 2, FROZEN Dec 29, 2026, before any alternate checkout. FREEZE.txt holds this file's fingerprint. Version 1 (9:40 PM, never used on a real entry) had two bugs found by the outside audit: a tie after five entries could still be accepted after eight, and 2, 3, 4 picks passed as 3, 4, 5. Five formulas, b = 3.5, 6.5, 12, 20 for 2, 3, 4, 5 picks, n = picks:
 PAGE   every page price multiplied, standard ones too
 FEED   b x each pick's multiplier. Standard: the feed's. Alternate: page / 1.87
 SPLIT  b x each pick's multiplier. Standard: the feed's. Alternate: page / (b to the power 1/n), so an alternate pays exactly its page price
 LIFT   b x each pick's multiplier. Standard: the feed's. Alternate: page x std_mult / std_page_x, lifted as much as that player's standard pick
 SUBSET b of the STANDARD picks alone (1.87 for one, 1 for none) x their feed multipliers x the alternates' page prices
RIGHT on an entry: the checkout is inside what the formula gives when every shown price could be rounded by .005, plus .3% either way. A feed multiplier of exactly 1 is exact.
STANDARD FIRST: an entry counts only if an all standard entry of the same sport and day is right by FEED and none that day is wrong. Before anything is chosen, all standard entries of 3, 4 AND 5 picks must each have been right in that sport.
COUNTS: 3, 4 or 5 picks, at least one alternate, every pick from a different game, no alternate pick in more than two entries. Entries are taken in the order of the file, which is the order they were captured.
STAGE 1, CHOOSE, each sport on its own: go on until there are 5+ entries with sizes 3, 4 and 5 all there, a mixed one, an all alternates one, 2+ days, AND exactly one formula right on every one. A tie means more entries, never a pick. The winner is then fixed. If none is left: NO FORMULA.
STAGE 2, CONFIRM: only the next 3 entries, one of each size, each with pred_x (the winner's payout) written down before the checkout is seen. Right on all 3: ACCEPTED. One wrong or without a prediction: REJECTED. Nothing from stage 1 is looked at again, and no other formula can step in.
One sport never vouches for the other. A changed formula needs a new name and new entries.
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
    a=float(L[0]['actual_x']) if L[0]['actual_x'] else None;al=sum(r['kind']=='alternate' for r in L);d=dict(sport=k[0],date=k[1],entry=k[2],picks=len(L),alts=al,apart=len({r['game'] for r in L})==len(L),actual=a,pred=float(L[0]['pred_x']) if L[0].get('pred_x') else None,f={h:span(L,h) for h in F},ids=[(r['player'],r['stat'],r['side'],r['line']) for r in L if r['kind']=='alternate'])
    d['right']=[h for h,(v,lo,hi) in d['f'].items() if a and lo*.997-.005<=a<=hi*1.003+.005]
    c=[float(r['chance']) for r in L if r['chance']];d['chance']=math.prod(c) if len(c)==len(L) and d['apart'] else None;d['need']=1/a if a else None;d['back']=d['chance']*a if a and d['chance'] else None;o.append(d)
  return o
def verdict(D,sport):
  D=[d for d in D if d['sport']==sport and d['actual'] and d['apart'] and d['picks'] in(3,4,5)];S=[d for d in D if not d['alts']]
  good={d['date'] for d in S if 'FEED' in d['right']}-{d['date'] for d in S if 'FEED' not in d['right']};sizes={d['picks'] for d in S if d['date'] in good};use=[];n=collections.Counter()
  for d in D:
    if d['alts'] and d['date'] in good and all(n[i]<2 for i in d['ids']):use.append(d);n.update(d['ids'])
  live=list(F);win=None;W=['entries']
  for i,d in enumerate(use):
    live=[h for h in live if h in d['right']];A=use[:i+1]
    if not live:return use,[],'NO FORMULA'
    W=[]
    if len(A)<5:W.append(f'{5-len(A)} more entries')
    if not {3,4,5}<={a['picks'] for a in A}:W.append('sizes 3, 4 and 5')
    if not any(0<a['alts']<a['picks'] for a in A):W.append('a mixed one')
    if not any(a['alts']==a['picks'] for a in A):W.append('an all alternates one')
    if len({a['date'] for a in A})<2:W.append('a second day')
    if not {3,4,5}<=sizes:W.append('standard checks of 3, 4 and 5')
    if len(live)>1:W.append('a tie broken between '+' and '.join(live))
    if not W:win=live[0];B=use[i+1:i+4];break
  if not win:return use,live,'CHOOSING, needs '+', '.join(W)
  for d in B:
    if win not in d['right'] or not d['pred'] or abs(d['pred']-d['f'][win][0])>.011:return use,[win],f'REJECTED {win}'
  if len({d['picks'] for d in B})<len(B):return use,[win],f'REJECTED {win}, the three must be one of each size'
  return use,[win],f'ACCEPTED {win}' if len(B)==3 else f'CHOSEN {win}, {3-len(B)} blind to go'
def show(d):
  x=lambda v,u='x':'not known' if v is None else f'{v:.2f}{u}';p=lambda v:'not known' if v is None else f'{100*v:.1f}%'
  print(f"{d['sport']} {d['date']} {d['entry']}: {d['picks']} picks, {d['alts']} alternates, checkout {x(d['actual'])} | "+' '.join(f'{h} {v[0]:.2f}' for h,v in d['f'].items())+f" | right {d['right'] or 'none'} | combined chance {p(d['chance'])}, needs {p(d['need'])}, back per $1 {x(d['back'],'')}")
if __name__=='__main__':
  D=work(list(csv.DictReader(open(sys.argv[1]))));[show(d) for d in D]
  for s in sorted({d['sport'] for d in D}):u,l,v=verdict(D,s);print(s,len(u),'entries count, standing',l,'|',v)
