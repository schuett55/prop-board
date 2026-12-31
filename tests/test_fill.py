"""Auto fills a slip one pick at a time. Known limit (found by ChatGPT, Dec 30, 2026): it can put two players of one game on a slip although a slip with one a game exists. Kept as a regression test: the made-up case must stay found, and saved boards are counted when given. Changes nothing.
python tests/test_fill.py [INDEX.html] [BOARD.json unlocked ...]. Needs node. Counts only."""
import sys,os,json,subprocess,tempfile
A=sys.argv[1:];idx=A[0] if A else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'index.html');P=open(idx).read();src=P[P.index('function start(BOARD)'):P.index('// Words, not cents:')]
JS=r'''const bothon=()=>false,lnm=p=>p,assert=require('assert');
const reset=()=>{OM={};CZM={};S.own={};SHX.c='';Object.assign(cz(),CZ0())},comb=(A,k,i=0,L=[])=>k===0?[L]:A.slice(i,A.length-k+1).flatMap((x,j)=>comb(A,k-1,i+j+1,[...L,x]));
// is there any full slip with one player a game that passes the page's own fits()? Not the best one, only whether there is one
function there(P,z,most=20000){let n=0,cut=false;const G=[...new Set(P.map(x=>x.d.g))],R=G.map(g=>P.filter(x=>x.d.g==g));const go=(i,L)=>{if(++n>most){cut=true;return null}if(L.length===z)return L;if(R.length-i<z-L.length)return null;for(const x of R[i])if(fits(L,x,z,0)){const w=go(i+1,[...L,x]);if(w||cut)return w}return go(i+1,L)};const w=go(0,[]);return cut?'unknown':!!w}
if(process.argv[2]){for(const ap of ['ud','pp']){if(ap=='pp'&&!B0.pp)continue;S.ap=ap;S.sp='nba';S.v='picks';swapbook();const G=DATA.nba.games.filter(g=>Date.parse(g.t)>Date.now()).map(g=>g.k),c={settings:0,shared:0,short:0,avoidable:0,unknown:0};
 for(const side of ['o','b'])for(const z of [3,4,5])for(const g of comb(G,z).concat(G.length>z?[G]:[])){S.side.nba=side;sides();S.sz=z;S.g={nba:g};reset();c.settings++;const L=best(z),s=L.length==z&&shares(L.map(x=>x.d.g));if(s)c.shared++;if(L.length<z)c.short++;if(s||L.length<z){const r=there(pools()[0],z);if(r==='unknown')c.unknown++;else if(r)c.avoidable++}}
 console.log('FILL',ap,JSON.stringify(c))}}
else{const day='2026-12-29',t=day+'T23:59:00Z',row=(p,g,m,f)=>({p,g,m,f,t:g[0],d:day,l:10.5,om:1,um:1,n:6,lg:[],rk:null});DATA.nba.games=['A@B','C@D','E@F'].map(k=>({k,t}));
 const run=R=>{DATA.nba.rows=R;book('ud');S.sp='nba';S.g={nba:[]};S.side.nba='o';S.sz=3;S.fx=false;sides();reset();const L=best(3);return{n:L.length,s:shares(L.map(x=>x.d.g)),w:there(pools()[0],3)}};
 let r=run([row('One','A@B','Points',.7),row('Two','C@D','Points',.65),row('Three','E@F','Points',.5),row('Four','A@B','Rebounds',.6)]);assert(r.n==3&&r.w===true);console.log('known limit still there:',r.s);
 r=run([row('One','A@B','Points',.7),row('Two','C@D','Points',.65),row('Three','E@F','Assists',.5),row('Four','A@B','Rebounds',.6)]);assert(r.n==3&&!r.s);console.log('ordinary case takes one a game: true');console.log('FILL TESTS 2 failed 0')}'''
def go(board=None):
  with tempfile.TemporaryDirectory() as d:
    end='const B=JSON.parse(require("fs").readFileSync(process.argv[2]));Date.now=()=>Date.parse(B.at_||B.asof);start(B);' if board else 'const sp={rows:[],games:[],fits:[]};Date.now=()=>Date.parse("2026-12-29T15:00Z");start({sports:{nba:{...sp},nfl:{...sp}}});'
    open(d+'/t.js','w').write('const document={querySelectorAll:()=>[]};const localStorage={getItem:()=>null},sessionStorage={getItem:()=>null,removeItem:()=>{}};\n'+src+'\n'+JS+'\n}\n'+end);subprocess.run(['node',d+'/t.js']+([board] if board else []),check=True)
if len(A)>1:
  for b in A[1:]:go(b)
else:go()
