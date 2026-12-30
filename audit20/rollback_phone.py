"""Going back on the phone: live page, update, save slips and real checkout amounts on the fixed page by tapping through its own form code, back to the live page, close and reopen, forward again. Also every mix of page and board."""
import re
src=open('/home/claude/fx/fourtest.py').read();a=src.index("  def start(sp,page='old'");exec(src[:src.index("  w=''") if 0 else src.index("  for page in('old','new'):")].replace('8993','8994').replace("return r.fulfill(body=PAGE['old']","return r.fulfill(body=PAGE['old']")+'''
  M="JSON.stringify(MYS)";PH="localStorage.getItem('pbslips')"
  def shown(f):  # My slips as written on the screen
    f.E("(()=>{S.v='picks';S.pg='slip';draw(1);return 1})()");return f.E("(()=>{myslips();return document.getElementById('myl').innerText})()")
  BO=json.load(open('/home/claude/fx/rb_boards.json'));BAT='2026-12-27T15:00:00Z'
  for sp in('nba','nfl'):
    D,at=B[sp];print('=== phone,',sp);f,my=start(sp,'old');f.E("(()=>{S.card=cur().slice(0,2).map(x=>[x.d.id,x.s]);keep();return 1})()")
    OB=enc(D,at,'a'*12);NB=enc({**D,'zz':1},at,'b'*12)
    f.st.update(html=PAGE['new'],board=NB);f.refresh();say('updated, the two slips saved on the live version are there',f.ver()=='new' and f.E(PH)==json.loads(my)[0])
    # save one on the fixed page: the same call its Save button makes, with a slip where a tie could change the payout
    q=re.search(r"const fx=!!\\(S\\.fx&&FLEX\\[L\\.length\\]\\),en=worth\\(L,fx,boost\\(\\)\\);MYS\\.push\\(\\{.*?\\}\\);if\\(!mysave\\(\\)\\)",PAGE['new'],re.S)[0]
    save="(()=>{const L=cur(),a=3,w=14.55;"+q+"return 'no';return 'yes'})()"
    say('a slip and what checkout paid saved on the fixed version',f.E(save)=='yes' and len(json.loads(f.E(PH)))==3);f.E("(()=>{MYS[2].tie=1;mysave();draw(1);return 1})()")
    three=f.E(PH);st0=f.E("JSON.stringify([S.sp,S.sz,S.side,S.bt,S.bo,S.fx||'',S.card,S.g])");lk=f.E(LK);txt=shown(f)
    for how in('refresh','closed and reopened'):
      f.st.update(html=PAGE['old'],board=OB)
      if how=='refresh':f.refresh()
      else:f.g.close();f.open()
      say(f'back to the live version ({how}): all three slips and checkout amounts letter for letter',f.ver()=='old' and f.E(PH)==three and f.E(M)==three)
      s=shown(f);say('   My slips shows all three with the amounts',all(x in s for x in('$14.55','$12.36','$23.27')) and s.count('Checkout paid')==3 and 'undefined' not in s and 'NaN' not in s)
      say('   size, bet, boost, games, Your picks the same',f.E("JSON.stringify([S.sp,S.sz,S.side,S.bt,S.bo,S.fx||'',S.card,S.g])")==st0)
      if how=='refresh':say('   the lock stays on the same man and game',f.E(LK)==lk and lk!='[]',f.E(LK))
      say('   the slip has its legs, no page errors',f.E('cur().length')==3 and not f.er,f.er[:2])
    f.E("(()=>{MYS=MYS.filter(m=>m.at!=1767000000001);mysave();return 1})()");two=f.E(PH)
    f.st.update(html=PAGE['new'],board=NB);f.refresh();say('forward again: what he removed on the live version stays removed, the rest the same',f.E(PH)==two and f.E(M)==two and len(json.loads(two))==2);say('   no page errors',not f.er,f.er[:2]);f.c.close()
    for pg,bd in(('old','new'),('new','old')):
      f=setup(BO[bd],BAT,sp,page=pg);r={}
      for v in('Picks','Lines','Games','Trends','Injuries','Record'):
        f.g.evaluate("v=>[...document.querySelectorAll('#nav button')].find(b=>b.textContent.trim()==v).click()",v);f.g.clock.run_for(300);t=f.g.inner_text('body');r[v]=len(t)>200 and not re.search(r'\\bNaN\\b|undefined|\\[object',t)
      say(f"{'live' if pg=='old' else 'fixed'} page on a board from the {'live' if bd=='old' else 'fixed'} engine: every tab draws",len(r)==6 and all(r.values()) and not f.er,[r,f.er[:2]]);f.c.close()
finally:srv.kill()
print('ROLLBACK PHONE RESULT','PASS' if not bad else f'{bad} FAILED')
''')
