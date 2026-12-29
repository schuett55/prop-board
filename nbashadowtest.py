"""Checks for nbashadow.py on made up games. python nbashadowtest.py"""
import os;os.environ.setdefault('PROPLINE_KEY','x');os.environ.setdefault('BOARD_PASS','x'*12)
import random,collections,nbashadow as N,nba_opt as S
rnd=random.Random(1);T0=1798650000.0;GM={f'G{i}':T0+[0,300,3600,3600,10800][i] for i in range(5)}
def legs_(seed=0,n=8):
  r=random.Random(seed);o=[]
  for g in GM:
    for i in range(n):
      m='player_rebounds' if i%3==0 else 'player_points';f=round(r.uniform(.46,.62),4);x=round(S.BE/f*r.uniform(.93,1.05),3)
      for s in 'ou':o.append(dict(p=f'{g}P{i}',pid=f'{g}P{i}',t=g+'ab'[i%2],g=g,m=m,mk=m,l=6.5,s=s,x=x,f=f if s=='u' else round(1-f,4),n=5,ez=r.uniform(-1,1),h=r.random()))
  return o
iso=N.iso
class Clock:t=0
def run(start,fail=lambda t:False,L=legs_,stale=0,games=None,end=12000):
  D=N.new();Clock.t=T0+start;n=0;calls=[]
  def look():
    calls.append(Clock.t-T0)
    if fail(Clock.t-T0):return None
    return dict(at=Clock.t-stale,games={k:iso(v) for k,v in (games(Clock.t-T0) if games else GM).items() if v>Clock.t},L=[dict(l) for l in L()],miss=0,left=4000)
  while n is not None and Clock.t<T0+end:n=N.tick(D,Clock.t,look);Clock.t+=n or 0
  return D,calls
def ok(n,c):print(('ok   ' if c else 'FAIL ')+n);assert c,n
D,c=run(-7200);C=[s for s in D['slips'] if s['kind']=='Core']
ok('slips are made, 3 and 4 legs only',C and {len(s['legs']) for s in C}<={3,4});ok('unders only',all(l['s']=='u' for s in C for l in s['legs']));ok('strictly one leg a game',all(len({l['g'] for l in s['legs']})==len(s['legs']) for s in D['slips']))
ok('nobody on more than 2',max(collections.Counter(l['p'] for s in C for l in s['legs']).values())<=2);ok('every slip passes the money gate on the books own chance',all(S.prod(l['f'] for l in s['legs'])*S.quoted(s['legs'])>1 for s in C))
ok('3 tip groups, each looked at, early and close (first two games share one)',len(D['at'])==3 and len(D['early'])==3 and len(D['close'])==3);ok('locked about 22 to 8 min before the first tip',480<=T0-S.TSV(D['locked'])<=N.LOCK);print('     looks used',len(c))
ok('single log holds each bet once',len({N.kk(l) for l in D['one']})==len(D['one']))
D,_=run(-7200,fail=lambda t:-1500<t<0);ok('no fresh prices: no slips, but later games still logged',D['slips']==[] and D['blocked'] and D['one'])
D,_=run(-7200,stale=1300);ok('prices over 20 minutes old: blocked',D['slips']==[] and not D['one'])
D,_=run(-7200,stale=1100);ok('prices 18 minutes old: allowed',bool(D['slips']))
def odd():
  L=legs_();[l.update(f=.75,x=1.0) for l in L if l['p']=='G0P1' and l['s']=='u'];return L
D,_=run(-7200,L=odd);ok('15%+ too good is held out and logged',all(l['p']!='G0P1' for s in D['slips'] for l in s['legs']) and any(l['p']=='G0P1' for l in D['check']) and all(not(l['p']=='G0P1' and l['s']=='u') for l in D['one']))
def nop():
  r=dict(d='x',p='A',pid='a',t='T',g='G',m='m',mk='player_points',l=5.5,f=.4,n=5,om=None,um=None,lg=[1],rk=3);return S.legs([r],'x')
ok('no price: the leg does not exist',nop()==[]);z=S.legs([dict(d='x',p='A',pid='a',t='T',g='G',m='m',mk='player_rebounds',l=5.5,f=.4,n=5,om=None,um=1,lg=[1,9],rk=1)],'x');ok('softest matchup lowers a rebounds under',N.nudge(z)[0]['nd']<0 and abs(z[0]['ez']-1)<1e-9)
L=legs_();ok('form off, matchup on rebounds only',all((l['nd']!=0)==(l['mk']=='player_rebounds') for l in N.nudge(L)));A=[dict(l,h=0) for l in L];B=[dict(l,h=1) for l in L];ok('form changes nothing in Core',[s['legs'] and [l['p'] for l in s['legs']] for s in N.build(A)[0] if s['kind']=='Core']==[[l['p'] for l in s['legs']] for s in N.build(B)[0] if s['kind']=='Core'])
def q():return [dict(l,q=1) if l['g']!='G4' else l for l in legs_()]
D,_=run(-7200,L=q);ok('questionable players never used, too few games means no slips',D['slips']==[])
D,_=run(-7200,L=lambda:[l for l in legs_() if l['g'] in('G0','G1')]);ok('two games: no main slips, never doubles up',all(s['kind']=='Core with 2 legs too' and len({l['g'] for l in s['legs']})==len(s['legs']) for s in D['slips']))
mv=lambda t:dict(GM,G2=GM['G2']+(1800 if t>-600 else 0));D,_=run(-7200,games=mv);ok('a tip that moves does not hang it',len(D['at'])>=3)
D,_=run(4000);ok('started late: only uses games that have not tipped',all(l['g']=='G4' for l in D['one']) and D['slips']==[])
D,_=run(-7200);[D['close'][k].update({a:[b[0],round(b[1]+.01,4),b[2]] for a,b in v.items()}) for k,v in D['close'].items()];R={(f'{g}P{i}',m):('void' if i==0 else 4 if i%2 else 9) for g in GM for i in range(8) for m in('player_rebounds','player_points')};N.settle(D,R)
ok('close is logged a point better',all(abs(l['p_close']-l['f']-.01)<.0002 for l in D['one']));ok('results fill in',all(l['res'] in('won','lost','void') for l in D['one']));N.report({'2026-12-29':D});src=open('nbashadow.py').read();ok('never starts the live board or writes a live branch','refresh.yml' not in src and "BR='nbashadowlog'" in src);print('ALL CHECKS PASS')
