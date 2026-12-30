"""python compare.py sample.json screens.csv out.csv. screens.csv, typed from his screenshots: player,stat,side,line,mult,open,main (yes on the standard number),shot (ISO time). Pass marks are in README.md. Writes only the choices that are on his screens."""
import sys,json,csv,collections,statistics as st,re,unicodedata
from datetime import datetime
key=lambda s:re.sub(r'[^a-z]','',re.sub(r'\b(jr|sr|ii|iii|iv)\b\.?','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()))
def kinds(rows):
  """rows: (player, stat, number, side, multiplier, from the alternate list). What each number really is: standard = in the plain list; standard, not 1x = the only number that bet has; alternate = differs from a known standard number; unclear = several numbers and none in the plain list, so only his screen can say."""
  G=collections.defaultdict(lambda:collections.defaultdict(list))
  for p,s,n,_,_,a in rows:G[p,s][n].append(a)
  o={}
  for k,v in G.items():
    std=[n for n,a in v.items() if not all(a)]
    for n in v:o[k+(n,)]='standard' if n in std else 'alternate' if len(std)==1 else 'standard, not 1x' if len(v)==1 else 'unclear'
  return o
def flat(d):
  return [(key(o.get('description') or ''),m['key'].replace('_alternate','').replace('player_',''),float(o['point']) if o.get('point') is not None else None,o['name'].lower(),o.get('multiplier'),m['key'].endswith('_alternate'),o.get('price'),m.get('last_update')) for b in d.get('bookmakers',[]) if b['key']=='underdog' for m in b['markets'] for o in m['outcomes']]
def stamps(files):
  """Is their time stamp when a price CHANGED, or only when they last looked? Needs 2+ pulls a few minutes apart. Judged per stat list, the level their stamp sits at."""
  P=[json.load(open(f)) for f in sorted(files)];same_moved=same_still=ch_moved=ch_still=0
  for a,b in zip(P,P[1:]):
    A,B=(collections.defaultdict(lambda:[set(),None]) for _ in(0,1))
    for D,j in((A,a),(B,b)):
      for p,s,n,side,mu,al,pr,t in flat(j['data']):D[s,al][0].add((p,n,side,mu,pr));D[s,al][1]=t
    for k in set(A)&set(B):
      ch=A[k][0]!=B[k][0];mv=A[k][1]!=B[k][1]
      if ch and mv:ch_moved+=1
      elif ch:ch_still+=1
      elif mv:same_moved+=1
      else:same_still+=1
  n=same_moved+same_still+ch_moved+ch_still
  v='BROKEN, prices changed under an old stamp' if ch_still else 'LAST LOOK, not last change' if same_moved else 'LAST CHANGE, so far' if ch_moved>=3 and same_still>=3 else 'TOO FEW to say'
  print(f'stamps over {len(P)} pulls, {n} lists: same prices and stamp moved {same_moved}, same and stamp stayed {same_still}, changed and stamp moved {ch_moved}, changed and stamp stayed {ch_still} | the stamp means:',v);return v
T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'))
def run(sample,screens,out):
  J=json.load(open(sample));U={};B=collections.defaultdict(dict);asked=T(J['asked'])
  for b in J['data'].get('bookmakers',[]):
    for m in b['markets']:
      by=collections.defaultdict(dict)
      for o in m['outcomes']:
        k=(key(o.get('description') or ''),m['key'].replace('_alternate','').replace('player_',''),float(o['point']) if o.get('point') is not None else None);by[k][o['name'].lower()]=o['price']
        if b['key']=='underdog':U[k+(o['name'].lower(),)]=(o.get('multiplier'),o['price'],m.get('last_update'),m['key'].endswith('_alternate'))
      if b['key']!='underdog':
        for k,v in by.items():
          if 'over' in v and 'under' in v:a,c=1/v['over'],1/v['under'];B[k][b['key']]=a/(a+c)
  R=[];KI=kinds([r[:6] for r in flat(J['data'])])
  for r in csv.DictReader(open(screens)):
    k=(key(r['player']),r['stat'],float(r['line']));s={'higher':'over','lower':'under'}.get(r['side'],r['side']);u=U.get(k+(s,));op=r['open'].strip().lower() in('1','yes','true');f=B.get(k);p=None
    if f and len(f)>=3:p=st.median(f.values());p=p if s=='over' else 1-p
    R.append(dict(player=r['player'],stat=r['stat'],side=s,line=r['line'],screen_open=op,screen_mult=float(r['mult']) if r['mult'] else None,found=bool(u),screen_kind='standard' if r['main'].strip().lower() in('1','yes','true') else 'alternate',feed_kind=KI.get(k,''),feed_mult=u and u[0],listed_as_alternate=u and u[3],stamp_age_s=round((asked-T(u[2])).total_seconds()) if u and u[2] else None,shot_gap_s=round(abs((asked-T(r['shot'])).total_seconds())),books=len(f or ()),book_chance=p and round(p,4)))
  if not R:sys.exit('no screens')
  O=[r for r in R if r['screen_open']];F=[r for r in O if r['found']];M=[r for r in F if r['screen_mult'] is not None];ok=[r for r in M if r['feed_mult'] is not None and abs(r['feed_mult']-r['screen_mult'])<=.0201];bad=[r for r in R if not r['screen_open'] and r['found']];A=[r['stamp_age_s'] for r in F if r['stamp_age_s'] is not None]
  N=collections.defaultdict(set);AL=[r for r in O if r['screen_kind']=='alternate'];[N[r['player'],r['stat']].add(r['line']) for r in AL];wrong=[r for r in F if r['feed_kind']!='unclear' and r['feed_kind'].split(',')[0]!=r['screen_kind']];unc=[r for r in F if r['feed_kind']=='unclear'];PL={p for (p,_),v in N.items() if len(v)>=2};late=[r for r in R if r['shot_gap_s']>180]
  res=dict(enough=len(AL)>=40 and len(PL)>=4,there=bool(AL) and sum(r['found'] for r in AL)/len(AL)>=.95 and len(F)/len(O)>=.95,kinds_right=bool(F) and (len(wrong)+len(unc))/len(F)<=.05,multipliers=bool(M) and len(ok)/len(M)>=.95,closed=not bad,fresh=len(A)==len(F)>0 and max(A)<=300,in_time=not late)
  print(f"{J['sport']}: open choices on screen {len(O)}, real alternates {len(AL)}, players with 2+ of them {len(PL)}, found {len(F)}, multipliers within .02 {len(ok)} of {len(M)}, standard or alternate mislabeled {len(wrong)}, unclear {len(unc)}, closed on screen but in feed {len(bad)}, oldest stamp {max(A) if A else 'none'} s, screens over 3 minutes off {len(late)}")
  for k,v in res.items():print('  ',k,'PASS' if v else 'no')
  v='PASS' if all(res.values()) else 'TOO FEW' if not res['enough'] else 'NOT A FAIR TEST, screens too far from the pull' if late else 'FAIL';print('RESULT',v)
  g=open(out,'w',newline='');w=csv.DictWriter(g,R[0].keys());w.writeheader();w.writerows(R);g.close();return v
if __name__=='__main__':stamps(sys.argv[2:]) if sys.argv[1]=='stamps' else run(*sys.argv[1:4])
