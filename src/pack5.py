import glob,io,base64,json
from PIL import Image
K=.40;O={};tot=0;N='/tmp/hand/rick_cast_handoff/art_candidates/rick_'
new={'arm_near_forearm_open':'arm_near_forearm_open_watch','arm_near_forearm_grip':'arm_near_forearm_grip_watch','arm_far_forearm_grip':'arm_far_forearm_grip','head_strain':'head_strain','head_blink':'head_blink','hips_shorts':'hips_shorts_candidate'}
F={f.split('/')[-1][:-4].replace('rick_','').replace('shared_',''):f for f in glob.glob('/tmp/rickzip/pieces/*.png')+glob.glob('/tmp/rickzip/props/*.png')}
for k,v in new.items():F[k]=N+v+'.png'
for d in('folding_table','torso_skin','beer_can'):F.pop(d,None)
def skin(i,box):
  p=[c for c in i.crop(box).getdata() if c[3]>250];p.sort(key=sum);p=p[len(p)//3:];return [sum(c[n] for c in p)/len(p) for n in range(3)]
up=Image.open(F['arm_near_upper']).convert('RGBA');ref=skin(up,(70,230,130,290))
for n,f in sorted(F.items()):
  i=Image.open(f).convert('RGBA')
  if n in new and n.startswith('arm_'):
    s=skin(i,(50,40,110,110));g=[ref[k]/s[k] for k in range(3)];print(n,[round(x,3) for x in g]);r,gg,b,a=i.split();i=Image.merge('RGBA',[c.point(lambda v,m=m:min(255,int(v*m))) for c,m in zip((r,gg,b),g)]+[a])
  w,h=i.size;i=i.resize((round(w*K),round(h*K)),Image.LANCZOS);b=io.BytesIO();i.save(b,'WEBP',quality=72,method=6);tot+=len(b.getvalue());O[n]=dict(u='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode(),w=w,h=h)
print('KB',tot//1024,len(O));json.dump(O,open('art5.json','w'))
