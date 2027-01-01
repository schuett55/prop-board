import sys;src=open('/tmp/navmock/shot.py').read().split("  for w,h,dark in(")[0].replace("import sys,json;","import sys,json;from PIL import Image;")
exec(src+"""
  def sheet(I,f,c):
    w=max(i.size[0] for i in I);h=max(i.size[1] for i in I);r=(len(I)+c-1)//c;o=Image.new('RGB',(c*(w+30)-30,r*(h+30)-30),'#6d726f')
    for i,x in enumerate(I):o.paste(x,((i%c)*(w+30),(i//c)*(h+30)))
    o.save(f)
  def go(q,sp,v,pg='slip',both=0,y=0):
    q.evaluate(f"__ev(\\"S.sp='{sp}';S.v='{v}';S.pg='{pg}';S.both={'true' if both else 'false'};draw(1)\\")");q.wait_for_timeout(250);q.evaluate(f'scrollTo(0,{y})');q.wait_for_timeout(120);q.screenshot(path='/tmp/navmock/_.png');return Image.open('/tmp/navmock/_.png').copy()
  O='/home/claude/out/'
  d=opn(393,852,1,(59,34));l=opn(393,852,0,(59,34))
  sheet([go(d,'nfl','picks'),go(d,'nfl','picks',y=560),go(d,'nba','picks'),go(l,'nfl','picks'),go(d,'nfl','picks','pd'),go(l,'nba','picks','gy'),go(d,'nfl','picks',both=1),go(l,'nba','live',both=1)],O+'PP2_Picks.png',4)
  for x in(d,l):x.evaluate("__ev(\\"S.won=['nfl','nba'].flatMap(sp=>DATA[sp].rec.slips.filter(x=>x.res=='won').map(x=>[sp,x.d,x.z,x.legs.length].join('|')))\\")")
  V=('injuries','trends','lines','early','record','live')
  sheet([go(d,'nfl',v) for v in V],O+'PP2_Pages_dark.png',3);sheet([go(l,'nba',v) for v in V],O+'PP2_Pages_light.png',3)
  def sheet_(q,js,n):
    q.evaluate(js);q.wait_for_timeout(450);q.screenshot(path='/tmp/navmock/_.png');i=Image.open('/tmp/navmock/_.png').copy();q.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())");return i
  go(d,'nfl','picks');go(l,'nba','picks');I=[]
  for q in(d,l):
    I.append(sheet_(q,"document.querySelector('#legs [data-pc] b').click()",1));I.append(sheet_(q,"document.getElementById('gs').click()",1))
    q.evaluate("__ev(\\"putm(cur().slice(0,3));draw()\\")");I.append(sheet_(q,"document.getElementById('mbo').click()",1));q.evaluate("scrollTo(0,900)");q.wait_for_timeout(200);I.append(sheet_(q,"1",1))
  sheet(I,O+'PP2_Sheets.png',4)
  sheet([go(d,'nba','record',y=900),go(l,'nfl','record',y=1700),go(d,'nfl','injuries',y=420),go(l,'nfl','trends',y=900)],O+'PP2_More.png',4)
  print('errors',d.er[:3],l.er[:3],d.evaluate("document.querySelector('header').getBoundingClientRect().height"))
""")
