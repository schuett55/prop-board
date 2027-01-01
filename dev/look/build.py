"""The staged page with made-up games in it, as one file. Nothing real: no lines, no passcode, no requests."""
import re,sys
s=open('/tmp/oldnav.html' if sys.argv[-1]=='old' else '/tmp/nav/index.html').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
MOCK=r'''
const DAY=864e5,iso=t=>new Date(t).toISOString(),base=new Date();base.setHours(19,0,0,0);if(base-Date.now()<36e5*3)base.setTime(+base+DAY);const d=new Date(+base).toLocaleDateString('en-CA',{timeZone:'America/Chicago'});
const NAMES='Carver Dunmore Ellery Fontaine Granger Holloway Ives Jarrell Keaton Lomax Mercer Norwood Oakes Pruitt Quill Ransom Sutter Tolliver Upton Vance Whitlock Yates Ames Boone'.split(' ');let ni=0;
const games=L=>L.map(([a,h],i)=>({k:a+'@'+h,n:TEAM[a]+' at '+TEAM[h],t:iso(+base+i*18e5),x:'',w:0,wx:[],inj:[],sc:null}));
const TEAM={DET:'Lions',CHI:'Bears',KC:'Chiefs',DEN:'Broncos',SEA:'Seahawks',SF:'49ers',BOS:'Celtics',NY:'Knicks',LAL:'Lakers',PHX:'Suns',MIA:'Heat',ORL:'Magic'};
const mk=(G,K)=>{const R=[];G.forEach((g,i)=>{const t=g.k.split('@');K.forEach(([m,l],j)=>{const side=j%2,nm='ABCDEJKMRT'[(i*3+j)%10]+'. '+NAMES[ni++%24],v=[1,2,-1,3,1,-2,2,1,-1,2].map(x=>Math.max(0,l+.5+x*(l>20?6:1)));R.push({g:g.k,p:nm,t:t[side],o:t[1-side],pos:'',m,l,f:.5+((i*7+j*5)%9)/100,n:7,om:.97+((i+j)%4)/50,um:1,lg:v,sn:[30,31,32],rk:15,av:l+1,se:[7,10],ha:[4,5],vs:[],hm:side,d,v,gi:0,gp:[0,0,'12/27',10,0],vh:[]})})});return R};
const GN=games([['DET','CHI'],['KC','DEN'],['SEA','SF']]),GB=games([['BOS','NY'],['LAL','PHX'],['MIA','ORL']]),gl=[Array.from({length:10},(_,i)=>['12/'+(10+i),'XX',1])];
const sp=(r,g)=>({rows:r,games:g,gl,swing:{},swc:[],fits:[],hot:{},mix:{},story:[],rec:null});
const MOCK={lv:{nfl:{},nba:{}},lg:{nfl:{},nba:{}},asof:iso(Date.now()),sports:{nfl:sp(mk(GN,[['Receiving yards',54.5],['Rush yards',61.5],['Receptions',4.5],['Pass yards',234.5]]),GN),nba:sp(mk(GB,[['Points',21.5],['Rebounds',7.5],['Assists',6.5],['Threes made',2.5]]),GB)}};
const book=(k,L)=>['underdog','fanduel','draftkings','betmgm','bovada'].map((b,bi)=>({key:b,last_update:iso(Date.now()-5e4),markets:[{key:k,outcomes:L.flatMap(([p,t,l])=>['Over','Under'].map(n=>({name:n,description:p,point:l,price:n=='Over'?-112-bi:-108+bi%3,player_team:t,payout_multiplier:bi?undefined:1})))}]}));
const live=(id,s,a,h,A,H,per,ck,half,k,L)=>({id,s,n:TEAM[a]+' at '+TEAM[h],a:TEAM[a],h:TEAM[h],st:{a:A,h:H,per,ck},half,every:2,lines:{at:iso(Date.now()),bookmakers:book(k,L),has:null,prev:[]}});
const MLIVE=()=>({at:iso(Date.now()),games:[live('m1','nfl','KC','DEN',17,13,'3rd','8:42',false,'player_receptions',[['J. Mercer','KC',5.5],['A. Oakes','DEN',4.5],['T. Vance','KC',3.5],['M. Ives','DEN',6.5]]),live('m2','nba','BOS','NY',58,61,'2nd','0:00',true,'player_points',[['R. Lomax','BOS',24.5],['D. Yates','NY',27.5],['K. Ames','BOS',15.5],['E. Boone','NY',12.5]]),live('m3','nba','LAL','PHX',31,28,'2nd','9:15',false,'player_points',[['C. Quill','LAL',22.5],['B. Tolliver','PHX',26.5],['J. Upton','LAL',11.5],['M. Sutter','PHX',18.5]])]});
'''
i=s.index('async function getlive(force){');j=s.index('// Live now can hold one game or several',i)
s=s[:i]+"async function getlive(){if(!LJ)LJ=window.MLIVE()}\n"+s[j:]
s=re.sub(r"async function halfcheck\(\)\{.*\n",lambda m:"async function halfcheck(){}\n",s,1)
r("const P='schuett55/prop-board'","") if s.count("const P='schuett55/prop-board'")==1 else None
i=s.index("(async()=>{try{const r=await fetch('board.json?'");j=s.index("document.getElementById('gf').addEventListener",i)
s=s[:i]+"gate.remove();document.getElementById('app').hidden=false;{"+MOCK+""+open("/tmp/navmock/rich.js").read()+"MOCK.pp={sports:JSON.parse(JSON.stringify(MOCK.sports))};for(const k in MOCK.pp.sports)MOCK.pp.sports[k].star=null;window.MLIVE=MLIVE;start(MOCK);window.scrollTo(0,0)}\n"+s[j:]
s=s.replace("document.getElementById('gf').addEventListener('submit'","false&&document.getElementById('gf').addEventListener('submit'")
s=s.replace('propboard3','ppmock4').replace('propboard-pass','ppmock-pass').replace('<link rel="apple-touch-icon" href="icon-180.png"><link rel="icon" href="icon-192.png"><link rel="manifest" href="manifest.webmanifest">','').replace('icon-192.png','data:,')
r('<title>Pops &amp; Props</title>','<title>Sports row mockup</title>\n<meta name="claude:search" content="A tappable phone mockup of a new sports row for a pick\'em app, with made-up games and players. Tap a sport, slide the row, open Live now and switch tabs.">')
r('<main class="wrap">','<main class="wrap"><p style="margin:12px 0 0;font-size:14px;color:var(--mut)">Mockup. Every player, line and score is made up.</p>')
if len(sys.argv)>1:s=s.replace('function start(BOARD){\n','function start(BOARD){\nwindow.__ev=c=>eval(c);',1)
open('/tmp/navmock/old.html' if sys.argv[-1]=='old' else '/tmp/navmock/test.html' if len(sys.argv)>1 else '/home/claude/out/nav/index.html','w').write(s)
