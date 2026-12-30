"""Final numbers by the live app's own rule (live_engine.py = engine.py of 93003bd, untouched). A number, 'void' (did not play), or '' (not known for sure). Never turns a missing stat into 0. python truth.py ask.json answers.json"""
import sys,json,io,os,contextlib
H=os.path.dirname(os.path.abspath(__file__));q_,a_=sys.argv[1:3];A=json.load(open(q_));sys.argv=['engine.py','/tmp/truthwork'];s=open(H+'/live_engine.py').read();h=s.split('# --- what is needed')[0]
p=s[s.index("def played(sp,pid,m):"):s.index("def actual(sp,pid,m,team,date):")];a=s[s.index("def actual(sp,pid,m,team,date):"):];a=a[:a.index('\n# --- grade')]
with contextlib.redirect_stdout(io.StringIO()):exec(compile(h+'\n'+p+a,'live_engine','exec'));load_nba()
if not FINAL:sys.exit('no final games read')
json.dump(dict(final=[(sp,t,d) in FINAL for sp,pid,m,t,d in A],v=[actual(*x) for x in A]),open(a_,'w'))
