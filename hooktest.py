"""Runs the football hook the way rulecheck.py does, inside a function, on two made-up players"""
import os,sys,types,tempfile,pickle,collections,pandas as pd,curves2 as c
D=tempfile.mkdtemp();open(D+'/h.py','w').write(c.HEAD);open(D+'/b.py','w').write(c.NFL);os.environ.update(CVHEAD=D+'/h.py',CVBODY=D+'/b.py',CVOUT=D+'/o.pkl',CVTOKEN='t',CVSEASON='2026')
ly=types.ModuleType('lastyear');ly.games=lambda:pd.DataFrame([dict(game_id='G1',gameday='2026-12-20')]);sys.modules['lastyear']=ly
cols='receptions receiving_yards targets rushing_yards carries passing_yards attempts completions passing_interceptions fg_made pat_made'.split();pd.read_parquet=lambda u:pd.DataFrame([dict(player_id='i1',game_id='G1',**{z:3. for z in cols})])
ip=lambda a:100/(a+100) if a>0 else -a/(-a+100);key=lambda s:s;GR={};TM={'Aa':'A','Bb':'B'};WHO={('nfl',p,'A'):(i,) for p,i in(('One','i1'),('Two','i2'),('Three','i3'))};PLAY={('nfl','i1'):{'2026-12-20':('B',1,(50,0),'A')},('nfl','i2'):{'2026-12-20':('B',1,(20,0),'A')},('nfl','i3'):{'2026-12-20':('B',1,(0,0),'A')}};STAT={}
def inside():
  S=dict(g=dict(g1=dict(a='X Aa',h='Y Bb',t='2026-12-20T18:00:00Z',r=[['fanduel','player_receptions+',p,2.5,-150,None] for p in('One','Two','Three')]+[['fanduel','player_odd+','One',2.5,-150,None]])))
  exec(c.HOOK)
try:inside()
except SystemExit:pass
z=pickle.load(open(D+'/o.pkl','rb'));assert [(r['p'],r['v'],r['how']) for r in z['rows']]==[('i1',3.,'official'),('i2',0.,'zero, had a snap')],z;print(z['counts']);print('HOOK TEST PASS')
