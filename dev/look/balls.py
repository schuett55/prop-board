"""Sport equipment for the sports row, rendered from shapes and light. No logos, no photos. python balls.py"""
import numpy as np, io, base64, json
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as ND
N=840;OUT=140
ax=(np.arange(N)+.5)/N*2-1;X,Y=np.meshgrid(ax*1.06,-ax*1.06)
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def rotm(x=0,y=0,z=0):
  a,b,c=np.radians([x,y,z]);R=lambda i,t:np.array([[[1,0,0],[0,np.cos(t),-np.sin(t)],[0,np.sin(t),np.cos(t)]],[[np.cos(t),0,np.sin(t)],[0,1,0],[-np.sin(t),0,np.cos(t)]],[[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0,0,1]]][i]);return R(2,c)@R(1,b)@R(0,a)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rng=np.random.default_rng(7)
def fib(n):i=np.arange(n)+.5;p=np.arccos(1-2*i/n);t=np.pi*(1+5**.5)*i;return np.c_[np.cos(t)*np.sin(p),np.sin(t)*np.sin(p),np.cos(p)]
def cells(P,n,seed=3,j=.25):
  C=nz(fib(n)+np.random.default_rng(seed).normal(0,j/np.sqrt(n),(n,3)));d,_=cKDTree(C).query(P.reshape(-1,3),k=2);return d.reshape(P.shape[:-1]+(2,))
L1=nz(np.array([-.52,.68,.62]));L2=nz(np.array([.95,.05,-.18]));L3=nz(np.array([.1,-.9,.35]))
def shade(nrm,alb,mask,rough=.4,spec=.5,cav=None,rim=.55,amb=.30):
  """alb linear 0..1. key from the upper left, cool edge light from the right, soft floor bounce"""
  V=np.array([0,0,1.]);rough=np.broadcast_to(rough,mask.shape);spec=np.broadcast_to(spec,mask.shape)
  def g(L):H=nz(L+V);nh=np.clip(nrm@H,0,1);a=rough**2;D=a*a/(np.pi*((nh*nh)*(a*a-1)+1)**2);return np.clip(D*.25,0,6)*np.clip(nrm@L,0,1)
  nv=np.clip(nrm[...,2],0,1);wrap=lambda L,w:np.clip((nrm@L+w)/(1+w),0,1)
  sky=amb*(.62+.38*nrm[...,1]);d=1.18*wrap(L1,.18)+.30*wrap(L3,.3)+sky;c=alb*d[...,None]
  fr=.04+.96*(1-nv)**5;s=spec*(g(L1)*1.25)+spec*.10*fr*3
  c=c+s[...,None]*np.array([1,.97,.92])+(rim*np.clip(nrm@L2,0,1)**2.2*(1-nv)**1.3)[...,None]*np.array([.62,.78,1.])*(.35+.65*np.sqrt(alb.mean(-1,keepdims=True)))
  c=c*(.60+.40*ss(0,.42,nv))[...,None]
  if cav is not None:c=c*cav[...,None]
  c=c*1.02;c=c/(1+.16*c**2);im=np.clip(c,0,1)**(1/2.2);return np.dstack([im,mask.astype(float)])
def bump(P,nrm,h,k):
  """tilt the normals by a height picture"""
  gy,gx=np.gradient(h);px=2.12/N;t=np.dstack([gx/px,-gy/px,np.zeros_like(h)]);t-= (t*nrm).sum(-1,keepdims=True)*nrm;return nz(nrm-k*t*np.maximum(nrm[...,2:3],.25))
lin=lambda h:(np.array([int(h[i:i+2],16) for i in(1,3,5)])/255.)**2.2
def sphere(R=.955):
  m=X*X+Y*Y<R*R;z=np.sqrt(np.maximum(R*R-X*X-Y*Y,0));P=np.dstack([X,Y,z])/R
  # keep points defined just outside the edge, so bumps do not tear there
  return m,nz(P)
def seamcurve(A=.44,n=4000):
  t=np.linspace(0,4*np.pi,n,endpoint=False);ph=np.pi/2-(np.pi/2-A)*np.cos(t);th=t/2+A*np.sin(2*t);return np.c_[np.sin(ph)*np.cos(th),np.sin(ph)*np.sin(th),np.cos(ph)]
