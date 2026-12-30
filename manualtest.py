import json,csv,manual as M
def book(k,q):  # q: line -> over american, under american
  return dict(key=k,markets=[dict(key='player_points',line_type='alternate',outcomes=[dict(name='Over',description='Test A',point=l,price=a),dict(name='Under',description='Test A',point=l,price=b)]) for l,(a,b) in q.items()])
Q={19.5:(-200,170),24.5:(-110,-110)};d=dict(away_team='X',home_team='Y',commence_time='',bookmakers=[book(k,Q) for k in('fanduel','betmgm','pinnacle')]+[book('courtside',{29.5:(300,-400)}),book('draftkings',{29.5:(300,-400)}),book('fanduel',{29.5:(300,-400)}),book('kalshi',Q)])
json.dump(d,open('/tmp/mb.json','w'));G=M.books('/tmp/mb.json')
c,n=M.chance(G,'Test A Jr.','points',19.5,'over');assert n==3 and abs(c-(200/300)/(200/300+100/270))<1e-9
assert abs(M.chance(G,'Test A','points',24.5,'under')[0]-.5)<1e-9
assert M.chance(G,'Test A','points',29.5,'over')==(None,2)  # a copy counts once
g=open('/tmp/ms.csv','w');g.write('sport,player,stat,side,line,x,main,open,shot\nNBA,Test A,points,higher,19.5,1.45x,no,yes,\nNBA,Test A,points,higher,24.5,1.87,yes,yes,\nNBA,Test A,points,lower,19.5,1.9,no,yes,\nNBA,Test A,points,lower,24.5,2.4,no,yes,\nNBA,Test A,points,lower,x,2.4,no,yes,\n');g.close()
R,bad,odd=M.load('/tmp/ms.csv');assert bad==[6] and odd==[('Test A','points','under')],(bad,odd)
o=M.judge(R,[G]);assert o[0]['guess']==round(.93/c,2) and abs(o[1]['worth']-.935)<1e-9;M.report(o)
mk=lambda i:dict(game=str(i),chance=.7,x=1.4,open=True,worth=.98);s=M.slips([mk(1),mk(1),mk(2),mk(3)],3,.6);assert len(s)==2 and abs(s[0][1]-.343)<1e-9 and abs(s[0][2]-2.744)<1e-9
print('ALL MANUAL TESTS PASS')
