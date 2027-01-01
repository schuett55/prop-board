import re,json;src=open('/tmp/navmock/shot.py').read().split("  for w,h,dark in(")[0]
exec(src+"""
  A={};q=opn(393,852,1,(0,0));E=lambda x:q.evaluate('c=>window.__ev(c)',x)
  for s,T in(('nfl','KC DEN DET CHI SEA SF'),('nba','BOS NY LAL PHX MIA ORL')):
    q.tap(f'#sp [data-sp={s}]')
    for t in T.split():A['j'+t]=E(f"jy('{t}',46)")
    q.tap('#jp [data-j=pd]');q.wait_for_timeout(1400);A['rick_'+s]=q.evaluate("(()=>{const c=document.querySelector('#pd canvas');return[c.width,c.height,c.toDataURL('image/webp',.86)]})()")
  A['nav']=q.evaluate("[...document.querySelectorAll('#nav button')].map(b=>[b.dataset.view,b.textContent.trim(),b.querySelector('svg').innerHTML])");A['sport']=E("Object.fromEntries(Object.entries(SPORT).map(([k,v])=>[k,[v.n,v.on,v.full||v.n,v.i]]))");A['defs']=q.evaluate("document.querySelector('header defs').innerHTML")
  json.dump(A,open('/tmp/navmock/assets.json','w'));print({k:(len(v) if isinstance(v,str) else v[:2] if k[:4]=='rick' else len(v)) for k,v in A.items()},q.er)
""")