def grain(P,n,seed=1):d=cells(P,n,seed);return ss(.0,.9,(d[...,1]-d[...,0])/(d[...,1]+1e-6)*2.2)
def noise(s,seed=0):return ND.gaussian_filter(np.random.default_rng(seed).normal(size=(N,N)),s)*s*3.5
def basketball(R,a,b=None,seam='#140b06'):
  m,P=sphere();Q=P@R;peb=grain(P,5200,2)
  q=np.abs(np.stack([Q[...,0],Q[...,1],np.abs(Q[...,0]*.0+Q[...,2])*0+9],-1))
  d=np.minimum(np.abs(Q[...,0]),np.abs(Q[...,1]))
  # the two side curves: circles around the left and right ends, pulled toward the middle
  e=np.abs(np.hypot(Q[...,1],Q[...,2]*1.0)-.74);d=np.minimum(d,np.where(np.abs(Q[...,0])>.2,e*1.15,9))
  s=ss(.024,.038,d);h=peb*.0075*s+.03*ss(.012,.062,d);n=bump(P,P,h,1.0)
  A=lin(a)[None,None]*np.ones(P.shape)
  if b:
    alt=((Q[...,0]>0)^(Q[...,1]>0)^(np.hypot(Q[...,1],Q[...,2])<.74));A=np.where(alt[...,None],lin(b),A)
  A=A*(.80+.24*peb)[...,None]*(1+.05*noise(18,4))[...,None];A=A*s[...,None]+lin(seam)*(1-s)[...,None]
  return shade(n,A,m,.47,.42,.55+.45*ss(.0,.085,d))
def baseball():
  m,P=sphere();R=rotm(8,-38,24);Q=P@R;C=seamcurve(.44);T=cKDTree(C);d,i=T.query(Q.reshape(-1,3));d=d.reshape(N,N);i=i.reshape(N,N);tg=nz(np.roll(C,-1,0)-C);sd=np.cross(C,tg);u=((Q-C[i])*sd[i]).sum(-1);al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];S=al[i]+((Q-C[i])*tg[i]).sum(-1);K=54;f=(S/al[-1]*2*K*1.0-np.abs(u)*5.2)%1
  st=(1-ss(.13,.24,np.abs(f-.5)))*ss(.008,.02,np.abs(u))*(1-ss(.115,.135,np.abs(u)));seam=1-ss(.006,.016,np.abs(u))
  le=noise(3,1)*.0012+noise(1.3,2)*.0006;h=le+.020*st+.010*(1-ss(.02,.16,np.abs(u)))-.012*seam;n=bump(P,P,h,1)
  A=lin('#f3efe4')*np.ones(P.shape)*(1+.03*noise(14,3))[...,None];A=A*(1-seam*.55)[...,None];A=A*(1-st)[...,None]+lin('#c9141c')*st[...,None];sh=1-.28*(1-ss(.0,.05,np.abs(np.abs(f-.5)-.27)))*(1-ss(.11,.14,np.abs(u)))*(1-st)
  return shade(n,A,m,.5,.32,sh)
def tennis():
  m,P=sphere();R=rotm(-14,34,-28);Q=P@R;C=seamcurve(.42);d,_=cKDTree(C).query(Q.reshape(-1,3));d=d.reshape(N,N);li=1-ss(.044,.058,d);fz=noise(1.6,5)*.55+noise(4,6)*.3
  h=fz*.0045*(1-li)+.016*ss(.045,.075,d);n=bump(P,P,h,1);A=lin('#cfe022')*np.ones(P.shape)*(1+.16*fz*(1-li))[...,None];A=A*(1-li)[...,None]+lin('#f4f5ea')*li[...,None]
  return shade(n,A,m,.85,.10,1-.25*(1-ss(.0,.03,np.abs(d-.06))),rim=.75)
def golf():
  m,P=sphere();R=rotm(20,15,10);C=fib(152)@R.T;d,_=cKDTree(C).query(P.reshape(-1,3),k=1);d=d.reshape(N,N);r=.139;dim=np.clip(1-(d/r)**2,0,1);h=-.062*dim*ss(0,.25,dim+.0);h=ND.gaussian_filter(h,1.6);n=bump(P,P,h,1)
  A=lin('#fbfbf7')*np.ones(P.shape);return shade(n,A,m,.24,.75,1-.20*dim**1.2,rim=.5,amb=.34)
