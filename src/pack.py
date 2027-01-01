import io,base64,json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as N
from cut import cut
def poly(size,P,v=255):
  m=Image.new('L',size,0);ImageDraw.Draw(m).polygon(P,fill=v);return np.array(m)>0
def arr(i):return np.array(i.convert('RGBA')).astype(float)
def img(a):return Image.fromarray(np.clip(a,0,255).astype('uint8'),'RGBA')
def line(a,P,w=4):
  m=Image.new('L',(a.shape[1]*4,a.shape[0]*4),0);ImageDraw.Draw(m).line([(x*4,y*4) for x,y in P],fill=255,width=int(w*4),joint='curve');m=np.array(m.resize((a.shape[1],a.shape[0]),1))/255.
  m=m*(a[...,3]>0) if False else m;k=m[...,None];a[...,:3]=a[...,:3]*(1-k)+np.array([18,12,12])*k;a[...,3]=np.maximum(a[...,3],m*255);return a
# shoes come off the shins: outline of the shoe, the last clean row of ankle, how far the ankle runs down inside the shoe
SHOE=dict(deb=dict(shN=([(0,186),(24,184),(28,200),(50,208),(56,192),(62,174),(90,170),(170,185),(170,275),(0,275)],171,206),shF=([(0,188),(18,188),(22,204),(46,212),(54,194),(58,180),(84,174),(167,190),(167,276),(0,276)],175,210)),
 gene=dict(shN=([(0,186),(22,184),(26,200),(44,206),(42,192),(66,175),(100,178),(166,215),(166,272),(0,272)],172,204),shF=([(0,186),(16,184),(20,200),(40,204),(38,192),(58,175),(95,178),(160,212),(160,270),(0,270)],170,202)),
 dale=dict(shN=([(0,157),(20,158),(45,164),(70,154),(88,150),(104,165),(153,200),(153,277),(0,277)],150,178),shF=([(0,166),(40,170),(66,160),(82,156),(100,172),(173,205),(173,269),(0,269)],156,186)),
 randy=dict(shN=([(0,186),(28,185),(34,200),(58,204),(60,186),(72,171),(100,168),(186,205),(186,270),(0,270)],168,202),shF=([(0,190),(24,188),(30,202),(54,206),(58,190),(68,175),(98,171),(180,210),(180,268),(0,268)],172,204)))
# the baked-in sleeves: what sticks out past the body goes, what is left is painted over with shirt
SLV=dict(deb=dict(off=[[(0,40),(44,40),(38,62),(46,110),(58,152),(0,200)]],fill=[([(40,44),(62,30),(92,48),(100,90),(92,150),(50,152)],(88,40))],edge=[[(45,42),(39,62),(46,108),(56,152)]]),
 gene=dict(off=[[(0,60),(40,60),(34,90),(42,140),(50,186),(0,200)],[(242,60),(224,62),(222,110),(213,172),(242,190)]],fill=[([(30,62),(56,52),(92,64),(98,120),(84,192),(46,190)],(62,22)),([(206,80),(226,70),(224,170),(206,172)],(-62,20))],edge=[[(40,62),(34,90),(42,140),(50,186)],[(225,64),(222,110),(213,172)]]),
 randy=dict(off=[[(0,60),(36,76),(32,110),(42,150),(50,190),(0,220)],[(294,80),(282,84),(276,120),(268,162),(294,190)]],fill=[([(30,70),(70,40),(122,22),(126,42),(118,100),(104,184),(46,188)],(66,62)),([(256,90),(284,80),(278,150),(262,168)],(-30,60))],edge=[[(37,74),(32,110),(42,150),(51,190)],[(283,82),(277,120),(267,164)]]),dale=None)
