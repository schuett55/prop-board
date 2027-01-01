src=open('/tmp/navmock/shot.py').read().split("  for w,h,dark in(")[0].replace("import sys,json;","import sys,json,io,base64;from PIL import Image,ImageDraw,ImageFont;")
exec(src+"""
  q=opn(393,852,1);FT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24);F2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
  def pic(ch,m,sp,t,team):
    u=q.evaluate("a=>window.__ev(`(()=>{const c=document.createElement('canvas');c.width=420;c.height=430;const f=FAM.find(x=>x[0]=='${a[0]}');athlete(c,{k:'${a[2]}',m:'${a[1]}',n:'7',s:2.05,x:.42,...kit('${a[2]}','${a[4]}'),ch:f[0],sk:f[2]})(0);const g=athlete(c,{k:'${a[2]}',m:'${a[1]}',n:'7',s:2.05,x:.42,...kit('${a[2]}','${a[4]}'),ch:f[0],sk:f[2]});for(let z=0;z<=${a[3]};z+=.1)g(z);g(${a[3]});return c.toDataURL('image/png')})()`)",[ch,m,sp,t,team]);i=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA');b=Image.new('RGBA',i.size,'#0d1210');b.alpha_composite(i);return b.convert('RGB')
  C=[('uncle','Uncle Rick','About 5 days in 7','nfl','KC'),('deb','Aunt Deb','Takes turns','nba','LAL'),('gene','Grandpa Gene','Takes turns','nfl','DEN'),('dale','Cousin Dale','Takes turns','nba','BOS'),('randy','Coach Randy','Takes turns','nfl','SEA')]
  cols=[('chair','Lawn chair + beer',1.9),('rain','Makes it rain',.8),('dead','Face down, ball bouncing',.5)]
  o=Image.new('RGB',(5*440+20,3*475+110),'#1c2420');d=ImageDraw.Draw(o)
  for i,(c,n,w,sp,tm) in enumerate(C):
    d.text((20+i*440,14),n,font=FT,fill='white');d.text((20+i*440,48),w,font=F2,fill='#a4b1a8')
    for j,(m,l,t) in enumerate(cols):o.paste(pic(c,m,sp,t,tm),(20+i*440,84+j*475));d.text((28+i*440,92+j*475),l,font=F2,fill='#ffd21f')
  o.save('/home/claude/out/PP2_5_The_cast.png')
  M=[('throw','Football throw','nfl',1.15,'KC'),('catch','Catch','nfl',1.0,'DEN'),('run','Run','nfl',.35,'DET'),('kick','Kick','nfl',1.05,'SF'),('tackle','Tackle','nfl',1.0,'CHI'),('shoot','Jump shot','nba',1.05,'BOS'),('pass','Chest pass','nba',.85,'LAL'),('bench','Bench (drawn, never shown)','nfl',1,'SEA')]
  o=Image.new('RGB',(4*440+20,2*475+20),'#1c2420');d=ImageDraw.Draw(o)
  for i,(m,l,sp,t,tm) in enumerate(M):x,y=20+i%4*440,20+i//4*475;o.paste(pic(C[i%5][0],m,sp,t,tm),(x,y));d.text((x+8,y+8),l,font=F2,fill='#ffd21f')
  o.save('/home/claude/out/PP2_6_Their_moves.png');print('cast',q.er)
""")
