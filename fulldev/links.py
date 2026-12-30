"""The turned around links. python dev/links.py page INDEX.html BOARD.json   and   python dev/links.py math. Counts only."""
import sys,os,random,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
JS=r'''()=>{const O={},add=(k,n=1)=>{O[k]=(O[k]||0)+n},bad=(k,x)=>{add('FAIL '+k);if(!O['ex '+k])O['ex '+k]=String(x).slice(0,300)},T=i=>$(i).textContent.replace(/\s+/g,' ').trim(),cl=(a,b,k)=>a*b+k*Math.sqrt(a*(1-a)*b*(1-b));
// every chance and every link, all four corners of a pair
for(let a=.02;a<1;a+=.02)for(let b=.02;b<1;b+=.02)for(const k of [.22,.21,.18,.09,.08,.07,.067,.051,-.08]){const oo=both(a,b,k),ou=both(a,1-b,-k),uo=both(1-a,b,-k),uu=both(1-a,1-b,k);add('corner sets');for(const [p,x,y] of [[oo,a,b],[ou,a,1-b],[uo,1-a,b],[uu,1-a,1-b]])if(p<Math.max(0,x+y-1)-1e-12||p>Math.min(x,y)+1e-12)bad('out of bounds',[a,b,k,p]);if(Math.abs(oo+ou+uo+uu-1)>1e-9||Math.abs(oo+ou-a)>1e-9||Math.abs(oo+uo-b)>1e-9)bad('corners do not fit together',[a,b,k,oo,ou,uo,uu]);if(cl(a,b,k)>Math.min(a,b)+1e-12||cl(a,b,k)<Math.max(0,a+b-1)-1e-12)add('needed the limit')}
const fl=(q,z)=>q==z?'':'';for(const on of [false,true]){COR.shown=on;for(const app of ['ud','pp']){if(app=='pp'&&!B0.pp)continue;book(app);S.ap=app;for(const sp of ['nfl','nba']){S.sp=sp;S.g={};for(const z of FT[sp]||[]){if(live(z.a)||live(z.b))continue;const kk=[z.a,z.b].some(d=>d.m=='Kicking points');for(const [s,t] of ['oo','uu','ou','uo'].map(x=>[...x])){const L=[{d:z.a,s},{d:z.b,s:t}],a=fs(z.a,s),b=fs(z.b,t),k=s==t?z.k:-z.k,p=odds(L).p;add('real pairs, '+(s==t?'same way':'opposite ways'));if(Math.abs(p-cl(a,b,k))>1e-9)bad('pair chance',[a,b,k,p]);if((k>0)!=(p>a*b))bad('wrong direction',[k,p,a*b]);if((k>0)!=!!odds(L).hit)bad('fits together flag','');if(kick(L)!=kk)bad('kicker note','');
   const o=DATA[sp].rows.find(d=>d.n>2&&!d.tm&&!d.td&&d.g!=z.a.g&&!live(d))||DATA[sp].rows.find(d=>d.n>2&&!d.tm&&!d.td&&d.p!=z.a.p&&d.p!=z.b.p&&![...FT[sp]].some(q=>q.a==d||q.b==d));if(!o)continue;const L3=[...L,{d:o,s:'o'}];if(Math.abs(odds(L3).p-p*fs(o,'o'))>1e-9)bad('third leg','')
   for(let R=L3,n=0;n<3;n++){const e=worth(R,1,0);if(e){add('flex sums');const X=odds(R).p,m=R.reduce((q,_,i)=>q+Math.max(0,odds(R.filter((_,j)=>j!=i)).p-X),0);if(X<0||m<0||X+m>1+1e-9)bad('flex chances past 1',[X,m]);if(Math.abs(e.p-X)>1e-12||Math.abs(e.pm-m)>1e-9)bad('flex',[e.p,X,e.pm,m])}const y=DATA[sp].rows.find(d=>d.n>2&&!d.tm&&!d.td&&!R.some(q=>q.d.p==d.p)&&![...FT[sp]].some(q=>q.a==d||q.b==d)&&!live(d));if(!y||R.length>4)break;R=[...R,{d:y,s:'u'}]}}}}}}COR.shown=false;return O}'''
def page(i,b):
  import baseline as B;B.JS=JS
  def show(A):
    F=[k for k in A if k.startswith('FAIL')]
    for k,v in A.items():
      if not k.startswith('ex ') or os.environ.get('LOCAL'):print('LINKS',k,v)
    print('LINKS RESULT','PASS' if not F else 'FAIL');return not F
  B.OUT=show;return B.run(i,b,'')
def sim():  # draws pairs with the given link and counts, nothing from the app
  r=random.Random(3)
  for a,b,k in((.53,.5,.22),(.48,.55,-.08),(.5,.45,.067)):
    oo=a*b+k*(a*(1-a)*b*(1-b))**.5;P=[oo,a-oo,b-oo,1-a-b+oo];n=400000;c=[0]*4
    for i in r.choices(range(4),P,k=n):c[i]+=1
    print(f'LINKS math over {a} over {b} link {k}: over and under drawn {c[1]/n:.4f}, formula turned around {a*(1-b)-k*(a*(1-a)*b*(1-b))**.5:.4f}, multiplied {a*(1-b):.4f}')
if __name__=='__main__':sys.exit(0 if (page(*sys.argv[2:]) if sys.argv[1]=='page' else sim() or 1) else 1)
