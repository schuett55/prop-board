import re
b=open('build_rig.py').read()
for a,x in [("mkBody({id:'deb',","hnd:[[-150,-96],[172,-96]],fcp:[46,-112],seat:{n:'prop',a:0,z:.62,px:42,py:174},"),("mkBody({id:'gene',","hnd:[[-130,-60],[130,-60]],fcp:[62,-96],seat:{n:'prop',a:-.1,z:.95,px:60,py:220,calm:1},"),("mkBody({id:'dale',","hnd:[[-130,-60],[130,-60]],fcp:[60,-130],seat:{},"),("mkBody({id:'randy',","hnd:[[-190,-50],[196,-50]],fcp:[66,-130],seat:{n:'prop',a:.1,z:.95,px:196,py:340,calm:1},")]:
  assert b.count(a)==1;b=b.replace(a,a+x)
b=b.replace("fgrip:F('foF',...b.foF)","fgrip:F('grip',...b.grip)").replace("b.fw||470","b.fw||700")
g={};exec(compile(b,'b','exec'),g)
s=open('rig5.js').read()
def r(a,c,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,c)
# a hand can stick out past the plain length, so leave room for it
r("len=top+L1+(M[b].h-bp[1])+10","len=top+L1+(BD.two?Math.max(...[[0,0],[M[b].w,0],[0,M[b].h],[M[b].w,M[b].h]].map(k=>((k[0]-bp[0])*(bq[0]-bp[0])+(k[1]-bp[1])*(bq[1]-bp[1]))/L2)):M[b].h-bp[1])+10")
r("m=o.m,U=8.4,sit=m=='chair',lie=m=='dead',","m=BD.two?({rain:'win',dance:'win',dead:'loss',wait:'idle'}[o.m]||o.m):o.m,U=8.4,sit=m=='chair',lie=m=='dead',")
i=s.index(" const goal=t=>{if(P2[m])");s=s[:i]+open('acts.js').read()+s[i:]
r("const goal=t=>{if(P2[m])return P2[m](t);","const A2=TW&&/idle|win|loss/.test(m),goal=t=>{if(A2)return act2(t,FAKE).p;if(P2[m]){const g=P2[m](t);if(TW){g[2]+=m=='run'||sit?BD.stoop*.6:BD.stoop;if(sit&&BD.seat.calm){const q=Math.sin(t*1.3);g[3]=34+3*q;g[4]=112+4*q}}return g}")
r("g[2]+=(m=='tackle'?-9:m=='kick'?3:-5)*a+(m=='kick'?-6:5)*b;","g[2]+=(m=='tackle'?-9:m=='kick'?3:-5)*a+(m=='kick'?-6:5)*b;if(TW){const h=AFT(f);g[1]*=BD.amp;g[2]=BD.stoop+g[2]*BD.amp+h*({gene:16,deb:-5,dale:-4,randy:5}[ID])+(ID=='dale'?h*6*Math.sin(t*9):0);if(ID=='dale')g[1]-=3*h*Math.abs(Math.sin(t*9));return g}")
r("const root=t=>{if(WT[m])return track(WT[m],phase(t));","const root=t=>{if(A2)return act2(t,FAKE).root;if(WT[m])return track(WT[m],phase(t)).map(x=>x*BD.amp);")
r("+(lie?16*bonk:0);hv+=","+(lie?16*bonk:0)+(A2?act2(t,FAKE).head:TW&&TM[m]?AFT(phase(t))*({deb:9,gene:-8,dale:-9,randy:0}[ID]+(ID=='randy'?10*Math.sin(t*9):0)):0);hv+=")
i=s.index("  if(m=='throw'){const HT=");j=s.index("  if(wNh>0&&tN)N=");B=s[i:j].replace("on(","onB(");s=s[:i]+B+s[j:]
r("sN=on(...BD.shN)","KX=Math.abs(BD.shN[0])/172,KY=BD.shN[1]/-418,onB=(x,y)=>on(x*KX,y*KY),sN=on(...BD.shN)")
r("const cu=pulse(fz,.53,.62,.86,.96);if(cu>0)","const cu=TW?0:pulse(fz,.53,.62,.86,.96);if(cu>0)")
r("w=rot([10+5*k_,-176+30*k_],hd*D)","w=rot(TW?[BD.fcp[0]-30+5*k_,BD.fcp[1]+14*k_]:[10+5*k_,-176+30*k_],hd*D)")
r("  if(wNh>0&&tN)N=","  const A=A2?act2(t,{on,fc:(w=>[nk[0]+w[0],nk[1]+w[1]])(rot(BD.fcp,hd*D))}):null,aft=TW?AFT(fz):0;\n  if(A){if(A.N){gN=!!A.Ng;wNh=1;tN=A.N;sd=A.Ns}if(A.F){gF=!!A.Fg;farTop=!!A.top}}\n  if(wNh>0&&tN)N=")
r("  const AN=gN||sit?AGN:ARN","""  if(A&&A.F)Q=solve(gF?AFG:AFR,sF,A.F,ZA*.98,BE,A.Fs);
  if(aft>0){const mixF=(tg,sd2,w)=>{const K=solve(AFR,sF,tg,ZA*.98,BE,sd2);Q=path(AFR,sF,b1+norm(K.a1-b1)*w,b2+norm(K.a-b2)*w,ZA*.98,BE);gF=false},mixN=(tg,sd2,w)=>{const K=solve(ARN,sN,tg,ZA,BE,sd2);N=path(ARN,sN,N.a1+norm(K.a1-N.a1)*w,N.a+norm(K.a-N.a)*w,ZA,BE);gN=false};
   if(ID=='deb')mixF(on(...BD.hnd[1]),-1,aft);if(ID=='gene')mixF(on(36,-130),-1,aft);if(ID=='dale'){const s_=30*Math.sin(t*9);mixF(on(250+s_,-800),1,aft);mixN(on(-250+s_,-800),-1,aft)}if(ID=='randy')mixF(on(470+22*Math.sin(t*11),-450),1,aft)}
  const AN=gN||sit?AGN:ARN""")
