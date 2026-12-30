"""Step 1 checks on one board, page and all: python dev/step1.py INDEX.html BOARD.json. Counts only."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import baseline as B
B.JS=r'''()=>{const O={},add=(k,n=1)=>{O[k]=(O[k]||0)+n},T=i=>$(i)?$(i).textContent.replace(/\s+/g,' ').trim():'',bad=(k,x)=>{add('FAIL '+k);if(!O['ex '+k])O['ex '+k]=x};
const SETSIDE=(sp,x)=>{S.side={...(S.side||{}),[sp]:x}},truth=L=>L.some(x=>x.d.tm&&L.some(y=>!y.d.tm&&y.d.g==x.d.g)),odd=/1 in \d|Good price|paying low|Normal price|better deal here|It needs|Skip it if/;
const see=(L,tag)=>{for(const bo of ['','25'])for(const fx of ['','1']){S.bo=bo;S.fx=fx;S.bt='5';S.own={};S.own[ok()]=L.map(x=>[x.d.id,x.s]);slip();const u=truth(L),v=T('vd').replace(/Best use of the boost now:[^.]*\./,''),od=T('od');add(tag+(u?' hidden kind':' normal kind'));
  if(u){if(od!='Not shown')bad('chance on the slip',od);if(odd.test(v))bad('advice on the slip',v);if(T('b4'))bad('better as a 4 shown',T('b4'));if(!/haven't proven/.test(v))bad('no reason given',v);if($('legs').querySelectorAll('.cb').length!=L.length)bad('leg chance missing','')}
  else{if(od!='1 in '+Math.round(1/odds(L).p))bad('chance missing on a normal slip',od);if(/haven't proven/.test(v))bad('reason on a normal slip',v)}
  const ot=one_(L);if(!!ot==u)bad('shared text',ot);S.card=L.map(x=>[x.d.id,x.s]);mysheet();const c=T('mco'),w=T('mcv');if(u?/1 in/.test(c)||odd.test(w):!/1 in/.test(c))bad('your picks',c+' | '+w);mybar();if(u&&/1 in/.test(T('mb0')))bad('picks bar',T('mb0'))}
  if(!truth(L)&&L.length==5){const F=four(L);if(F&&truth(L))bad('four','')}S.bo='';S.fx='';S.own={};S.card=[]};
for(const app of ['ud','pp']){if(app=='pp'&&!B0.pp)continue;book(app);S.ap=app;for(const sp of ['nfl','nba']){S.sp=sp;const gs=['',...DATA[sp].games.filter(g=>Date.parse(g.t)>Date.now()).map(g=>g.k)];
 for(const g of gs){S.g={};if(g)S.g[sp]=[g];for(const side of ['b','o']){SETSIDE(sp,side);sides();for(const z of [3,4,5]){S.sz=z;S.own={};OM={};SHX.c='';for(const L of shuf(z))if(L.length==z)see(L,app+' '+sp+' auto and shuffle')}}
  // slips put together by hand: every game bet with players from that game and others
  sides();OM={};const R=open_().filter(d=>d.n>2&&mu(d,'o')),TM=R.filter(d=>d.tm).slice(0,8),PL=R.filter(d=>!d.tm&&!d.td);let n=0;for(const t of TM)for(let i=0;i<PL.length&&n<60;i+=7){const L=[{d:t,s:'o'},...[PL[i],PL[(i+31)%PL.length],PL[(i+67)%PL.length]].filter((d,k,a)=>a.findIndex(e=>e.p==d.p)==k).map(d=>({d,s:mu(d,'u')&&i%2?'u':'o'}))];if(L.length>2){see(L,app+' '+sp+' by hand');n++}}
  for(const z of [3,4,5]){S.mz=z;try{const M=mixpick();if(M.L.length==z&&M.z==z){mix();const u=truth(M.L);add('game + players'+(u?' hidden kind':' normal kind'));const x=T('ml').split('Use this slip')[0],q=T('fs-mx');if(u?/1 in \d+ to hit/.test(x)||/1 in/.test(q)||/Good price\.|Normal price\.|paying low/.test(x):!/1 in \d+ to hit/.test(x)||!/1 in/.test(q))bad('game + players',q+' | '+x.slice(-300))}}catch(e){bad('game + players crash',String(e))}}
 }}}
const K=Object.values(all);add('kicker pairs known',(FT.nfl||[]).filter(z=>[z.a,z.b].some(d=>d.m=='Kicking points')).length);
S.ap='ud';book('ud');S.sp='nfl';S.g={};for(const z of (FT.nfl||[])){const L=[{d:z.a,s:'o'},{d:z.b,s:'o'}],c=R=>R;const o=K.find(d=>d.d&&d.p!=z.a.p&&d.p!=z.b.p&&!d.tm&&d.g!=z.a.g&&mu(d,'o')&&d.n>2);if(!o)continue;L.push({d:o,s:'o'});S.own={};S.own[ok()]=L.map(x=>[x.d.id,x.s]);slip();const k=[z.a,z.b].some(d=>d.m=='Kicking points');add(k?'kicker slips':'other linked slips');if(/kicker in it/.test(T('vd'))!=k)bad('kicker note',T('vd'))}
S.own={};try{S.both=true;bothv();const u=['nfl','nba'];add('both view drawn')}catch(e){bad('both',String(e))}S.both=false;
return O}'''
def show(A):
  F=[k for k in A if k.startswith('FAIL')]
  for k,v in A.items():
    if not k.startswith('ex '):print('STEP1',k,v)
    elif os.environ.get('LOCAL'):print('   ',k,str(v)[:300])
  print('STEP1 RESULT','PASS' if not F else 'FAIL');return not F
B.OUT=show
if __name__=='__main__':sys.exit(0 if B.run(sys.argv[1],sys.argv[2],'') else 1)
