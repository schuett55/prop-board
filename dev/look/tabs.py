import sys,re;sys.argv=['x'];src=open('/tmp/navmock/shot.py').read().split("  for w,h,dark in(")[0]
exec(src+"""
  import os
  for dark in (0,1):
    q=opn(393,852,dark,(59,34))
    for v in ['picks','injuries','trends','lines','early','record']:
      try:q.tap(f'#nav [data-view={v}]',timeout=3000)
      except Exception as e:print('no',v);continue
      q.wait_for_timeout(300);q.screenshot(path=f'/tmp/navmock/T{dark}_{v}.png')
    print(q.er[:3],q.evaluate("[...document.querySelectorAll('#nav button')].map(b=>b.dataset.view)"))
""")
