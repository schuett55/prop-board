// Which slider stops may be left off: NBA Standard only. The case is ChatGPT's (Dec 31, 2026): on Flex the stop that loses on chance and top payout can still be worth more, because Flex pays on a miss.
// node tests/test_stops.js [index.html]
// Pure synthetic UI regression; no real players, requests or live app.
const fs=require('fs'),vm=require('vm'),p=fs.readFileSync(process.argv[2]||require('path').join(__dirname,'..','index.html'),'utf8');
const section=(a,b)=>p.slice(p.indexOf(a),p.indexOf(b,p.indexOf(a)));
const snippet=section('const lo_=','function czfind')+section('function worth(','// Words, not cents:');
const settings=`const S={sp:'nba',fx:'1',sz:3,bo:0};
const PSTOP=[1.25,1.5,1.75,2,2.25,2.5,2.75,3,3.5,4,4.5,5,5.5,6,6.5,7,7.5,8,9,10,11,12,14,16,18,20,22,25,30,35,40,50,60],FLEX={3:[3.25,1.09]},BASE={3:6.5};
const fs=d=>d.p,mu=d=>d.m,odds=L=>({p:L.reduce((a,x)=>a*fs(x.d),1),hit:0}),cz=()=>({}),boost=()=>0;`;
const test=`
const make=(name,ps,ms)=>{const L=ps.map((p,i)=>({d:{p,m:ms[i]},s:'o'})),w=worth(L,true,0);return{name,L,f:w.p,x:w.full,W:w.W}};
const A=make('A',[.56,.49,.56],[1.02,.84,.94]),B=make('B',[.5,.62,.51],[.75,1.26,.87]),V=[A,B];
const T=czstops('h',V);
const ck=(n,ok)=>{if(!ok)throw Error('FAIL '+n)};
ck('Flex keeps both stops',T.includes(15)&&T.includes(16)&&A.W>B.W&&A.f<B.f&&A.x<B.x);
S.fx='';ck('Standard leaves the beaten one off',(t=>!t.includes(15)&&t.includes(16))(czstops('h',V)));
S.fx='1';S.sz=6;BASE[6]=9;ck('Flex switched on at a size without Flex pays like Standard, so it is Standard',!czstops('h',V).includes(15));
S.sz=3;S.fx='';S.sp='nfl';ck('football keeps every stop',czstops('h',V).includes(15));
`;
try{vm.runInNewContext(settings+snippet+test,{console});console.log('STOP TESTS 4 failed 0')}catch(e){console.error(e.message);process.exitCode=1}