r("if(!farTop)draw(AF,Q,ZA*.98);","const PR=(p,h)=>{const e=M[p.n];c.save();c.translate(...(p.at||h));c.rotate(p.a);c.scale(p.flip?-p.z:p.z,p.z);c.drawImage(IM[p.n],-p.px,-p.py,e.w,e.h);c.restore()},patty=(x,y,a)=>{c.save();c.translate(x,y);c.rotate(a);c.scale(1.35,1.35);c.fillStyle='#1d0d07';c.beginPath();c.ellipse(0,0,66,27,0,0,7);c.fill();c.fillStyle='#6d3a20';c.beginPath();c.ellipse(0,-3,59,20,0,0,7);c.fill();c.strokeStyle='#2c140a';c.lineWidth=8;for(const q of[-28,0,28]){c.beginPath();c.moveTo(q-9,11);c.lineTo(q+9,-17);c.stroke()}c.restore()},farArm=()=>{if(A&&A.pF)PR(A.pF,Q.hand);draw(AF,Q,ZA*.98)};if(!farTop)farArm();")
r("if(sit)prop('prop_koozie',[N.hand[0]+4,N.hand[1]-16],-(norm(a2)-104)*D*.85,1.05);draw(AN,N,ZA)};","if(sit&&!(TW&&BD.seat.n))prop('prop_koozie',[N.hand[0]+4,N.hand[1]-16],-(norm(a2)-104)*D*.85,1.05);if(sit&&TW&&BD.seat.n)PR({...BD.seat,a:BD.seat.a-(BD.seat.calm?0:(norm(a2)-104)*D*.7)},N.hand);if(A&&A.pN&&!A.pN.under){PR(A.pN,N.hand);if(A.burger||A.drop){const w=rot([150*.72,-320*.72],A.pN.a),tip=[N.hand[0]+w[0],N.hand[1]+w[1]];if(A.burger){const q=(A.burger.c-A.burger.t0)/A.burger.T;if(q<0||q>1)patty(tip[0],tip[1],.1);else patty(tip[0],tip[1]-4*q*(1-q)*430,q*Math.PI*4)}else if(t<A.drop.t0)patty(tip[0],tip[1],.1)}}draw(AN,N,ZA)};if(A&&A.pN&&A.pN.under)PR(A.pN,N.hand);")
r("if(farTop)draw(AF,Q,ZA*.98);","if(farTop)farArm();")
r("  if(m=='rain'){for(let i=0;i<5;i++)",r"""  if(A&&A.pour>0){const w=rot([-118,-150],A.pF.a),x=Q.hand[0]+w[0],y=Q.hand[1]+w[1],g=c.createLinearGradient(0,y,0,G);g.addColorStop(0,'#5a2f17');g.addColorStop(1,'#3a1c0c');c.strokeStyle=g;c.lineCap='round';c.lineWidth=34*A.pour;const e=Math.min(G-4,y+1500*cl((t-2.45)/.55));c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(x+10*Math.sin(t*17),(y+e)/2,x+3,e);c.stroke()}
  if(A&&ID=='deb'&&m=='loss'&&t>2.95){const w=cl((t-2.95)/1.6);c.fillStyle='#3a1c0c';c.beginPath();c.ellipse(Q.hand[0]+rot([-118,-150],A.pF.a)[0],G+6,30+150*w,7+13*w,0,0,7);c.fill()}
  if(A&&A.fly){const f=A.fly,y=f.from[1]+f.v[1]*f.d+.5*f.g*f.d*f.d,fl=G-(f.hit?112:88),T_=(-f.v[1]+Math.sqrt(f.v[1]*f.v[1]+2*f.g*(fl-f.from[1])))/f.g,d=Math.min(f.d,T_),yy=f.d<T_?y:fl-(f.hit?70:26)*Math.abs(Math.sin(Math.min(1,(f.d-T_)/.34)*Math.PI)),e=M[f.n];put(IM[f.n],e,[e.w/2,e.h/2],[f.from[0]+f.v[0]*d,yy],(f.d<T_?f.w*d:(f.hit?1.35:.12)+(f.w*T_-(f.hit?1.35:.12))*Math.exp(-14*(f.d-T_)))/D,f.z)}
  if(A&&A.drop&&t>=A.drop.t0){const d=t-A.drop.t0,y0=P[1]-430,T_=.62,y=d<T_?y0+(G-20-y0)*(d/T_)**2:G-20-(d<T_+.3?60*Math.sin((d-T_)/.3*Math.PI):0);patty(P[0]+330+30*Math.min(d,T_),y,d<T_?.1+d*5:0)}
  if(A&&A.blow>0){c.strokeStyle='#ffe14d';c.lineCap='round';c.lineWidth=13;c.globalAlpha=A.blow;const x=nk[0]+BD.fcp[0]+150,y=nk[1]+BD.fcp[1]+20,q=14*Math.sin(t*40);for(const[a,b]of[[-.7,0],[-.15,10],[.4,0]]){c.beginPath();c.moveTo(x+Math.cos(a)*(40+q),y+Math.sin(a)*(40+q));c.lineTo(x+Math.cos(a)*(120+q+b),y+Math.sin(a)*(120+q+b));c.stroke()}c.globalAlpha=1}
  if(m=='rain'){for(let i=0;i<5;i++)""")