HEM=dict(deb=dict(upN=[(0,130),(18,113),(60,112),(104,146),(130,146)],upF=[(0,148),(18,124),(60,122),(104,150),(142,150)]),gene=dict(upN=[(0,119),(40,132),(76,150),(106,150)],upF=[(0,122),(40,126),(82,142),(102,142)]),randy=dict(upN=[(0,119),(60,120),(124,158),(160,158)],upF=[(0,104),(60,106),(116,152),(143,152)]),dale={})
CAP=dict(gene=dict(upN=[63,22,30,20],upF=[72,19,25,18]))
def shirt(ch,k,a):  # the shirt goes gray, with a small map that says shirt (255), trim (128) or leave alone (0)
  H,W=a.shape[:2];r,g,b=a[...,0],a[...,1],a[...,2];lum=.3*r+.59*g+.11*b;yy,xx=np.mgrid[:H,:W]
  if k=='torso':
    zone=np.ones((H,W),bool)
    if ch=='gene':zone=yy<np.interp(np.arange(W),[0,50,130,215,242],[208,210,222,210,206])[None,:]
    if ch=='dale':zone=(g>=r-6)&(g>b+22)&(xx>120)&(xx<200)&(yy>55);zone=N.binary_opening(N.binary_closing(zone,iterations=4),iterations=2);zone=N.binary_fill_holes(zone)
    if ch=='deb':sk=(r-b>92)&(lum>110)&(yy<75)&(xx>90)&(xx<185);sk=N.binary_closing(N.binary_opening(sk),iterations=5);zone=~sk
    if ch=='randy':w=(lum>82)&(r>b+14)&~((g>r-14)&(b<g-60))&(xx>145)&(xx<232)&(yy>45);wh=(lum>120)&(xx>190)&(xx<232)&(yy>140)&(yy<196);w=N.binary_dilation(N.binary_closing(w|wh,iterations=2),iterations=1);zone=~w
  else:
    P=HEM[ch][k];zone=yy<np.interp(np.arange(W),[p[0] for p in P],[p[1] for p in P])[None,:]
  if ch=='deb' or ch=='gene':tr=(r-b<(100 if ch=='deb' else 105))&(lum>165)
  elif ch=='randy':tr=(g>r-16)&(b<g-55)&(lum>120)
  else:tr=np.zeros((H,W),bool)
  tr=N.binary_closing(N.binary_opening(tr&zone),iterations=2)&zone;A=zone&~tr;op=a[...,3]>200
  med=np.median(lum[A&op&(lum>(30 if ch=='randy' else 60))]);mt=np.median(lum[tr&op]) if tr.sum()>50 else 200
  gr=lum.copy();q=lum/med;gr[A]=np.clip(176*q**(.8 if ch=='randy' else 1),0,255)[A];gr[tr]=np.clip(lum*200/mt,0,255)[tr]
  for c in range(3):a[...,c]=np.where(zone,gr,a[...,c])
  m=np.zeros((H,W),'uint8');m[A]=255;m[tr]=128;return a,m
def texture(a,P,off):
  m=poly((a.shape[1],a.shape[0]),P);f=N.gaussian_filter(m.astype(float),2);H,W=m.shape;yy,xx=np.mgrid[:H,:W];sy=np.clip(yy+off[1],0,H-1);sx=np.clip(xx+off[0],0,W-1);src=a[sy,sx].copy()
  # flat cloth: keep the grain of the source, drop its folds
  s=src[...,:3];low=np.dstack([N.gaussian_filter(s[...,c],5) for c in range(3)]);ref=np.median(s[m&(a[...,3]>200)],0);flat=np.clip(ref+(s-low)*.9,0,255);f=(f*(a[...,3]>0))[...,None];a[...,:3]=a[...,:3]*(1-f)+flat*f;return a