def soccer():
  m,P=sphere();R=rotm(24,-20,9);p=(1+5**.5)/2;V=nz(np.array([[0,a,b*p] for a in(-1,1) for b in(-1,1)]+[[a,b*p,0] for a in(-1,1) for b in(-1,1)]+[[b*p,0,a] for a in(-1,1) for b in(-1,1)],float));F=[]
  for i in range(12):
    for j in range(i):
      for k in range(j):
        if min(V[i]@V[j],V[j]@V[k],V[i]@V[k])>.4:F.append(nz(V[i]+V[j]+V[k]))
  F=np.array(F);Q=P@R;a=np.arccos(np.clip(Q@V.T,-1,1))*1.155;b=np.arccos(np.clip(Q@F.T,-1,1));D=np.sort(np.concatenate([a,b],-1),-1);pen=a.min(-1)<b.min(-1);e=D[...,1]-D[...,0];s=ss(.008,.030,e);h=.022*ss(.0,.10,e)+noise(1.5,8)*.0006;n=bump(P,P,h,1)
  A=np.where(pen[...,None],lin('#16191c'),lin('#f4f5f3'));A=A*s[...,None]+lin('#3a4044')*(1-s)[...,None];return shade(n,A,m,.33,.55,.66+.34*ss(0,.07,e))
def football(stripe=False,col='#84401f'):
  th=np.radians(33);c,s=np.cos(th),np.sin(th);x=c*X+s*Y;y=-s*X+c*Y;L=1.02;B=.60;u=np.clip(np.abs(x)/L,0,1);r=B*np.sqrt(np.clip(1-u**2,0,1))*(1-.17*u**2.2);r=B*np.clip(1-u**1.95,0,1)**.74
  m=(np.abs(x)<L)&(np.abs(y)<r);zz=np.sqrt(np.maximum(r*r-y*y,0));ro=ND.gaussian_filter1d(r,2,axis=1);g=-B*.74*np.clip(1-u**1.95,1e-4,1)**(-.26)*1.95*u**.95/L*np.sign(x)
  rr=np.maximum(r,.02);n=nz(np.dstack([-g,y/rr,zz/rr]));ph=np.arctan2(y/rr,np.maximum(zz/rr,1e-4))-np.radians(17);a=ph*r  # distance round the ball from the seam that carries the laces
  T=np.dstack([np.cos(ph)*.6,np.sin(ph)*.6,x*1.0]);pt=np.dstack([x*9,a*9,0*x]);
  jit=np.random.default_rng(5);gx=np.stack(np.meshgrid(np.arange(-1.1,1.1,.030),np.arange(-1.1,1.1,.026)),-1);gx[1::2,:,0]+=.015;gx=(gx+jit.normal(0,.0035,gx.shape)).reshape(-1,2);d,_=cKDTree(gx).query(np.dstack([x,a]).reshape(-1,2),k=2);d=d.reshape(N,N,2);peb=ss(0,.9,(d[...,1]-d[...,0])/(d[...,1])*2.4)
  seam=1-ss(.006,.016,np.abs(a));seam2=1-ss(.006,.016,np.abs(np.abs(ph)-np.pi/2)*r);inl=(np.abs(x)<.36)
  cr=np.zeros_like(x);w=.27
  for k in np.linspace(-.30,.30,8):dx=np.abs(x-k-a*.10);cr=np.maximum(cr,np.sqrt(np.clip(1-(dx/.026)**2,0,1))*(np.abs(a)<w*.5))
  for yy in(-.032,.032):dy=np.abs(a-yy);cr=np.maximum(cr,np.sqrt(np.clip(1-(dy/.022)**2,0,1))*(np.abs(x)<.345)*.85)
  w_=np.zeros_like(x)
  if stripe:
    for k in(-.60,.60):w_=np.maximum(w_,1-ss(.058,.066,np.abs(x-k)))
    w_*=(ph>-2.2)
  lac=ss(.05,.35,cr);h=.0075*peb*(1-lac)*(1-.75*w_)+.042*cr+.02*ss(.0,.045,np.abs(a))*(1-lac)-.0*seam;n3=np.dstack([n[...,0]*c-n[...,1]*s,n[...,0]*s+n[...,1]*c,n[...,2]]);n3=np.where(m[...,None],n3,np.array([0,0,1.]));idx=ND.distance_transform_edt(~m,return_distances=False,return_indices=True);n3=n3[idx[0],idx[1]];h=h[idx[0],idx[1]];nn=bump(None,n3,h,1)
  A=lin(col)*np.ones(n.shape)*(.74+.32*peb)[...,None]*(1+.07*noise(16,9))[...,None];A=A*(1-.8*seam*(~inl|True))[...,None]*(1-.6*seam2)[...,None];A=A*(1-w_)[...,None]+lin('#f1eee6')*w_[...,None];A=A*(1-lac)[...,None]+lin('#fbf8f0')*lac[...,None]
  occ=1-.5*np.clip(ND.gaussian_filter(lac,9)*2.0,0,1)*(1-lac);return shade(nn,A,m,.42,.50,occ,rim=.6)
