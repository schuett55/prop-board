"""Bakes each sport's header picture from its drawing, so a phone never has to work it out."""
import json,base64,io;from playwright.sync_api import sync_playwright;from PIL import Image,ImageEnhance
import subprocess;subprocess.run(['python3','/tmp/navmock/pp2.py'],check=True);O={}
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/real/chrome-linux64/chrome',args=['--no-sandbox']);q=b.new_page(viewport=dict(width=800,height=420),device_scale_factor=1.5);q.goto('file:///home/claude/out/pp2/index.html')
  for k in q.evaluate('Object.keys(__TH)'):
    u=q.evaluate(f"__tex(...__TH['{k}'])");q.evaluate("u=>{document.body.innerHTML='';document.body.className='';document.body.style.cssText='margin:0;padding:0;height:420px;background:'+u+' center/800px 420px no-repeat'}",u);q.wait_for_timeout(400);im=ImageEnhance.Brightness(ImageEnhance.Color(Image.open(io.BytesIO(q.screenshot())).convert('RGB').resize((1000,525))).enhance(1.55)).enhance(1.02 if k in('nba','wnba','cbb') else .9);f=io.BytesIO();im.save(f,'WEBP',quality=46,method=6);O[k]=base64.b64encode(f.getvalue()).decode();im.save(f'/tmp/navmock/tex_{k}.png');q.goto('file:///home/claude/out/pp2/index.html')
json.dump(O,open('/tmp/navmock/tex.json','w'));print({k:len(v)//1024 for k,v in O.items()})
import random;random.seed(5);im=Image.new('RGBA',(90,90));im.putdata([(c,c,c,random.randint(0,13)) for c in(random.choice((0,255)) for _ in range(8100))]);f=io.BytesIO();im.save(f,'WEBP',quality=40,alpha_quality=40,method=6);open('/tmp/navmock/grain.txt','w').write(base64.b64encode(f.getvalue()).decode());print('grain',len(f.getvalue()))
W=[Image.open(f'/tmp/navmock/tex_{k}.png').resize((400,210)) for k in O];s=Image.new('RGB',(1240,4*220),'#333')
for i,x in enumerate(W):s.paste(x,((i%3)*415,(i//3)*220))
s.save('/tmp/navmock/texs.png')
