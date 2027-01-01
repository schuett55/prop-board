s=open('/tmp/rig/rig4.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
r("// The cast rig, build 4.","// The cast rig, build 5: one rig, five bodies.")
i=s.index("function rick(cv,IM,o){const BD=o.body||RICK,")
bodies='''Object.assign(RICK,{tp:1,amp:1,sole:92,shP:[[76,54],[68,52]],toe:[208,115],bend:[84,74],wd:0});
// px = spots measured on ChatGPT's pieces, doubled here. sc = size of arm, leg, torso, head, hips. tp = pace, amp = how big he moves, stoop = resting lean
const mkBody=b=>{const P=p=>[p[0]*2,p[1]*2],A=(n,p,q,f0,f1)=>[n,P(p),P(q),f0*2,f1*2],F=(n,p,q)=>[n,P(p),P(q),b.fw||470],[sa,sl,st,sh,sp]=b.sc.map(x=>x/2),O=b.pv,R=p=>[(p[0]-O[0])*2,(p[1]-O[1])*2];return{...b,two:1,arms:{near:A('upN',...b.upN),open:F('foN',...b.foN),grip:F('grip',...b.grip),far:A('upF',...b.upF),fopen:F('foF',...b.foF),fgrip:F('foF',...b.foF)},legs:{near:A('thN',...b.thN),nshin:['shN',P(b.shN[0]),P(b.shN[1]),300],far:A('thF',...b.thF),fshin:['shF',P(b.shF[0]),P(b.shF[1]),300]},z:{arm:sa,leg:sl,torso:st,head:sh,shoe:sl,hips:sp},shN:R(b.sN),shF:R(b.sF),neck:R(b.nk),headPv:P(b.hd),torsoPv:P(O),num:[(b.num[0]-O[0])*2,(b.num[1]-O[1])*2,b.num[2]*2],shP:[P(b.shN[1]),P(b.shF[1])],sole:(b.sl-b.shN[1][1])*2,toe:P(b.to),hipPv:P(b.hp),bend:[70,64],collar:(b.collar||[]).map(c=>c.map(P))}};
const DEB=mkBody({id:'deb',tp:1.12,amp:.8,stoop:0,sc:[1.5,1.36,2.1,1.32,1.9],upN:[[68,42],[57,176],162,200],upF:[[75,44],[60,180],166,205],foN:[[38,40],[95,172]],foF:[[40,40],[98,172]],grip:[[28,88],[158,45]],thN:[[86,44],[90,243],226,268],thF:[[84,44],[66,242],226,266],shN:[[68,26],[50,192]],shF:[[60,26],[46,194]],hipN:[-76,18],hipF:[76,16],sN:[66,62],sF:[202,66],nk:[128,40],hd:[130,262],pv:[124,232],hp:[103,40],num:[150,170,86],sl:268,to:[160,225]}),
 GENE=mkBody({id:'gene',tp:1.2,amp:.86,stoop:8,sc:[1.5,1.62,1.74,1.3,1.74],upN:[[58,42],[30,166],156,186],upF:[[66,40],[36,178],168,200],foN:[[26,98],[145,150]],foF:[[40,60],[118,168]],grip:[[45,80],[150,160]],thN:[[76,52],[75,252],240,276],thF:[[76,50],[68,244],232,266],shN:[[68,28],[45,192]],shF:[[58,28],[38,190]],hipN:[-58,14],hipF:[58,12],sN:[60,84],sF:[204,88],nk:[150,44],hd:[118,226],pv:[136,256],hp:[98,46],num:[130,160,62],sl:264,to:[152,218],collar:[[[112,6],[128,30],[160,62],[150,95],[100,95],[90,30]],[[160,62],[178,58],[200,22],[230,45],[230,95],[150,95]]]}),
 DALE=mkBody({id:'dale',tp:.96,amp:1.15,stoop:-3,sc:[1.52,1.62,1.66,1.3,2.3],upN:[[56,44],[46,192],178,212],upF:[[60,46],[56,194],182,216],foN:[[25,100],[130,182]],foF:[[24,82],[155,122]],grip:[[24,88],[150,130]],thN:[[70,46],[78,248],236,270],thF:[[74,46],[52,238],228,260],shN:[[84,28],[46,184]],shF:[[64,28],[38,186]],hipN:[-62,12],hipF:[62,10],sN:[54,84],sF:[204,78],nk:[152,56],hd:[120,244],pv:[126,262],hp:[74,20],num:[158,170,44],sl:270,to:[146,222],collar:[[[100,5],[125,40],[135,60],[128,100],[80,100],[75,30]],[[180,50],[178,20],[200,45],[200,100],[175,100]]]}),
 RANDY=mkBody({id:'randy',tp:1.02,amp:.9,stoop:0,sc:[1.56,1.46,2.05,1.3,2.25],upN:[[86,46],[44,206],186,216],upF:[[78,46],[48,198],178,210],foN:[[42,70],[140,160]],foF:[[40,70],[140,165]],grip:[[42,75],[150,165]],thN:[[98,56],[78,243],232,266],thF:[[98,58],[72,243],232,266],shN:[[74,30],[54,194]],shF:[[66,30],[48,196]],hipN:[-84,12],hipF:[84,10],sN:[62,84],sF:[262,86],nk:[168,50],hd:[130,250],pv:[162,262],hp:[114,24],num:[120,190,66],sl:262,to:[176,222],collar:[[[112,12],[135,35],[170,50],[196,62],[196,110],[100,110],[95,30]],[[196,62],[208,50],[212,18],[245,40],[245,110],[196,110]]]});
const CAST={uncle:RICK,rick:RICK,deb:DEB,gene:GENE,dale:DALE,randy:RANDY};
'''
s=s[:i]+bodies+s[i:]
r("const{arms:BA,legs:BL,z:Z}=BD,",'''// shirts of the others: gray cloth with a small map of what is shirt (255) and what is trim (128)
 const dye=n=>{const e=M[n],i=IM[n],W=Math.round(e.w*.62*.5*1.1),h=Math.round(W*e.h/e.w),q=mkc(W,h),x=q.getContext('2d'),k=mkc(W,h),y=k.getContext('2d');x.drawImage(i,0,0,W,h);y.drawImage(IM[n+'_m'],0,0,W,h);const d=x.getImageData(0,0,W,h),p=d.data,m=y.getImageData(0,0,W,h).data,C=[o.a,o.b].map(hex=>[1,3,5].map(z=>Math.max(20,parseInt(hex.substr(z,2),16))));for(let j=0;j<p.length;j+=4){const v=m[j];if(v<50)continue;const g=p[j]/176,c=C[v>190?0:1];for(let z=0;z<3;z++)p[j+z]=g>1?Math.min(255,c[z]+(255-c[z])*(g-1)*.45):c[z]*Math.pow(g,1.1)}x.putImageData(d,0,0);return q};
 if(BD.two)for(const n of['upN','upF','torso_shirt'])if(M[n+'_m'])IM={...IM,[n]:dye(n)};
 const{arms:BA,legs:BL,z:Z}=BD,''')
r("HIP=(()=>{const e=M.hips_shorts","HIP=BD.two?IM.hips_shorts:(()=>{const e=M.hips_shorts")
r("SH=tint('torso_shirt',o.a),TR=tint('shirt_trim',o.b);","SH=BD.two?IM.torso_shirt:tint('torso_shirt',o.a),TR=BD.two?null:tint('shirt_trim',o.b);")
# forearm of the others is cut flat at the elbow, so nothing shows above it
r("SO=92*ZS","SO=BD.sole*ZS,ID=BD.id||'rick',TP=BD.tp")
r("const w=rot([(208-76)*ZS,(115-54)*ZS],sa(K,p)*D)","const w=rot([(BD.toe[0]-BD.shP[0][0])*ZS,(BD.toe[1]-BD.shP[0][1])*ZS],sa(K,p)*D)")
# pace and size of movement belong to the body
r("phase=t=>(t*1000/TM[m][0])%1","phase=t=>(t*1000/(TM[m][0]*TP))%1")
r("(fz-(REL[m]||0))*TM[m][0]/1000","(fz-(REL[m]||0))*TM[m][0]*TP/1000")
r("const d=(k-fz)*TM.catch[0]/1000","const d=(k-fz)*TM.catch[0]*TP/1000")
s=s.replace("path(LGN,hx,l1,l2,ZL,74)","path(LGN,hx,l1,l2,ZL,BN)").replace("path(LGF,hz,f1,f2,ZL,74)","path(LGF,hz,f1,f2,ZL,BN)").replace(",ZL,74,-1)",",ZL,BN,-1)")
s=s.replace(",ZA,84",",ZA,BE").replace(",ZA*.98,84",",ZA*.98,BE")
r("bt=-1,kickPrev=null","bt=-1,[BE,BN]=BD.bend,kickPrev=null")
r("shoe('shoe_far',LF,[68,52],pF);draw(LGF,LF,ZL);shoe('shoe_near',LN,[76,54],pN);draw(LGN,LN,ZL);put(HIP,M.hips_shorts,[196,78],[P[0]-2,P[1]-22],ln*.35,Z.hips);",
"const ft_=(n,K,pv,p,T)=>{if(BD.two)draw(T,K,ZL);shoe(n,K,pv,p);if(!BD.two)draw(T,K,ZL)};ft_('shoe_far',LF,BD.shP[1],pF,LGF);ft_('shoe_near',LN,BD.shP[0],pN,LGN);put(HIP,M.hips_shorts,BD.hipPv||[196,78],[P[0]-2,P[1]-(BD.two?8:22)],ln*.35,Z.hips);")
r("c.drawImage(TR,-BD.torsoPv[0]+BD.trimDx,-BD.torsoPv[1],M.shirt_trim.w,T.h);c.globalAlpha=.94;","if(TR)c.drawImage(TR,-BD.torsoPv[0]+BD.trimDx,-BD.torsoPv[1],M.shirt_trim.w,T.h);c.globalAlpha=.94;")
# shoulder gives a little when a hand reaches past its arm
r("const solve=(T,a,b,z,r,side)=>{let g=","const lift=(T,a,b,z)=>{const d=Math.hypot(b[0]-a[0],b[1]-a[1]),x=Math.max(0,Math.min(78,d-(T.L1+T.L2)*z*.965));return x?[a[0]+(b[0]-a[0])/d*x,a[1]+(b[1]-a[1])/d*x]:a},solve=(T,a,b,z,r,side)=>{if(r==BD.bend[0])a=lift(T,a,b,z);let g=")
# collars sit in front of the neck
r("  if(!up)armN();if(farTop)","  if(BD.two&&BD.collar.length){c.save();c.translate(P[0],P[1]+18);c.rotate(L);c.scale(ZT,ZT);const T=M.torso_shirt;c.translate(-BD.torsoPv[0],-BD.torsoPv[1]);c.beginPath();for(const C of BD.collar){c.moveTo(...C[0]);C.slice(1).forEach(p=>c.lineTo(...p));c.closePath()}c.clip();c.drawImage(SH,0,0,T.w,T.h);c.restore()}\n  if(!up)armN();if(farTop)")
r("fc=mood=='strain'&&!IM.head_strain?'pained':","fc=mood=='strain'&&!IM.head_strain?'pained':mood=='blink'&&!IM.head_blink?'wait':")
open('rig5.js','w').write(s);print(len(s))
