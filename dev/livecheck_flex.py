"""What the 4 leg basketball Flex base changes, this page against main's. Totals and counts only: no names, lines, odds or chances. Reads only, asks PropLine nothing.
python dev/livecheck_flex.py [BOARD.json [MAIN_INDEX.html]]      needs the board's passcode in BOARD_PASS"""
import sys,os,json,subprocess,urllib.request,collections as C,io,zipfile,re
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,os.path.join(H,'..')]
import baseline
JS=r'''()=>{const O={},id=x=>x.d.id+'~'+x.s,T=i=>$(i)?$(i).textContent.replace(/\s+/g,' ').trim():'',N=w=>w&&{full:w.full,miss:w.miss,mx:w.mx||0,p:w.p,pm:w.pm,W:w.W,need:w.need};BETA=true;S.both=false;
for(const app of ['ud','pp']){if(app=='pp'&&!B0.pp)continue;book(app);S.ap=app;S.bk=app;for(const sp of ['nfl','nba']){S.sp=sp;S.own={};S.g={};S.pg='slip';S.v='picks';S.bt='5';
 for(const side of ['o','b']){SETSIDE(sp,side);sides();OM={};for(const z of [3,4,5]){S.sz=z;S.fx='';S.bo='';SHX.c='';OM={};CZM={};cz().m='a';
  shuf(z).forEach((L,n)=>{if(L.length<z)return;const k=['slip',app,sp,side,z,n].join('|'),q=anytied(L)||unp(L)||L.some(x=>x.d.tm)||new Set(L.map(x=>x.d.g)).size<z;O[k]={L:L.map(id),q:q?1:0,s:N(worth(L,0,0)),f:N(worth(L,1,0)),fb:N(worth(L,1,.25)),sb:N(worth(L,0,.25))};
   if(!n)for(const fx of ['','1']){S.fx=fx;S.own={};S.own[ok()]=L.map(x=>[x.d.id,x.s]);slip();O[k]['say'+fx]=[T('pa'),T('bp'),T('vd')];S.own={}}S.fx=''})}}
 SETSIDE(sp,'o');sides();OM={};
 if(app=='ud')for(const z of [3,4,5])for(const by of ['h','p']){S.sz=z;S.fx='1';S.own={};OM={};CZM={};const c=cz();Object.assign(c,CZ0(),{m:by});if(!czon())continue;const V=czall(by),st=czstops(by,V),R={};for(const t of st){c[by]=t;CZM.f=null;const F=czfind();R[t]={L:F.L.map(id),w:N(F.L.length?worth(F.L,1,0):null)}}O[['custom',sp,z,by].join('|')]=R;c.m='a';S.fx=''}
}}return O}'''
baseline.JS=JS;baseline.OUT=lambda A:A
board='/tmp/board.json';FILE=sys.argv[1] if len(sys.argv)>1 else '';open(board,'wb').write(open(FILE,'rb').read() if FILE else urllib.request.urlopen('https://schuett55.github.io/prop-board/board.json',timeout=90).read())  # FILE: an older board saved on this machine
PREVIEW=os.environ.get('FLEX4_PREVIEW','')  # a day: the board COPY this test uses gets the switch put in. The real board and the live page never see it
if PREVIEW:
  from common import lock,unlock
  o=json.load(open(board));b=json.loads(unlock(o));b['flex4']=dict(v=1,pay=7.2,start=PREVIEW,stop='');json.dump(dict(lock(json.dumps(b).encode()),**{k:o[k] for k in('ver','at') if k in o}),open(board,'w'))
