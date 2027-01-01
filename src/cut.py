import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as N
NM=[['rest','happy','pained','wait'],['torso','hips','upN','foN'],['upF','grip','foF','thN'],['thF','shN','shF','prop']]
def cut(ch):
  a=np.array(Image.open(f'/tmp/cast5/art/sheets/{ch}.png').convert('RGBA')).astype(float);A=a[...,3];A=np.clip((A-120)/110,0,1)
  solid=A>.95;L,n=N.label(A>.3,np.ones((3,3)));out={};sz=N.sum(A>.3,L,range(1,n+1))
  # colour of soft edge pixels comes from the nearest solid one
  idx=N.distance_transform_edt(~N.binary_erosion(solid,iterations=1),return_distances=False,return_indices=True)
  rgb=a[...,:3].copy();soft=~solid;rgb[soft]=a[...,:3][idx[0][soft],idx[1][soft]]
  for i in range(1,n+1):
    if sz[i-1]<1500:continue
    m=L==i;ys,xs=np.where(m);r=min(3,int(ys.mean()//313.5));c=min(3,int(xs.mean()//313.5));k=NM[r][c];m=N.binary_dilation(m,iterations=2)
    y0,y1,x0,x1=ys.min()-2,ys.max()+3,xs.min()-2,xs.max()+3;y0,x0=max(0,y0),max(0,x0)
    im=np.dstack([rgb,A*255*m])[y0:y1,x0:x1].astype('uint8')
    if k in out:print('two in one',ch,k,sz[i-1]);continue
    out[k]=Image.fromarray(im,'RGBA')
  return out
if __name__=='__main__':
  for ch in('deb','gene','dale','randy'):
    P=cut(ch);print(ch,len(P),{k:v.size for k,v in P.items()})
    W=Image.new('RGB',(1640,1640),(70,90,120));d=ImageDraw.Draw(W)
    for r in range(4):
      for c in range(4):
        k=NM[r][c];im=P[k];im2=im.resize((im.width*5//4,im.height*5//4));ox,oy=c*410+18,r*410+14;W.paste(im2,(ox,oy),im2)
        for v in range(0,301,50):
          if v<=im.width:d.line([(ox+v*1.25,oy),(ox+v*1.25,oy+im.height*1.25)],fill=(255,255,0) if v%100==0 else (150,150,60),width=1);d.text((ox+v*1.25,oy-11),str(v),fill='white')
          if v<=im.height:d.line([(ox,oy+v*1.25),(ox+im.width*1.25,oy+v*1.25)],fill=(0,255,255) if v%100==0 else (60,150,150),width=1);d.text((ox-18,oy+v*1.25),str(v),fill='white')
        d.text((ox+4,oy+im.height*1.25+2),k,fill='yellow')
    W.save(f'g_{ch}.png')
