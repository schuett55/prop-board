"""What each choice on same-game chances would change, on every main, shuffle and one-game slip of one locked board. Counts only. python dev/impact.py INDEX.html BOARD.json"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import baseline as B
JS=r'''()=>{const O={},add=(k,n=1)=>{O[k]=(O[k]||0)+n};
const NF=m=>/^1[QH] /.test(m)?'':/^(Pass|Completions|Interceptions|Longest comp)/i.test(m)?'p':/^(Rush attempts|Rush yards|Longest rush)/i.test(m)?'r':/^(Rec|Longest rec)/i.test(m)?'c':'',NB=m=>/\+/.test(m)?'k':/^(Points|3|Threes)/i.test(m)?'t':/^Assists/i.test(m)?'a':/^Rebounds/i.test(m)?'b':'';
const same={nfl:{cc:0,cr:-.019,cp:.128,pr:-.059,rr:0},nba:{tt:-.031,at:.038,ab:-.016,aa:-.030,kt:-.016,kk:-.021,bk:-.016}},opp={nfl:{rr:-.05},nba:{bt:-.013,ab:-.016}},tot={nfl:{c:.086,p:.12,r:.037},nba:{a:.066,k:.069,t:.09,b:-.068}},cov={nfl:{c:0,p:-.053,r:.132},nba:{a:.116,k:.103,t:.086,b:.059}};
const sgn=x=>x.s=='o'?1:-1;const meas=(x,y,sp)=>{if(x.d.g!=y.d.g)return 0;const F=sp=='nfl'?NF:NB;if(y.d.tm)[x,y]=[y,x];if(x.d.tm&&y.d.tm)return 0;const b=F(y.d.m);if(x.d.tm){if(!b)return 0;const say=x.d.say?x.d.say[x.s]:'';if(/total/i.test(x.d.m)&&!/team/i.test(x.d.m))return(tot[sp][b]||0)*(/under/i.test(say)?-1:1)*sgn(y);return(cov[sp][b]||0)*(x.s=='o'?1:-1)*(x.d.t==y.d.t?1:-1)*sgn(y)}const a=F(x.d.m);if(!a||!b)return 0;const k=[a,b].sort().join('');return((x.d.t==y.d.t?same:opp)[sp][k]||0)*sgn(x)*sgn(y)};
const real=odds;const plain=L=>({p:L.reduce((a,x)=>a*f(x.d,x.s),1),hit:0});const full=sp=>L=>{let p=L.reduce((a,x)=>a*f(x.d,x.s),1);for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const x=L[i],y=L[j],q=real([x,y]).p,a=f(x.d,x.s),b=f(y.d,y.s);p*=q!=a*b?q/(a*b):Math.max(.3,both(a,b,meas(x,y,sp))/(a*b))}return{p,hit:real(L).hit}};
const SETSIDE=(sp,x)=>{S.side={...(S.side||{}),[sp]:x}};book('ud');S.ap='ud';
for(const sp of ['nfl','nba']){S.sp=sp;const gs=['',...DATA[sp].games.filter(g=>Date.parse(g.t)>Date.now()).map(g=>g.k)];
 for(const g of gs)for(const side of ['b','o']){S.g={};if(g)S.g[sp]=[g];SETSIDE(sp,side);sides();OM={};
  for(const z of [3,4,5]){S.sz=z;S.own={};OM={};SHX.c='';for(const L of shuf(z)){if(L.length<z)continue;const G=L.map(x=>x.d.g),w=sp+' '+(new Set(G).size<L.length?'one or more share a game':'all different games');add(w+' | slips');if(new Set(G).size==L.length)continue;
   if(L.some(x=>x.d.tm&&L.some(y=>y!=x&&!y.d.tm&&y.d.g==x.d.g)))add(w+' | has a game bet with a player from it');
   const see=fn=>{odds=fn;const s=worth(L,0,0),q=worth(L,1,0),b=worth(L,0,.25),e=worth(L,1,.25),v={p:real===fn?0:0,ch:fn(L).p,d:s?deal(s.W,z):'',fx:s&&q?q.W>s.W:'',bf:b&&e?e.W>b.W:'',four:!!four(L)};odds=real;return v};
   const a=see(real),b=see(plain),c=see(full(sp));if(Math.abs(a.ch/b.ch-1)>1e-9)add(w+' | a tested link is used');
   for(const [n,v] of [['take the tested links out',b],['add the measured links',c]]){const t=w+' | '+n+': ';if(Math.abs(v.ch/a.ch-1)>.05)add(t+'chance moves 5%+');if(Math.round(1/v.ch)!=Math.round(1/a.ch))add(t+'"1 in" changes');if(v.d!=a.d)add(t+'price word changes');if(v.fx!=a.fx||v.bf!=a.bf)add(t+'Flex or Standard advice changes');if(v.four!=a.four)add(t+'Better as a 4 changes');O[t+'biggest move %']=Math.max(O[t+'biggest move %']||0,Math.round(100*Math.abs(v.ch/a.ch-1)))}}}}}
return O}'''
B.JS=JS;os.environ.setdefault('BOARD_PASS','')
def show(A):
  for k,v in A.items():print('IMPACT',k,v)
B.OUT=show
if __name__=='__main__':B.run(sys.argv[1],sys.argv[2],'/tmp/impact.json')
