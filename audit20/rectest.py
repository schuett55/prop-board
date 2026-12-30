import sys,json;sys.argv=['x'];src=open('/home/claude/fx/pagetest.py').read().split("bad=0\n")[0];src=src.replace('8981','8983');exec(src)
from PIL import Image
D=json.loads(open('/home/claude/fx/mig/data.js').read()[13:-1].replace('<\\/','</'))
D['pp']=dict(asof='',sports=json.loads(open('/home/claude/fx/migpp/data.js').read()[13:-1].replace('<\\/','</'))['sports'])
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);put(D,'2026-12-29T16:00:00Z')
  for k in P:
    for sp in('nfl','nba'):
      c,g,er,E=opn(b,k,'2026-12-29T16:05:00Z',dict(sp=sp,v='record'),w=360);E(f"S.sp='{sp}';S.v='record';draw(1)");print(k,sp,er,'sideways',g.evaluate('document.documentElement.scrollWidth-innerWidth'))
      if k=='new':print(E("$('rc').innerText.slice(0,2600)"));E("[...document.querySelectorAll('#rc details.day')].slice(0,2).forEach(d=>d.open=true);[...document.querySelectorAll('#rc details.ps.won')].slice(0,2).forEach(d=>d.open=true)")
      time.sleep(.2);g.screenshot(path=f'/home/claude/fx/shot_record_{k}_{sp}.png',full_page=True);c.close()
finally:srv.kill()
