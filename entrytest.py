import entry
r=lambda e,p,k,x,m,c,a,g=None:dict(entry=e,player=p,game=g or p,stat='points',side='over',line='',kind=k,page_x=str(x),feed_mult=str(m),chance=str(c),actual_x=str(a))
D=entry.work([r('Dec 27','G','standard',1.74,1,'',5.39),r('Dec 27','J','standard',1.80,1,'',5.39),r('Dec 27','C','standard',1.55,.83,'',5.39)])[0]
assert abs(D['FEED']-5.395)<1e-9 and abs(D['PAGE']-4.8546)<1e-9 and D['right']==['FEED','LIFT'] and D['back'] is None;entry.show(D)
S=[r('A',p,'standard',1.8,1,.5,6.5) for p in'abc'];B=[r('B',p,'alternate',1.5,'',.6,a) for p in'abc' for a in(3.38,)]
D=entry.work(S+B);assert D[1]['right']==['PAGE','FEED'] and abs(D[1]['back']-.216*3.38)<1e-9 and abs(D[0]['back']-.8125)<1e-9
D=entry.work(S+[dict(x,actual_x='3.76') for x in B]);assert D[1]['right']==['LIFT'],D[1]
D=entry.work([r('A',p,'standard',1.8,1,.5,6.5,'same') for p in'abc']);assert D[0]['chance'] is None
print('ALL ENTRY TESTS PASS')
