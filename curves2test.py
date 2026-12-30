import curves2 as c,pickle,tempfile,os
D=tempfile.mkdtemp();f=D+'/o.pkl'
def no(w,*a):
  try:c.load(*a)
  except c.Bad as e:assert w in str(e),e;return
  raise AssertionError(w)
no('no file',f,'t',2026,0);pickle.dump(dict(token='old',season=2026,rows=[1]*2000),open(f,'wb'));no('another run',f,'t',2026,0);no('an error',f,'old',2026,1);no('is for',f,'old','nba',0);pickle.dump(dict(token='t',season=2026,rows=[1]*5),open(f,'wb'));no('only 5',f,'t',2026,0)
pickle.dump(dict(token='t',season=2026,rows=[1]*2000),open(f,'wb'));assert c.load(f,'t',2026,0)
# the sorter: milestone, plain over, two sided, unknown player, unknown stat
G=dict(GR={'courtside':'draftkings'},ip=lambda a:100/(a+100) if a>0 else -a/(-a+100));exec(c.HEAD,G);G['add'](('g','d',[['fanduel','player_points+','A',9.5,-200,None],['fanduel','player_points','A',12.5,110,None],['fanduel','player_points','A',14.5,-110,-110],['fanduel','player_points','Gone',14.5,-110,-110],['fanduel','player_odd','A',1.5,-110,-110]]),lambda p:p if p=='A' else None,lambda w,mk:(None,'left out') if 'odd' in mk else (0.,'box score'),0)
r,=G['OUT'];assert list(r['one'])==[9.5] and list(r['lone'])==[12.5] and list(r['two'])==[14.5] and G['CT']['price without a player who played']==1 and G['CT']['left out']==1
print('CURVES2 TESTS PASS')
