"""Prices in words: the featured pick says what his own card says, what a slip has to pay comes before any other number, Record makes no promise about a count. Made-up boards. python tests/test_prices.py [index.html]. ENGINE=webkit or chromium, EXE=path."""
import os,sys,re
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'test_podstatus.py')).read();a,b=s.split("  TON='2027",1)
a=re.sub(r"# the list of games\n.*?# the page\n",'',a,flags=re.S).replace("o=dict(t=' '.join(q.inner_text('#pd').split()),k=[E(\"gamesday('nfl').k\"),E(\"gamesday('nba').k\")],e=E('empty_()'),","o=dict(r=run(q,E),").replace("  def see(","  run=None\n  def see(").replace("def see(B,now,","def see(run,B,now,")
B_='''  T,U,V='2027-01-01T01:00:00Z','2027-01-01T01:30:00Z','2027-01-01T02:00:00Z';M='2026-12-31T14:56:00Z';W='2026-12-31T16:00:00Z';SH=os.environ.get('SHOTS')
  R=lambda p,g,t,f,om,**k:dict(row(p,g,t),f=f,om=om,d='2026-12-31',**k);GS=[gm('AA@BB',T),gm('CC@DD',U),gm('EE@FF',V)]
  # the featured pick against his own card
  def feat(f,x,now=None,m='Points'):
    P=dict(pick(T,'2026-12-31'),f=f,x=x);return board(M,sport(),sport(GS,[R('Some Man','AA@BB',T,f,now or x)],star('2026-12-31',cur=P,on=True)))
  def rd(q,E):
    t=' '.join(q.inner_text('#pd').split());c=E("(()=>{card(DATA.nba.rows[0],'o');return document.querySelector('#pcd').innerText})()");return t,' '.join(c.split())
  for f,x,w in((.61,1.48/1.87,'a bit low'),(.60,.80/1.0,'low. In'),(.62,.97,'Good price'),(.61,.875,None)):
    for both in(False,True):
      B=feat(f,x)
      if both:B[0]['sports']['nfl']=sport([gm('GG@HH',T)],[R('Foot Man','GG@HH',T,f,x)],star('2026-12-31',cur=dict(pick(T,'2026-12-31'),f=f,x=x,p='Foot Man',g='GG@HH',t='GG',o='HH'),on=True))
      o=see(rd,B,W,sp='nba',both=both,shot=None);t,c=o['r'];need=re.search(r'(\\d+)% needed in a 4 pick',c) or re.search(r'(\\d+)%\\s*NEEDED IN A 4 PICK',c,re.I);kind=lambda z:'low' if 'price is' in z and 'low.' in z else 'near' if 'Close to a fair price' in z else 'good' if 'Good price' in z else '?'
      ck(f"featured {f} at {x*1.87:.2f}x{', both sports' if both else ''}: same need and same word as his card, payout marked estimated",need and f'{need[1]}% needed' in t.replace('NEEDED','needed') and kind(t)==kind(c)!='?' and 'est. payout' in t.lower() and (not w or w in t) and not o['er'] and o['w']<=390,(t,c[:400],o['er'],o['w']))
  o=see(rd,feat(.61,1.48/1.87),W,sp='nba',shot=None);ck('the case he saw: 61% chance, 68% needed, 1.48x',all(k in o['r'][0] for k in('61%','68%','1.48x','Careful: the price is a bit low. In a 4 pick it needs 68%')),o['r'][0])
  o=see(lambda q,E:' '.join(q.inner_text('#pd').split()),feat(.61,1.48/1.87,1.40/1.87),W,sp='nba');ck('a price that moved is said, with its own need','about 1.40x now, which needs 72%' in o['r'],o['r'])
  # the guide on its own: never a pass number under the break-even
  def many(q,E):return E("(()=>{let bad=0,n=0;for(let f=1.5;f<40;f+=.37)for(let k=.6;k<1.6;k+=.043){const need=f*k,t=guide(f,need,0,0),a=t.match(/has to pay ([\\\\d.]+)x/)[1],u=t.match(/Under ([\\\\d.]+)x/);n++;if(a!=up(need)||u&&+u[1]<+a||(f<need-.005)!=/against you/.test(t)||u||(t.match(/[\\\\d.]+x/g)||[]).some(x=>parseFloat(x)<parseFloat(a)&&!/against you/.test(t)))bad++}return[n,bad]})()")
  # a real slip: two legs from one game, shows 6.83x at most, has to pay 8.3x
  p3=(1/8.25)**(1/3);x3=(6.83/6.5)**(1/3)
  L=[R('Alpha Man','AA@BB',T,p3,x3),dict(R('Bravo Man','AA@BB',T,p3,x3,),m='Rebounds',t='BB',o='AA',hm=1),dict(R('Carl Man','CC@DD',U,p3,x3),m='Assists')]
  def slip(q,E):
    r=many(q,E);v={}
    for bo in(0,25):
      for fx in('','1'):
        E(f"S.pg='slip';S.own[ok()]=DATA.nba.rows.slice(0,3).map(d=>[d.id,'o']);S.fx={'1' if fx else '0'};S.bo={bo};draw(1);slip()");v[bo,fx]=' '.join(q.inner_text('#slip').split()),E('$("vd").textContent'),E('$("pn").textContent'),E('(()=>{const w=worth(cur(),S.fx?1:0,boost());return[w.full,w.need]})()')
    E("S.bo=0;S.fx=0;draw(1);slip()")
    if SH:q.locator('#slip').screenshot(path=SH+'/slip.png')
    return r,v
  o=see(slip,board(M,sport(),sport(GS,L,star('2026-12-31'))),W,sp='nba');(cnt,wrong),v=o['r'];ck(f'{cnt} payouts against needs: break-even always first, no pass number under it',not wrong,wrong);print(v[0,''][1:]);t,vd,pn,(full,need)=v[0,'']
  ck('the slip he saw: the break-even leads, no lower pass number',vd.startswith('To break even at our estimated chance it has to pay') and 'against you' in vd and 'Pass if' not in vd and 'ormal price' not in vd and 'to break even' in pn,(vd,pn,full,need))
  ck('nothing off on the page',not o['er'] and o['w']<=390,(o['er'],o['w']))
  rec=lambda q,E:' '.join((E("S.v='record';draw(1);document.querySelector('main')?.innerText||document.body.innerText")).split())
  o=see(rec,board(M,sport(),sport(GS,L,star('2026-12-31'))),W,sp='nba');ck('Record opens',not o['er'],o)
  src=open(IDX).read();ck('Record: new heading, no count called enough','Performance by strategy' in src and not re.search(r'What is working|before trusting it|50 or more of each|before it means much',src))
  ck('no words left anywhere that name a payout to pass at other than the break-even',not re.search(r'pass there|pass under \$|worse than usual|bigger cut than usual|of fair|fair payout|charging extra|\*\.9\)\}x',src),re.findall(r'.{30}(?:pass there|pass under \$|worse than usual|bigger cut than usual|of fair|fair payout|charging extra|\*\.9\)\}x).{30}',src)[:5])
  b.close()
finally:srv.kill()
print(f'PRICE WORD TESTS {n} failed {bad}');sys.exit(bool(bad))
'''
exec(compile(a+B_,'words','exec'))
