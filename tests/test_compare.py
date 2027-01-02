"""Slip comparison: numbers worked out again here from the board alone, settings left as they were, Flex never on Standard's payouts, plain words when nothing is ahead. Made-up boards. python tests/test_compare.py. ENGINE=webkit or chromium, EXE=path."""
import os,sys,re
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'test_podstatus.py')).read();a,b=s.split("  TON='2027",1)
a=re.sub(r"# the list of games\n.*?# the page\n",'',a,flags=re.S).replace("o=dict(t=' '.join(q.inner_text('#pd').split()),k=[E(\"gamesday('nfl').k\"),E(\"gamesday('nba').k\")],e=E('empty_()'),","o=dict(r=run(q,E),").replace("  def see(","  run=None\n  def see(").replace("then=None):","then=None):\n    global run_",1).replace("def see(B,","def see(run,B,",1)
B_='''  import math,random,json as J
  M='2026-12-31T20:00:00Z';W='2026-12-31T21:00:00Z';SH=os.environ.get('SHOTS');TT=[f'2027-01-01T0{1+i//2}:{"30" if i%2 else "00"}:00Z' for i in range(7)];TMS=['ATL@BOS','CHI@MIA','DAL@PHX','DEN@UTAH','NY@ORL','LAC@SAC','MIN@POR'];FIRST='Alan Ben Carl Dave Evan Frank Greg Hank Ian Jack Kyle Liam Mark Nate Owen'.split();LAST='Archer Baker Cooper Dixon Ellis Foster Grant Hayes Irwin Jensen Keller Lawson Mercer Nolan Osborn'.split()
  def mk(seed,lift=0,games=7,team=False):
    g=random.Random(seed);R=[];n=0
    for i in range(games):
      for j in range(6):
        for m in g.sample(['Points','Rebounds','Assists','Threes made','Pts + reb','Pts + ast'],2):
          f=round(g.uniform(.44,.58),3);v=g.uniform(.88,.985)+lift;w=g.uniform(.88,.985)+lift;r=row(f'{FIRST[(i*6+j)%15]} {LAST[(i*4+j*3)%15]}',TMS[i],TT[i],m=m);r.update(id_=n,f=f,om=round(v*.5373/f,3),um=round(w*.5373/(1-f),3),d='2026-12-31',gi=i,rk=g.randint(1,30),lg=[g.randint(2,9) for _ in range(10)]);r.pop('id_');R.append(r);n+=1
      if team:x=row(TMS[i].split('@')[0],TMS[i],TT[i],True);x.update(f=.6,om=.99,um=None,d='2026-12-31');R.append(x)
    return board(M,sport(),sport([gm(k,t) for k,t in zip(TMS[:games],TT)],R,star('2026-12-31')))
  ST={3:6.5,4:12,5:20};FL={3:(3.25,1.09),4:(7.2,1.4),5:(10,2.5)}
  def mine(L,z,fx,dn=0):  # the same numbers, worked out here
    q=[(f if s=='o' else 1-f)-dn for f,s,_ in L];m=[x for *_,x in L];p=math.prod(q);full=(FL[z][0] if fx else ST[z])*math.prod(m)
    if not fx:return p,full,1/p,p*full,0,0
    pm=back=0
    for i in range(z):
      a=math.prod(q[:i]+q[i+1:])*(1-q[i]);y=FL[z][1]*math.prod(min(1,x) for k,x in enumerate(m) if k!=i);pm+=a;back+=a*y
    return p,full,(1-back)/p,p*full+back,pm,back/pm
  RD="JSON.stringify(cmpset(%s).map(t=>({sd:t.sd,C:t.C.map(c=>c.w?{z:c.z,L:c.L.map(x=>[x.d.f,x.s,mu(x.d,x.s)]),g:c.L.map(x=>x.d.g),w:[c.w.p,c.w.full,c.w.need,c.w.W,c.w.pm,c.w.miss],lo:c.lo}:{z:c.z,no:c.no||0})})))"
  def go(q,E):
    o={};E("S.pg='slip';draw(1)");snap="JSON.stringify([S.side,S.oo,S.ov,S.sz,S.fx,S.own,S.bo,localStorage.getItem('propboard3'),cur().map(x=>x.d.id+x.s)])";o['before']=E(snap);legs=q.inner_text('#legs');o['shut']=E("$('cmpb').innerHTML");q.click('#cmp summary');__import__('time').sleep(.4);o['after']=E(snap);o['same']=legs==q.inner_text('#legs');o['t']=' '.join(q.inner_text('#cmp').split());o['n']=J.loads(E(RD%0));o['nf']=J.loads(E(RD%1));o['again']=E(snap)
    if SH and shot_:q.add_style_tag(content='nav,#jp,.tabs,#mb{position:static!important}[style*=fixed]{position:static!important}');E("[...document.querySelectorAll('*')].forEach(e=>{if(['fixed','sticky'].includes(getComputedStyle(e).position))e.style.visibility='hidden'})");E("$('cmp').style.cssText='padding:4px 16px 16px;margin:0;background:var(--bg)'");q.locator('#cmp').screenshot(path=f'{SH}/{shot_}.png')
    E("S.fx='1';slip()");o['tf']=' '.join(q.inner_text('#cmp').split())
    if SH and shot_:q.locator('#cmp').screenshot(path=f'{SH}/{shot_}_flex.png')
    E("S.fx='';S.bo='20';slip()");o['tb']=' '.join(q.inner_text('#cmp').split());E("S.bo='';slip()")
    o['vis']=[]
    for k in("S.sp='nfl';sides()","S.sp='nba';sides();S.both=true","S.both=false;AP='pp'"):E(k+";cmpdraw()");o['vis'].append(E("$('cmp').hidden"))
    E("AP='ud'");return o
  UN=[0,0];shot_='';up_=lambda x:math.ceil(x*10-1e-9)/10
  tot=0
  for nm,lift,shot in(('ordinary prices',0,'compare'),('low prices',-.06,'compare_low'),('a little ahead',.012,'compare_even'),('high prices',.09,'')):
    for seed in((3,) if shot else (3,4,5)):
      shot_=shot;o=see(go,mk(seed,lift),W,sp='nba');r=o['r'];wrong=[]
      for fx,N in((0,r['n']),(1,r['nf'])):
        for t in N:
          for c in t['C']:
            tot+=1;w=mine(c['L'],c['z'],fx);l=mine(c['L'],c['z'],fx,.01)[3]
            if any(abs(x-y)>1e-6*max(1,abs(y)) for x,y in zip(c['w'][:4] if not fx else c['w'],w)) or abs(c['lo']-l)>1e-6:wrong.append((fx,c['z'],c['w'],w,c['lo'],l))
            if t['sd']=='b' and not fx:UN[any(x[1]=='u' for x in c['L'])]+=1
            if len(set(c['g']))!=c['z'] or t['sd']=='o' and any(x[1]=='u' for x in c['L']):wrong.append('legs')
      ck(f'{nm}: every number the same when worked out apart',not wrong,wrong);ck(f'{nm}: settings, saved settings and slip as before',r['before']==r['after']==r['again'] and r['same'] and r['shut']=='',(r['before'],r['after']))
      A=[c for t in r['n'] for c in t['C']];a=any(c['w'][3]>1 for c in A);l=any(c['lo']>1 for c in A);w='None of these looks like a good bet right now' if not a else 'None of these is clearly ahead' if not l else 'a little ahead by our estimate, even if'
      ck(f'{nm}: says it plainly ({w[:32]})',w in r['t'] and (lift<=.0 and nm!='low prices' or nm!='low prices' or not a),r['t'][:400]);ck(f'{nm}: limits stay on the page',all(k in r['t'] for k in('Estimated prices.','It also assumes everyone plays.','about 1 percentage point high','our estimate',"not Underdog's checkout",'Go by the total in Underdog','treats each leg as separate','Most slips lose',"doesn't change your settings",'Estimated gain/loss',"If each leg's chance is 1 percentage point lower",'Standard entries only')) and 'Estimated return' not in r['t'] and r['t'].index('Estimated prices.')<r['t'].index('Estimated payout')<r['t'].index('Estimated gain/loss'),r['t'])
      ck(f'{nm}: with Flex picked it stays Standard and says it does not apply',"You have Flex picked, and these numbers don't apply to it" in r['tf'] and 'Miss just one' not in r['tf'] and re.sub(r" You have Flex picked.*?to it\\.",'',r['tf'])==re.sub(r" Flex pays differently and isn't shown\\.",'',r['t']),r['tf'][:900]);ck(f'{nm}: the Flex sums kept in staging never use Standard payouts',all(abs(x['w'][1]/y['w'][1]-FL[x['z']][0]/ST[x['z']])<1e-6 for t,u in zip(r['nf'],r['n']) for x,y in zip(t['C'],u['C'])));ck(f'{nm}: a boost is not counted and said',"boost isn't counted" in r['tb'] and re.sub(r" Your boost.*?here\\.",'',r['tb'])==r['t'],r['tb'][-300:])
      ck(f'{nm}: only NBA on Underdog, one sport',r['vis']==[True,True,True],r['vis']);ck(f'{nm}: nothing off on the page',not o['er'] and o['w']<=390 and not re.search('NaN|undefined|Infinity',r['t']+r['tf']),(o['er'],o['w']))
  shot_='';o=see(go,mk(3,0,games=4),W,sp='nba');r=o['r'];ck('four games: 5 legs would share one, so it is not checked, never a made-up number','Not checked' in r['t'] and all(c.get('no') or not c.get('w') for t in r['n'] for c in t['C'] if c['z']==5) and not o['er'],r['t'][:500])
  o=see(go,mk(3,0,games=1),W,sp='nba');ck('one game: says there is not enough','Not enough games to compare' in o['r']['t'] or 'Not checked' in o['r']['t'],o['r']['t'][:300])
  o=see(go,mk(3,0,team=True),W,sp='nba');ck('with game bets: marked as at most',not o['er'] and (('\\u2264' in o['r']['t'])==('Game bets can pay less' in o['r']['t'])),o['r']['t'][:300])
  ck('unders really get into Overs + unders',UN[1]>=UN[0]*2,UN);print('slips worked out twice',tot);b.close()
finally:srv.kill()
print(f'COMPARE TESTS {n} failed {bad}');sys.exit(bool(bad))
'''
a=a.replace("\n    global run_","").replace("  run=None\n","")
exec(compile(a+B_,'compare','exec'))
