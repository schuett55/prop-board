"""Final numbers for the asked players, read by the live app's own rules (live_engine.py = engine.py of 93003bd, untouched). 'void' did not play, '' not known for sure."""
import sys,json,io,contextlib
A=json.load(open('/tmp/ask.json'));sys.argv=['engine.py','/tmp/truthwork'];s=open('live_engine.py').read();h=s.split('# --- what is needed')[0];a=s[s.index("def actual(sp,pid,m,team,date):"):];a=a[:a.index('\n# --- grade')]
p=s[s.index("def played(sp,pid,m):"):s.index("def actual(sp,pid,m,team,date):")]
with contextlib.redirect_stdout(io.StringIO()):exec(compile(h+'\n'+p+a,'live_engine','exec'))
with contextlib.redirect_stdout(io.StringIO()):load_nba() if A[0][0]=='nba' else load_nfl()
if not FINAL:sys.exit('no final games read')
json.dump([actual(*q) for q in A],open('/tmp/ans.json','w'))
