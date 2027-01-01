src=open('/tmp/navmock/shot.py').read().split("  for w,h,dark in(")[0].replace("import sys,json;","import sys,json;from PIL import Image,ImageDraw,ImageFont;")
exec(src+"""
  O='/home/claude/out/PP2_';FT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
  def one(q,sp,v,pg='slip',both=0,cap=3000):
    q.evaluate(f"__ev(\\"S.won=['nfl','nba'].flatMap(sp=>DATA[sp].rec.slips.filter(x=>x.res=='won').map(x=>[sp,x.d,x.z,x.legs.length].join('|')));S.card=[];S.sp='{sp}';S.v='{v}';S.pg='{pg}';S.both={'true' if both else 'false'};draw(1)\\")");q.evaluate('scrollTo(0,0)');q.wait_for_timeout(1300 if pg=='pd' else 350);h=q.evaluate("document.querySelector('main').getBoundingClientRect().bottom+100");h=int(min(h,cap));q.set_viewport_size(dict(width=393,height=h));q.wait_for_timeout(250);q.screenshot(path='/tmp/navmock/_.png');q.set_viewport_size(dict(width=393,height=852));return Image.open('/tmp/navmock/_.png').convert('RGB').copy()
  def sheet(I,f):
    w=I[0][1].size[0];H=max(i.size[1] for _,i in I)+70;o=Image.new('RGB',(len(I)*(w+30)-30,H),'#6d726f');d=ImageDraw.Draw(o)
    for k,(t,i) in enumerate(I):o.paste(i,(k*(w+30),70));d.text((k*(w+30)+8,16),t,font=FT,fill='white')
    o.save(O+f+'.png');print(f,o.size)
  for dark,nm in((1,'dark'),(0,'light')):
    q=opn(393,852,dark,(59,34))
    sheet([('NFL main slip',one(q,'nfl','picks')),('NBA main slip',one(q,'nba','picks')),('Review slip',(q.evaluate('c=>window.__ev(c)','RV=true'),one(q,'nfl','picks'),q.evaluate('c=>window.__ev(c)','RV=false'))[1]),('All Sports',one(q,'nfl','picks',both=1)),('Live now, All',one(q,'nba','live',both=1))],'1_Picks_'+nm)
    sheet([('NFL Prop of the day',one(q,'nfl','picks','pd')),('NBA Prop of the day',one(q,'nba','picks','pd')),('Both',one(q,'nfl','picks','pd',both=1)),('Game script',one(q,'nba','picks','gy'))],'2_Prop_of_the_day_'+nm)
    a,z=('nfl','nba') if dark else('nba','nfl')
    sheet([('Injuries',one(q,a,'injuries',cap=2400)),('Trends',one(q,z,'trends',cap=2400)),('Lines',one(q,a,'lines',cap=2400)),('Games',one(q,z,'early',cap=2400)),('Record',one(q,a,'record',cap=2400))],'3_Other_pages_'+nm)
    print(nm,q.er)
  q=opn(393,852,1,(59,34));I=[]
  for x in(0,250,9999):
    q.evaluate(f"document.getElementById('sp').scrollLeft={x}");q.wait_for_timeout(200);q.screenshot(path='/tmp/navmock/_.png',clip=dict(x=0,y=0,width=393,height=262));I.append((['Sports row, start','Slid over','The end'][len(I)],Image.open('/tmp/navmock/_.png').convert('RGB').copy()))
  sheet(I,'4_Sports_row')
  q.evaluate("document.getElementById('sp').scrollLeft=0");J=[]
  for nm,js in(('Pays enough','0'),('Pays too little','S.own[ok()]=DATA.nfl.rows.filter(d=>!d.tm).slice(0,3).map(d=>[d.id,`o`]);DATA.nfl.rows.filter(d=>!d.tm).slice(0,3).forEach(d=>d.om=.84);draw(1)')):
    q.evaluate('c=>window.__ev(c)',"S.sp='nfl';S.v='picks';S.pg='slip';draw(1);"+js);q.wait_for_timeout(200);q.locator('#slip .big').screenshot(path='/tmp/navmock/_.png');J.append((nm,Image.open('/tmp/navmock/_.png').convert('RGB').copy()))
  sheet(J,'4b_Payout_box')
""")
