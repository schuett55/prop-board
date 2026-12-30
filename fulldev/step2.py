"""Step 2 checks. python dev/step2.py data BOARD_DATA.js [SLIPS.json]   and   python dev/step2.py page INDEX.html BOARD.json (needs BOARD_PASS). Counts only."""
import sys,os,json;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);C=json.load(open(H+'/../correction.json'))
def data(f,sl=None):
  D=json.loads(open(f).read()[13:-1].replace('<\\/','</'));bad=0;n=dict(nfl=0,nba=0,left=0);V=C['versions'][str(C['store'])]
  for sp in('nfl','nba'):
    for r in D['sports'][sp]['rows']:
      if sp=='nba' or r.get('tm') or r.get('td'):bad+='fa' in r;n['nba' if sp=='nba' else 'left']+=1;continue
      n['nfl']+=1;bad+='fa' not in r
      if C['store']==C['rank'] and abs(r['fa']-min(.98,max(.02,r['f']+r.get('tx',0))))>1e-3:bad+=1
  print('STEP2 rows',n,'wrong',bad)
  if sl:
    S=[s for s in json.load(open(sl)) if not s['res'] and s.get('cv')];w=0
    for s in S:
      for l in s['legs']:w+=l['mk'] in('h2h','spreads','totals') and l['fa']!=l['f'] or abs(l['fa']-l['f'])>.0445
    O=[s for s in json.load(open(sl)) if s['sport']=='nba' or s['res']];w+=sum('cv' in s for s in O);print('STEP2 slips with both chances',len(S),'wrong',w);bad+=w
  return not bad
JS=r'''()=>{const O={},add=(k,n=1)=>{O[k]=(O[k]||0)+n},bad=(k,x)=>{add('FAIL '+k);if(!O['ex '+k])O['ex '+k]=String(x).slice(0,300)},T=i=>$(i).textContent.replace(/\s+/g,' ').trim(),sig=L=>L.map(x=>x.d.id+x.s).join();
const SETSIDE=(sp,x)=>{S.side={...(S.side||{}),[sp]:x}},K=Object.values(all);const was=COR.shown,A={};
for(const on of [false,true]){COR.shown=on;for(const app of ['ud','pp']){if(app=='pp'&&!B0.pp)continue;book(app);S.ap=app;for(const sp of ['nfl','nba']){S.sp=sp;for(const g of ['',...DATA[sp].games.filter(g=>Date.parse(g.t)>Date.now()).map(g=>g.k)]){S.g={};if(g)S.g[sp]=[g];for(const side of ['b','o']){SETSIDE(sp,side);sides();for(const z of [3,4,5]){S.sz=z;S.own={};OM={};SHX.c='';const V=shuf(z),k=[app,sp,g,side,z].join();const sv=V.map(sig).join('#')+'|'+V.map(L=>L.length==z&&z<5?(options(L,z+1)[0]||{d:{id:''}}).d.id:'').join();if(on){add('slip sets compared');if(A[k]!=sv)bad('the correction moved a pick',k)}else A[k]=sv;
   for(const L of V){if(L.length<z||unp(L))continue;S.own={};S.own[ok()]=L.map(x=>[x.d.id,x.s]);S.bo='';S.fx='';slip();const P=L.map(x=>{const r=x.d.f,c=on&&x.d.fa!=null?x.d.fa:r;return x.s=='o'?c:1-c}).reduce((a,b)=>a*b,1),linked=(FT[sp]||[]).some(q=>L.some(x=>x.d==q.a)&&L.some(x=>x.d==q.b));add('chances worked out again');if(!linked&&T('od')!='1 in '+Math.round(1/P))bad('chance not the legs multiplied once',T('od')+' '+1/P);if(sp=='nba'&&on&&L.some(x=>fs(x.d,x.s)!=f(x.d,x.s)))bad('nba changed','')
     const e=worth(L,0,0),M=L.map(x=>mu(x.d,x.s)).reduce((a,b)=>a*b,BASE[z]);if(!linked&&Math.abs(e.W-P*M)>1e-9)bad('average back',e.W)}}}}}}
 for(const ap of ['ud','pp']){if(ap=='pp'&&!B0.pp)continue;book(ap);for(const sp of ['nfl','nba'])for(const d of DATA[sp].rows){add('over and under add to 1');if(Math.abs(fs(d,'o')+fs(d,'u')-1)>1e-12)bad('over and under',d.id);if(Math.abs(val(d,'o')-d.f*mu(d,'o')/BE)>1e-12)bad('ranking does not use the books chance',d.id)}}}
COR.shown=true;book('ud');S.sp='nfl';S.g={};const R=DATA.nfl.rows.filter(d=>d.fa!=null&&d.n>2&&!d.pd&&Math.round(d.f*100)!=Math.round(d.fa*100)&&mu(d,'o')&&mu(d,'u')).slice(0,6);for(const d of R)for(const s of ['o','u']){card(d,s);const t=T('pcd');add('cards read');if(!t.includes('Sportsbooks say '+pc(f(d,s))+'. We use '+pc(fs(d,s))))bad('card does not show both',t.slice(0,200))}if($('pcd').open)$('pcd').close();COR.shown=was;return O}'''
def page(i,b):
  import baseline as B;B.JS=JS
  def show(A):
    F=[k for k in A if k.startswith('FAIL')]
    for k,v in A.items():
      if not k.startswith('ex ') or os.environ.get('LOCAL'):print('STEP2',k,v)
    print('STEP2 RESULT','PASS' if not F else 'FAIL');return not F
  B.OUT=show;return B.run(i,b,'')
if __name__=='__main__':sys.exit(0 if (data if sys.argv[1]=='data' else page)(*sys.argv[2:]) else 1)