def march(sdf,steps=90):
  P=np.dstack([X,Y,np.full_like(X,1.9)]);alive=np.ones_like(X,bool);hit=np.zeros_like(alive)
  for _ in range(steps):
    d=np.full(X.shape,9.);ix=np.where(alive&~hit);
    if len(ix[0])==0:break
    v=sdf(P[ix]);P[ix[0],ix[1],2]-=v*.8;hit[ix]|=v<.0012;alive[ix]&=P[ix[0],ix[1],2]>-1.9
  m=hit;e=.0022;pt=P[m];n=np.stack([sdf(pt+np.eye(3)[k]*e)-sdf(pt-np.eye(3)[k]*e) for k in range(3)],-1);nr=np.zeros(P.shape);nr[...,2]=1;nr[m]=nz(n);idx=ND.distance_transform_edt(~m,return_distances=False,return_indices=True);return m,P,nr[idx[0],idx[1]]
def puck():
  R=rotm(-61,0,0)
  def sdf(p):q=p@R;d=np.stack([np.hypot(q[...,0],q[...,1])-.90,np.abs(q[...,2])-.27],-1);return np.minimum(d.max(-1),0)+np.linalg.norm(np.maximum(d,0),axis=-1)-.055
  m,P,n=march(sdf);Q=P@R;r=np.hypot(Q[...,0],Q[...,1]);a=np.arctan2(Q[...,1],Q[...,0]);side=ss(.90,.935,r);top=1-side;zc=np.abs(Q[...,2]);kn=(np.abs(np.sin(a*46+Q[...,2]*58))*np.abs(np.sin(a*46-Q[...,2]*58)));band=1-ss(.19,.215,zc)
  h=.014*kn*side*band+top*(.010*ss(.74,.77,r)-.010*ss(.80,.83,r))+top*noise(1.4,3)*.0012;n=bump(P,n,np.where(m,h,0),1);A=lin('#24272b')*np.ones(P.shape)*(1-.28*side)[...,None];A=A*(.8+.35*kn*side*band+.2*top)[...,None];return shade(n,A,m,.36,1.15,1-.35*(1-ss(0,.03,np.abs(r-.755)))*top,rim=2.1,amb=.5)
