"""NBA release: Customize is there in the NBA and nowhere in football. python dev/release.py INDEX.html BOARD.json. Counts only."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
JS=r'''()=>{const O={},add=(k,n=1)=>{O[k]=(O[k]||0)+n},bad=(k,x)=>{add('FAIL '+k);if(!O['ex '+k])O['ex '+k]=String(x).slice(0,300)},id=x=>x.d.id+'~'+x.s,sig=L=>L.map(id).join();
if(CZSP.nfl)bad('football is on','');if(!CZSP.nba)bad('NBA is off','');if(CZSP.pp)bad('PrizePicks is on','');if(COR.shown)bad('correction is shown','');S.v='picks';S.pg='slip';S.both=false;S.bt='5';S.bo='';S.fx='';S.card=[];
const fresh=()=>{OM={};CZM={};S.own={};SHX.c=''},put=(sp,m)=>{CZ[sp]=Object.assign(CZ[sp],CZ0(),{m,h:20,p:6,open:m!='a',lk:[]})},go=(sp,sd)=>{S.sp=sp;S.g={};S.side={...(S.side||{}),[sp]:sd};sides();fresh()},look=()=>['st','od','pa','bp','vd','legs','b4','plus','tt','tf','rs'].map(i=>$(i).innerHTML).join('@');
for(const app of ['ud','pp']){if(app=='pp'&&!B0.pp)continue;S.ap=app;book(app);S.bk=app;for(const sd of ['b','o'])for(const z of [3,4,5]){
 go('nfl',sd);S.sz=z;put('nfl','a');put('nba','h');draw();const a=look(),L=sig(cur()),n=shuf(z).length;
 for(const m of ['h','p']){go('nfl',sd);S.sz=z;put('nfl',m);CZ.nfl.lk=best(z).slice(0,1).map(x=>({id:x.d.id,s:x.s,p:x.d.p,m:x.d.m}));draw();add('football looks');if(czon())bad('football is custom','');if(!$('cz').hidden)bad('the row shows in football','');if($('legs').querySelector('.lkb'))bad('a lock in football','');if(look()!=a||sig(cur())!=L)bad('football is not Auto',z+m);const s=$('shf');if(n>1&&!s.disabled){s.click();if(sig(cur())==L)bad('Shuffle does nothing in football',z);if(!/Shuffle/.test($('st').textContent))bad('not the normal Shuffle',$('st').textContent);add('football shuffles');SHX.c=''}}
 if(app=='pp'){go('nba',sd);S.sz=z;put('nba','a');draw();const p=look(),q=sig(cur());for(const m of ['h','p']){put('nba',m);CZ.nba.lk=best(z).slice(0,1).map(x=>({id:x.d.id,s:x.s,p:x.d.p,m:x.d.m}));fresh();draw();if(czon()||!$('cz').hidden||$('legs').querySelector('.lkb')||look()!=p||sig(cur())!=q)bad('PrizePicks is not plain Auto',m+z);add('PrizePicks looks')}put('nba','a');continue}
 go('nba',sd);S.sz=z;put('nba','a');draw();if($('cz').hidden&&cur().length)bad('no row in the NBA','');const A=sig(best(z));if(sig(cur())!=A)bad('NBA Auto','');put('nba','h');fresh();draw();if(!czno()&&czall('h').length){add('NBA custom slips');if(!czon())bad('NBA will not turn on','');if(cur().length!=z||new Set(cur().map(x=>x.d.g)).size!=z)bad('NBA slip',sig(cur()))}else add('NBA too few games');
 go('nfl',sd);S.sz=z;draw();if(!$('cz').hidden||look()!=a)bad('coming back from the NBA','');put('nba','a');put('nfl','a')}}
// his Underdog checkout, Dec 29, 2026: 3.92x, and 4.65x with the 25% profit boost. A boost adds its share of the profit, not of the whole payout
{S.ap='ud';book('ud');S.bk='ud';S.sp='nba';fresh();S.sz=3;const L=best(3);if(L.length==3){S.bo='25';const e=worth(L,0,boost());if(Math.abs(boost()-.25)>1e-9||e.win(3.92).toFixed(2)!='4.65'||usd(5*e.win(3.92))!=usd(23.25))bad('boost is not what Underdog paid',e.win(3.92));if(Math.abs(e.p*(e.need+.25*(e.need-1))-1)>1e-9)bad('break-even with a boost','');const o=worth(L,0,0);if(Math.abs(o.p*o.need-1)>1e-9||o.win(3.92)!=3.92)bad('break-even','');S.bo='';add('boost matches his checkout');
for(const sd of ['b','o'])for(const z of [3,4,5]){go('nba',sd);S.sz=z;S.bt='5';for(const m of ['h','p']){S.bo='';put('nba',m);fresh();draw();if(!czon()||cur().length!=z)continue;const see=()=>{const R=[...$('czq').rows].map(r=>[...r.cells].map(c=>c.textContent));return R},num=x=>parseFloat(x.replace(/[^\d.-]/g,'')),L0=sig(cur()),A0=sig(best(z)),o0=$('od').textContent,p0=worth(cur(),0,0).p,R0=see(),v0=$('czv').textContent;S.bo='25';draw();const R1=see(),e=worth(cur(),0,.25),b=worth(best(z),0,.25);
 if(sig(cur())!=L0||sig(best(z))!=A0||$('czv').textContent!=v0)bad('a boost changed the picks','');if($('od').textContent!=o0||e.p!=p0||R1[1].join()!=R0[1].join())bad('a boost changed a chance',R1[1]);if(R1[2].slice(1).join()!=R0[2].slice(1).join()||!/before the boost/.test(R1[2][0]))bad('payout before the boost',R1[2]);if(!/with the boost/.test(R1[3][0])||R1[3][1]!=usd(5*e.win(e.full))||!R1[3][2].endsWith(usd(5*b.win(b.full))))bad('one side has another boost',R1[3]);if(!(num(R1[3][1])>num(R0[3][1])&&num(R1[3][2])>num(R0[3][2])))bad('both should pay more',R1[3]);const k=R1.length-1;if(R1[k][1]!=tone(e.W-1)||!R1[k][2].endsWith(tone(b.W-1))||!(e.W>worth(cur(),0,0).W))bad('average return',R1[k]);if(!/before the boost/.test($('czx').textContent))bad('slider text does not say before the boost',$('czx').textContent);add('boost: same chance, same picks, both sides');S.bo=''}}
put('nba','a');fresh()}}
S.ap='ud';book('ud');S.bk='ud';for(const sp of ['nfl','nba']){S.sp=sp;S.both=true;fresh();put('nfl','h');put('nba','h');draw(1);if(!$('cz').hidden)bad('the row shows in Both','');add('Both view');S.both=false;put('nfl','a');put('nba','a')}
return O}'''
def run(i,b):
  import baseline as B;B.JS=JS
  def show(A):
    F=[k for k in A if k.startswith('FAIL')]
    for k,v in A.items():
      if not k.startswith('ex ') or os.environ.get('LOCAL'):print('RELEASE',k,v)
    print('RELEASE RESULT','PASS' if not F else 'FAIL');return not F
  B.OUT=show;return B.run(i,b,'')
if __name__=='__main__':sys.exit(0 if run(sys.argv[1],sys.argv[2]) else 1)
