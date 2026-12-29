"""Made up props with known answers, to check the sorting of movestudy.py."""
import sys;sys.argv=['x','test'];import movestudy as M
S=lambda *a:[(t,n,q) for t,n,q in a]
def b(ud,bk):return dict(mk='player_points',ud=ud,bk=bk)
flat={x:S((-80000,20.5,.50)) for x in'abc'}
def up(t,d=0):return {x:S((-80000,20.5,.50),(t+d*i,20.5,.55)) for i,x in enumerate('abc')}
T=-3600;U0=S((-80000,20.5,.50));C=[
 ('nothing moved','neither',b(U0,flat)),
 ('books moved 30 min before','books only',b(U0,up(T-1800))),
 ('Underdog moved 30 min before','Underdog only',b(S((-80000,20.5,.50),(T-1800,20.5,.45)),flat)),
 ('Underdog changed its number','Underdog only',b(S((-80000,20.5,.50),(T-1800,22.5,.50)),{x:S((-80000,20.5,.50)) for x in'abc'})),
 ('both, 20 min apart','both',b(S((-80000,20.5,.50),(T-600,20.5,.55)),up(T-1800))),
 ('both, 1 min apart','uncertain',b(S((-80000,20.5,.50),(T-1740,20.5,.55)),up(T-1800))),
 ('books moved 1 min before the look','uncertain',b(U0,up(T-60))),
 ('Underdog moved 90 s before the look','uncertain',b(S((-80000,20.5,.50),(T-90,20.5,.45)),flat)),
 ('Underdog swapping two numbers','neither',b(S(*[(T-9000+600*i,20.5 if i%2 else 22.5,.50 if i%2 else .50) for i in range(15)]),flat)),
 ('books all swapping two numbers','neither',b(U0,{x:S(*[(T-9000+600*i,20.5 if i%2 else 22.5,.50) for i in range(15)]) for x in'abc'})),
 ('a small change','neither',b(S((-80000,20.5,.50),(T-1800,20.5,.52)),flat)),
 ('moved 2 hours before','neither',b(S((-80000,20.5,.50),(T-7200,20.5,.45)),flat)),
 ('moved and came back','neither',b(S((-80000,20.5,.50),(T-2400,20.5,.40),(T-1200,20.5,.50)),flat)),
 ('no price an hour before','uncertain',b(S((T-1200,20.5,.50)),flat))]
bad=0
for n,w,x in C:
  l=M.last(x['ud'],T)[1];g=M.group(x,T,l)[0];bad+=g!=w;print('MST','ok  ' if g==w else 'WRONG',n,'->',g,'' if g==w else 'wanted '+w)
r=dict(mk='player_points',sp='nba',g='1',d='x',p='a',tm='T',a=25,t0=0,news=[],raw=[(-80000,20.5,-110,-110),(-3000,20.5,110,-140)],ud=[(-80000,20.5,.5),(-3000,20.5,.45)],bk={x:[(-80000,20.5,.5)] for x in'abc'})
p=M.pick(r);ok=p and p['min']==30 and p['s']=='o' and p['grp']=='Underdog only' and p['y']==1 and abs(p['need']-1/2.1)<.001;bad+=not ok;print('MST','ok  ' if ok else 'WRONG','one pick, first look it is good',{k:p[k] for k in('min','s','grp','said','listed','need','slip','needslip','y')} if p else None)
for n,sn,pl,w in(('line last seen after the look',{(20.5,'o'):-60},[],'Underdog only'),('line last seen before the look',{(20.5,'o'):-2500},[],'uncertain'),('bet type pulled at the look',{(20.5,'o'):-60},[(-2000,-1000)],'uncertain'),('bet type pulled and back before the look',{(20.5,'o'):-60},[(-9000,-8000)],'Underdog only')):
  g=M.pick(dict(r,seen=sn,pulled=pl))['grp'];bad+=g!=w;C.append(0);print('MST','ok  ' if g==w else 'WRONG',n,'->',g)
print('MST',len(C)+1-bad,'of',len(C)+1,'right');sys.exit(bool(bad))
