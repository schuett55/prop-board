"""What each Flex candidate changes: main, base (7.2 for 4 legs), miss (legs in full after a miss), both. Totals and counts only: no names, lines, odds or chances. Reads only, asks PropLine nothing.
python dev/livecheck_flex.py      needs the board's passcode, a branch `flex4-base` and a branch `miss-rule`"""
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
g=lambda *a:subprocess.check_output(['git',*a],text=True)
subprocess.check_call(['git','fetch','-q','--depth','1','origin','+main:refs/x/main','+flex4-base:refs/x/base','+miss-rule:refs/x/miss'])
R={}
for n in('main','base','miss','both'):
  f=f'/tmp/{n}.html';open(f,'w').write(g('show',f'refs/x/{"base" if n=="both" else n}:index.html'))
  if n=='both':
    a,b,c=[g('show',f'refs/x/{k}:index.html').split('\n') for k in('main','base','miss')];assert len(a)==len(b)==len(c);out=[]
    for x,y,z in zip(a,b,c):assert x==y or x==z,'both changed one line';out.append(y if x==y and x==z else z if x==y else y)
    open(f,'w').write('\n'.join(out))
  R[n]=baseline.run(f,board,'/tmp/x.json')
M=R['main'];print('FX entries',len(M))
def pct(v):return f'{100*v:+.1f}%'
for n in('base','miss','both'):
  X=R[n];assert set(k for k in X if k[:4]=='slip')==set(k for k in M if k[:4]=='slip')
  S=[k for k in M if k.startswith('slip')];print(f'\nFX == {n} ==');print('FX app slips whose picks or order changed',sum(M[k]['L']!=X[k]['L'] for k in S),'of',len(S),'| Standard numbers changed',sum(M[k]['s']!=X[k]['s'] for k in S),'| PrizePicks Flex changed',sum(any(M[k]['f'][x]!=X[k]['f'][x] for x in('full','miss','W','need')) for k in S if '|pp|' in k and M[k]['f']))
  for z in '345':
    q=[k for k in S if k.split('|')[1]=='ud' and k.split('|')[4]==z and not M[k]['q'] and M[k]['f']]
    if not q:continue
    a=lambda D,w,x:sum(D[k][w][x] for k in q)/len(q);better=lambda D,f='f',s='s':sum(D[k][f]['W']>D[k][s]['W'] for k in q)
    print(f"FX {z} legs: {len(q)} clean slips | Flex back per $1 {a(M,'f','W'):.3f} -> {a(X,'f','W'):.3f}, Standard {a(M,'s','W'):.3f} | all-hit payout {pct(a(X,'f','full')/a(M,'f','full')-1)} | needs, all hit {a(M,'f','need'):.2f} -> {a(X,'f','need'):.2f} | Flex ahead of Standard on {better(M)} -> {better(X)} | with a 25% boost {better(M,'fb','sb')} -> {better(X,'fb','sb')} | Flex over even {sum(M[k]['f']['W']>1 for k in q)} -> {sum(X[k]['f']['W']>1 for k in q)}")
  w=[k for k in S if 'say' in M[k]];print('FX words on the main slip that changed: Standard',sum(M[k]['say']!=X[k]['say'] for k in w),'Flex',sum(M[k]['say1']!=X[k]['say1'] for k in w),'of',len(w),'| "better deal" flips',sum((re.search(r'(\w+) is the better deal',M[k][s][2]) or [0,0])[1]!=(re.search(r'(\w+) is the better deal',X[k][s][2]) or [0,0])[1] for k in w for s in('say','say1')))
  for k in sorted(x for x in M if x.startswith('custom')):
    A,B=M[k],X.get(k,{});same=set(A)&set(B);print('FX',k,f'stops {len(A)} -> {len(B)}, shared {len(same)}, same stop but other picks {sum(A[t]["L"]!=B[t]["L"] for t in same)}',(f"top of the payout slider {max(map(float,A)):g}x -> {max(map(float,B)):g}x" if k.endswith('|p') and A and B else ''))
if FILE:print('FX done');sys.exit()
# the saved slips
from common import unlock
subprocess.check_call(['git','fetch','-q','--depth','1','origin','history']);z=zipfile.ZipFile(io.BytesIO(unlock(json.loads(g('show','FETCH_HEAD:history.json')))));sl=json.loads(z.read('log/slips.json'));sl=sl if isinstance(sl,list) else [x for v in sl.values() for x in v]
def fl(s,b4,full):
  R_=[l.get('r') for l in s['legs']]
  if not all(R_) or any(r not in('won','lost') for r in R_):return None
  n=len(R_);x=R_.count('lost');F={3:(3.25,1.09),4:(b4,1.4),5:(10,2.5)}[n]
  if x>1:return 0
  b=F[x]
  for l in s['legs']:
    if l['r']=='won':b*=l['x'] if full or not x else min(1,l['x'])
  return 2*b
print('\nFX == saved slips, every leg won or lost, $2 each, simulated ==')
main=[dict(s,size=len(s['legs'])) for s in sl if s.get('size') in(3,4,5,303,304,305,302,603,604,605,103,104,105) and len(s['legs']) in(3,4,5) and s['res']];print('FX main slips, shuffles and Price + Hot together; one good leg can sit in many of them')
for sp in('nfl','nba'):
  for n in(3,4,5):
    q=[s for s in main if s['sport']==sp and s['size']==n and fl(s,6,0) is not None];c=[s for s in q if len({l.get('g') or l['t'] for l in s['legs']})==n]
    if not q:continue
    t=lambda Q,b,f:sum(fl(s,b,f) for s in Q);b=[s for s in q if any(l['x']>1 for l in s['legs'])]
    print(f"FX {sp} {n} legs: {len(q)} slips, {2*len(q)} bet | all hit {sum(all(l['r']=='won' for l in s['legs']) for s in q)}, missed one {sum(sum(l['r']=='lost' for l in s['legs'])==1 for s in q)} | Standard back {sum(s['ret'] for s in q):.0f} | Flex back now {t(q,6,0):.0f}, base {t(q,7.2,0):.0f}, miss {t(q,6,1):.0f}, both {t(q,7.2,1):.0f} | slips with a leg over 1x {len(b)}")
print('FX done')
