import json,sys
from playwright.sync_api import sync_playwright
ALIAS=dict(hips='hips_shorts',torso='torso_shirt',torso_m='torso_shirt_m',rest='head_rest',happy='head_celebrate',pained='head_pained',wait='head_wait',shoeN='shoe_near',shoeF='shoe_far')
R=json.load(open('/tmp/rig/art5.json'));ART={'rick':R}
for c in('deb','gene','dale','randy'):
  a={ALIAS.get(k,k):v for k,v in json.load(open(f'/tmp/cast/{c}.json')).items()}
  for k in('football','basketball','lawn_chair','cooler','pops_bucks'):a[k]=R[k]
  a['prop_koozie']=R['prop_koozie']
  ART[c]=a
def run(cells,out,cw=300,ch=280,cols=6,t_of=None):  # cells: (char, move, seconds)
  h=f"""<style>body{{margin:0;background:#101;color:#fff;font:12px sans-serif;display:grid;grid-template-columns:repeat({cols},{cw}px)}}</style>"""+''.join(f'<div>{c} {m} {t:.2f}<br><canvas width={cw} height={ch-16}></canvas></div>' for c,m,t in cells)+f"""<script>{open('/tmp/rig/pose.js').read()}
{open('/tmp/cast/rig5.js').read()}
const ART={json.dumps({k:ART[k] for k in {c for c,_,_ in cells}})},CL={json.dumps(cells)};(async()=>{{const I={{}};for(const k in ART){{I[k]={{}};await Promise.all(Object.entries(ART[k]).map(async([n,v])=>{{const i=I[k][n]=new Image;i.src=v.u;await i.decode()}}))}}
document.querySelectorAll('canvas').forEach((cv,i)=>{{const[c,m,T]=CL[i];const f=rick(cv,I[c],{{m,meta:ART[c],sp:m=='shoot'||m=='pass'?'nba':'nfl',a:'#0b2f6b',b:'#ffc72c',n:'7',body:CAST[c],x:m=='dead'||m=='chair'||m=='kick'?.36:.44}});for(let t=Math.max(0,T-2.2);t<=T+1e-6;t+=1/60)f(t)}});window.ok=1}})()</script>"""
  open('/tmp/cast/_s.html','w').write(h)
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/real/chrome-linux64/chrome',args=['--no-sandbox']);q=b.new_page(viewport=dict(width=cw*cols,height=600));er=[];q.on('pageerror',lambda e:er.append(str(e)));q.goto('file:///tmp/cast/_s.html')
    try:q.wait_for_function('window.ok',timeout=90000)
    except Exception as e:print('ERR',er[:3])
    q.screenshot(path=out,full_page=True);print('errors',er[:3]);b.close()