r("mood=m=='rain'||m=='dance'?'celebrate':","mood=A?A.face:aft>.3?{deb:'wait',gene:'pained',dale:'celebrate',randy:'rest'}[ID]:m=='rain'||m=='dance'?'celebrate':")
r("  const AN=gN||sit?AGN:ARN","""  // no arm turns faster than an arm can: a sudden change of mind becomes a quick swing, and a held ball goes along
  const slow=(st,K,T,at,z,v_)=>{const d0=Math.max(-158,Math.min(158,norm(K.a-K.a1)));if(st.a1==null||dt_<=0||dt_>.2){st.a1=K.a1;st.d=d0;return K}const mx=v_*dt_,lm=x=>Math.max(-mx,Math.min(mx,x)),x=st.a1+lm(norm(K.a1-st.a1)),y=st.d+1.4*lm((d0-st.d)/1.4),same=Math.abs(norm(x-K.a1))<.01&&Math.abs(y-d0)<.01;st.a1=x;st.d=y;return same?K:path(T,[K.P[0][0]+Math.sin(K.a1*D)*T.top*z,K.P[0][1]+Math.cos(K.a1*D)*T.top*z],x,x+y,z,BE)};
  {const h=N.hand,K=slow(aN,N,gN||sit?AGN:ARN,sN,ZA,m=='throw'&&fz>.1&&fz<.5||m=='loss'&&ID=='randy'?1050:540);if(held&&bp&&K!==N)bp=[bp[0]+(K.hand[0]-h[0])*.8,bp[1]+(K.hand[1]-h[1])*.8];N=K;Q=slow(aF,Q,gF?AFG:AFR,sF,ZA*.98,540)}
  const AN=gN||sit?AGN:ARN""")
r("bt=-1,[BE,BN]=BD.bend","bt=-1,aN={},aF={},[BE,BN]=BD.bend")
r("const reset=t=>{q=null;","const reset=t=>{q=null;aN={};aF={};")
r("phase(t)).map(x=>x*BD.amp);","phase(t)).map(x=>x*BD.amp*(TW&&m=='throw'?.66:1));")
open('rig5.js','w').write(s);print(len(s))