def glove():
  smin=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1))
  def el(p,c,r,R=None):q=p-np.array(c);q=q@R if R is not None else q;r=np.array(r);k0=np.linalg.norm(q/r,axis=-1);k1=np.linalg.norm(q/(r*r),axis=-1);return k0*(k0-1)/np.maximum(k1,1e-6)
  def cap(p,a,b,r):a,b=np.array(a),np.array(b);h=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-a-h[...,None]*(b-a),axis=-1)-r
  G=rotm(0,-16,-16)
  def parts(p):
    q=p@G;f=smin(el(q,(.05,.30,0),(.60,.52,.46)),el(q,(.0,-.05,0),(.50,.46,.40)),.25);f=smin(f,el(q,(.24,.42,.1),(.44,.40,.42)),.15);t=smin(cap(q,(-.50,-.12,.20),(-.44,.24,.36),.170),el(q,(-.32,-.22,.18),(.28,.24,.22)),.14);d=np.stack([np.hypot(q[...,0]/1.0,q[...,2]*1.12)-.37,np.abs(q[...,1]+.66)-.205],-1);cu=np.minimum(d.max(-1),0)+np.linalg.norm(np.maximum(d,0),axis=-1)-.05;return f,t,cu,q
  def sdf(p):f,t,cu,_=parts(p);return np.minimum(smin(f,t,.035),smin(cu,f,.03))
  m,P,n=march(sdf,110);f,t,cu,q=parts(P);ic=(cu<np.minimum(f,t));dtf=np.abs(f-t);sm=(1-ss(.0,.03,dtf))*(~ic);pipe=1-ss(.012,.02,np.abs(q[...,1]+.44));le=noise(2.2,4)*.00045+noise(9,5)*.0016;stc=(1-ss(.008,.014,np.abs(q[...,1]+.50)))*(np.sin(np.arctan2(q[...,2],q[...,0])*40)>-.2);sem=(1-ss(.006,.014,np.abs(q[...,0]-.10-.10*q[...,1])))*(q[...,1]>-.35)*(~ic)
  h=le-.02*sem;n=bump(P,n,np.where(m,h,0),1);A=np.where(ic[...,None],lin('#1b1d21'),lin('#c8171c'));A=A*(1-.45*sem)[...,None];lab=ic&(np.abs(q[...,1]+.70)<.085);A=np.where(lab[...,None],lin('#eceae4'),A);A=A*(1-stc*.0)[...,None];return shade(n,A,m,.30,.75,1-.45*sm,rim=.8)
def small(a,px=OUT):
  im=a.copy();im[...,:3]*=im[...,3:];im=Image.fromarray((np.clip(im,0,1)*255).round().astype('uint8'),'RGBA')
  k=N//px;b=np.asarray(im).astype(float).reshape(px,k,px,k,4).mean((1,3))/255;al=np.maximum(b[...,3:],1e-4);b[...,:3]=np.clip(b[...,:3]/al,0,1);return Image.fromarray((b*255).round().astype('uint8'),'RGBA')
if __name__=='__main__':
  A=dict(nfl=football(),cfb=football(True,'#9a4a24'),nba=basketball(rotm(16,-24,-14),'#d9651d'),cbb=basketball(rotm(-20,30,24),'#b9501a'),wnba=basketball(rotm(16,-24,-14),'#e0691c','#efe3cd'),mlb=baseball(),nhl=puck(),pga=golf(),soc=soccer(),ten=tennis(),mma=glove());I={k:small(v) for k,v in A.items()}
  al=Image.new('RGBA',(OUT*3,OUT*3));S=OUT*3
  for k,z,x,y in(('nfl',.60,.20,-.01),('soc',.535,-.01,.455),('nba',.535,.475,.455)):
    im=small(A[k],420).resize((int(S*z),)*2,1);sh=Image.new('RGBA',im.size,(0,0,0,0));sh.putalpha(im.getchannel('A').point(lambda v:int(v*.55)));from PIL import ImageFilter as IF
    big=Image.new('RGBA',(S,S));big.paste(sh,(int(S*x),int(S*y)+8));al=Image.alpha_composite(al,big.filter(IF.GaussianBlur(7)));big=Image.new('RGBA',(S,S));big.paste(im,(int(S*x),int(S*y)));al=Image.alpha_composite(al,big)
  I['both']=al.resize((OUT,OUT),1);O={};t=0
  for k,i in I.items():b=io.BytesIO();i.save(b,'WEBP',quality=80,method=6,alpha_quality=90);t+=len(b.getvalue());O[k]='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
  json.dump(O,open('balls.json','w'));print('KB',t/1024)
  K=['both','nfl','nba','mlb','nhl','pga','cfb','cbb','soc','mma','ten','wnba'];W=Image.new('RGB',(6*260,2*330),'#0d120f')
  for i,k in enumerate(K):
    im=al.resize((240,240),1) if k=='both' else small(A[k],280).resize((240,240),1);x,y=(i%6)*260+10,(i//6)*330+8;W.paste(im,(x,y),im);s=I[k].resize((60,60),1);W.paste(s,(x+90,y+250),s)
  W.save('sheet.png')
