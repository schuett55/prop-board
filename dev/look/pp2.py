import json;A=json.load(open('/tmp/navmock/assets.json'));d=A.pop('defs');s=open('/tmp/navmock/pp2.html').read()
assert s.count('/*DEFS*/')==1==s.count('/*ASSETS*/');open('/home/claude/out/pp2/index.html','w').write(s.replace('/*DEFS*/',d).replace('/*ASSETS*/',json.dumps(A,separators=(',',':')).replace('</','<\\/')))
