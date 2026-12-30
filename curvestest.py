"""Made-up players: does the matched curve find the truth, and does ordering work"""
import curves as c,math,random
assert c.pava([.5,.6,.4],[1,1,1])==[.55,.55,.4] and c.pava([.7,.5],[1,1])==[.7,.5]
rnd=random.Random(2);D=[]
for i in range(900):
  mu=rnd.uniform(12,24);tr=lambda n:c.ex((mu-n)/3.2);main=round(mu)-.5;two={};one={}
  for j in range(9):  # half the books only post their own main number and lean its way
    lean=rnd.gauss(0,.25);n=main+(1 if j<4 else 0)
    for x in([n] if j%2 else [n-2,n-1,n,n+1,n+2]):two.setdefault(x,{})[f'b{j}']=c.ex(c.lo(tr(x))+lean+(.25 if j<4 else 0))
    for x in(9.5,14.5,19.5,24.5):
      if tr(x)>.03:one.setdefault(x,{})[f'b{j}']=(min(.97,c.ex(c.lo(tr(x))+lean)/.92),False)
  z=-math.log(1/rnd.random()-1);D.append(dict(d=f'd{i//15:02}',g=i,p=i,mk='player_points',v=mu+3.2*z,two=two,one=one))
c.test1('MADE UP',[('a',D[:450]),('b',D[450:])]);c.test2('MADE UP',[('a',D[:450]),('b',D[450:])]);print('CURVES TEST RAN')