def make(ch):
  P=cut(ch);O={}
  for k,i in P.items():
    a=arr(i)
    if k in('shN','shF'):
      pl,row,end=SHOE[ch][k];m=poly(i.size,pl);ms=N.gaussian_filter(m.astype(float),.6);s=a.copy();s[...,3]*=ms;s=line(s,pl[1:-3],3.2) if False else s;O['shoe'+k[2]]=img(s)
      a[row+1:end+1]=a[row][None];a=a[:end+1];a[...,3][-8:]*=np.linspace(1,0,8)[:,None];O[k]=img(a);continue
    if k=='torso' and SLV[ch]:
      for pl,off in SLV[ch]['fill']:a=texture(a,pl,off)
      for pl in SLV[ch]['off']:a[...,3]*=1-N.gaussian_filter(poly(i.size,pl).astype(float),.6)
      for e in SLV[ch]['edge']:a=line(a,e,4.2)
    if k in('upN','upF') and ch in CAP:
      x,y,rx,ry=CAP[ch][k];yy,xx=np.mgrid[:a.shape[0],:a.shape[1]];m=((xx-x)/(rx+3))**2+((yy-y)/(ry+3))**2<1;m&=N.binary_erosion(a[...,3]>200,iterations=4);src=a[np.clip(yy+52,0,a.shape[0]-1),np.clip(xx-18,0,a.shape[1]-1)];f=N.gaussian_filter(m.astype(float),1.2)[...,None];a[...,:3]=a[...,:3]*(1-f)+src[...,:3]*f
    if k=='torso' or k in HEM[ch]:
      a,m=shirt(ch,k,a);O[k+'_m']=Image.fromarray(m)
    if k in('foN','foF','grip'):  # the old bit of upper arm drawn onto the forearm goes, and the elbow is left round
      (px,py),(hx,hy),R_=ELB[ch][k];L_=np.hypot(hx-px,hy-py);yy,xx=np.mgrid[:a.shape[0],:a.shape[1]];pr=((xx-px)*(hx-px)+(yy-py)*(hy-py))/L_;ds=np.hypot(xx-px,yy-py);a[...,3]*=np.clip(np.maximum((pr+2)/4,(R_-ds)/3),0,1);up=((xx-px)*(hy-py)-(yy-py)*(hx-px))/L_;a[...,3]*=np.where((pr<L_*.62)&(ds>R_*.9),np.clip((R_*.98-up)/3,0,1),1)
    if k in('thN','thF'):a[...,3]*=np.clip((np.arange(a.shape[0])-dict(deb=4,randy=38).get(ch,26))/(10 if ch=='deb' else 22),0,1)[:,None]
    if k=='hips':h=a.shape[0];a[...,3]*=np.clip((h-6-np.arange(h))/(h*.28),0,1)[:,None]
    if k in('rest','happy','pained','wait'):h=a.shape[0];a[...,3]*=np.clip((h-3-np.arange(h))/(14 if ch in('deb','dale') else 6),0,1)[:,None]
    O[k]=img(a)
  return O
ELB={'deb': {'foN': [[38, 40], [95, 172], 36], 'foF': [[40, 40], [98, 172], 36], 'grip': [[28, 88], [158, 45], 36]}, 'gene': {'foN': [[26, 98], [145, 150], 30], 'foF': [[40, 60], [118, 168], 30], 'grip': [[45, 80], [150, 160], 30]}, 'dale': {'foN': [[25, 100], [130, 182], 31], 'foF': [[24, 82], [155, 122], 31], 'grip': [[24, 88], [150, 130], 31]}, 'randy': {'foN': [[42, 70], [140, 160], 42], 'foF': [[40, 70], [140, 165], 42], 'grip': [[42, 75], [150, 165], 42]}}
GS=dict(deb=dict(h=.56,t=.62,a=.56,l=.52),gene=dict(h=.58,t=.62,a=.56,l=.56),dale=dict(h=.56,t=.6,a=.56,l=.56),randy=dict(h=.58,t=.62,a=.56,l=.52))
def enc(i,q):
  b=io.BytesIO();i.save(b,'WEBP',quality=q,method=6,alpha_quality=85);return b.getvalue()
if __name__=='__main__':
  A={}
  for ch in('deb','gene','dale','randy'):
    O=make(ch);R={};tot=0
    for k,i in O.items():
      g='h' if k in('rest','happy','pained','wait') else 't' if k.startswith(('torso','hips')) else 'l' if k[:2] in('th','sh') else 'a';z=GS[ch][g]
      if k.endswith('_m'):j=i.resize((max(1,round(i.width*.4)),max(1,round(i.height*.4))),0);b=io.BytesIO();j.save(b,'WEBP',lossless=True,quality=100,method=6);d=b.getvalue()
      else:
        # premultiplied shrink, so edges stay clean
        d=enc(i.resize((round(i.width*z),round(i.height*z)),1),72)
      tot+=len(d);R[k]=dict(u='data:image/webp;base64,'+base64.b64encode(d).decode(),w=i.width*2,h=i.height*2)
    A[ch]=R;print(ch,len(R),'KB',round(tot/1024));json.dump(R,open(ch+'.json','w'))
    W=Image.new('RGB',(1500,900),(70,120,140));x=y=10;rh=0
    for k,i in O.items():
      i=i.convert('RGBA') if i.mode!='L' else Image.merge('RGBA',[i,i,i,Image.new('L',i.size,255)])
      if x+i.width>1490:x=10;y+=rh+8;rh=0
      W.paste(i,(x,y),i);x+=i.width+10;rh=max(rh,i.height)
    W.save(f'p_{ch}.png')
