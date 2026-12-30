"""How a slip is graded. No network. BASE is Underdog's Standard payout."""
BASE={0:1,1:1.87,2:3.5,3:6.5,4:12,5:20};BE=.5373
def leg(r,s,l):  # r: number as text, 'void' or ''. Returns 1, 0, None (did not play) or 'x' (not known)
  if r=='void':return None
  if r in('',None):return 'x'
  v=float(r)
  if v!=v or v==l:return 'x'
  return int((v>l)==(s=='o'))
def slip(L):  # L: [(result text, side, line, payout multiplier)]. Returns (leg value, money back per $1) or None when any leg is not known, even if another leg already lost
  y=[(leg(r,s,l),m) for r,s,l,m in L]
  if any(a=='x' for a,_ in y):return None
  y=[z for z in y if z[0] is not None]
  if not y:return None
  back=0 if any(a==0 for a,_ in y) else BASE[len(y)]
  for _,m in y:back*=m
  return 100*sum(a*m/BE for a,m in y)/len(y),back
def state(final):  # one day: every game must be over before anything on it is graded
  return 'ready' if final and all(final) else 'waits'
def verdict(lo,hi,unknown,pairs,days,need):
  if days<need:return 'NOT YET'
  if unknown>.05*(pairs+unknown):return 'NO VERDICT: too many slips could not be graded'
  return 'AHEAD' if lo>0 else 'BEHIND' if hi<0 else 'NOT SETTLED'
if __name__=='__main__':
  S=slip;W=('10','o',5.5,1);X=('3','o',5.5,1);V=('void','o',5.5,1);U=('','o',5.5,1);n=lambda a,b:abs(a-b)<1e-9
  T=[S([W,W,W])[1]==6.5,S([W,W,X])[1]==0,S([W,W,V])[1]==3.5,S([W,V,V])[1]==1.87,S([V,V,V]) is None,S([W,W,U]) is None,S([X,W,U]) is None,S([(None,'o',5.5,1),W,W]) is None,S([('nan','o',5.5,1),W,W]) is None,leg('0.0','u',.5)==1,leg('0.0','o',.5)==0,leg('','u',.5)=='x',leg('5','o',5)=='x',n(S([W,X])[0],50/BE),n(S([('10','o',5.5,1.2),W,W])[1],7.8),state([True,False])=='waits',state([])=='waits',state([True])=='ready',verdict(1,2,0,100,59,60)=='NOT YET',verdict(1,2,6,94,60,60).startswith('NO VERDICT'),verdict(1,2,5,95,60,60)=='AHEAD',verdict(-1,2,0,99,60,60)=='NOT SETTLED',verdict(-3,-1,0,99,60,60)=='BEHIND']
  print('ND grading tests',sum(T),'of',len(T));assert all(T),[i for i,t in enumerate(T) if not t]