print('FX switch',PREVIEW or 'as on the board')
g=lambda *a:subprocess.check_output(['git',*a],text=True)
OLDPAGE=sys.argv[2] if len(sys.argv)>2 else ''  # main's page as a file, for a run without the repository
if not OLDPAGE:subprocess.check_call(['git','fetch','-q','--depth','1','origin','+main:refs/x/main']);OLDPAGE='/tmp/main.html';open(OLDPAGE,'w').write(g('show','refs/x/main:index.html'))
R={n:baseline.run(f,board,'/tmp/x.json') for n,f in(('main',OLDPAGE),('base',os.path.join(H,'..','index.html')))}
M=R['main'];print('FX entries',len(M))
def pct(v):return f'{100*v:+.1f}%'
for n in('base',):
  X=R[n];assert set(k for k in X if k[:4]=='slip')==set(k for k in M if k[:4]=='slip')
  S=[k for k in M if k.startswith('slip')];print(f'\nFX == {n} ==');print('FX app slips whose picks or order changed',sum(M[k]['L']!=X[k]['L'] for k in S),'of',len(S),'| Standard numbers changed',sum(M[k]['s']!=X[k]['s'] for k in S),'| PrizePicks Flex changed',sum(any(M[k]['f'][x]!=X[k]['f'][x] for x in('full','miss','W','need')) for k in S if '|pp|' in k and M[k]['f']))
  nf=[k for k in S if k.split('|')[2]=='nfl'];print('FX football slips where anything at all changed',sum(M[k]!=X[k] for k in nf),'of',len(nf),'| football Customize',sum(M[k]!=X[k] for k in M if k.startswith('custom|nfl')),'| 3 and 5 leg basketball slips',sum({a:b for a,b in M[k].items() if a[:3]!='say'}!={a:b for a,b in X[k].items() if a[:3]!='say'} for k in S if '|nba|' in k and k.split('|')[4]!='4'),'| 4 leg Underdog basketball slips',sum(M[k]['f']!=X[k]['f'] for k in S if k.startswith('slip|ud|nba|') and k.split('|')[4]=='4'),'| their one-miss payout',sum(M[k]['f']['miss']!=X[k]['f']['miss'] for k in S if k.startswith('slip|ud|nba|') and k.split('|')[4]=='4'))
  for z in '345':
    q=[k for k in S if k.split('|')[1:3]==['ud','nba'] and k.split('|')[4]==z and not M[k]['q'] and M[k]['f']]
    if not q:continue
    a=lambda D,w,x:sum(D[k][w][x] for k in q)/len(q);better=lambda D,f='f',s='s':sum(D[k][f]['W']>D[k][s]['W'] for k in q)
    print(f"FX {z} legs: {len(q)} clean slips | Flex back per $1 {a(M,'f','W'):.3f} -> {a(X,'f','W'):.3f}, Standard {a(M,'s','W'):.3f} | all-hit payout {pct(a(X,'f','full')/a(M,'f','full')-1)} | needs, all hit {a(M,'f','need'):.2f} -> {a(X,'f','need'):.2f} | Flex ahead of Standard on {better(M)} -> {better(X)} | with a 25% boost {better(M,'fb','sb')} -> {better(X,'fb','sb')} | Flex over even {sum(M[k]['f']['W']>1 for k in q)} -> {sum(X[k]['f']['W']>1 for k in q)}")
  w=[k for k in S if 'say' in M[k]];print('FX words on the main slip that changed: Standard',sum(M[k]['say']!=X[k]['say'] for k in w),'Flex',sum(M[k]['say1']!=X[k]['say1'] for k in w),'of',len(w),'| "better deal" flips',sum((re.search(r'(\w+) is the better deal',M[k][s][2]) or [0,0])[1]!=(re.search(r'(\w+) is the better deal',X[k][s][2]) or [0,0])[1] for k in w for s in('say','say1')))
  for k in sorted(x for x in M if x.startswith('custom')):
    A,B=M[k],X.get(k,{});same=set(A)&set(B);print('FX',k,f'stops {len(A)} -> {len(B)}, shared {len(same)}, same stop but other picks {sum(A[t]["L"]!=B[t]["L"] for t in same)}',(f"top of the payout slider {max(map(float,A)):g}x -> {max(map(float,B)):g}x" if k.endswith('|p') and A and B else ''))
print('FX done')
