p='/tmp/nav/index.html';s=open('/tmp/pre_card.html').read()
def r(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]);s=s.replace(a,b)
PC='<b class="lp nw" aria-hidden="true">${pc(fs(x.d,x.s))}</b>'
big='''<div class="big" aria-live="polite"><div><div class="num" id="od"></div><small>estimated chance to hit</small></div><div><div class="num" id="pa"></div><small id="pn"></small></div></div>'''
r(big+'\n<div class="tk">','<div class="tk">')
r('<div class="tk"><div class="hd"><b id="tt"></b><button class="ghost" id="shf">','<div class="tk"><div class="hd"><b id="tt"></b>@@<button class="ghost" id="shf">')
i=s.index('<b id="tt"></b>@@')+15;j=s.index('</button>',i)+9;shf=s[i+2:j];s=s[:i]+s[j:]
r('<div id="sb"></div><button class="ghost" id="rs" hidden></button><div id="legs"></div><div id="tf"></div></div>',
  big.replace('<div><div class="num" id="od">','<div><div class="num nw" id="odp" aria-hidden="true" hidden></div><div class="num" id="od">')+'<div id="sb"></div><div id="legs"></div><div class="act" id="act">'+shf+'<button class="ghost nw" id="rv" aria-pressed="false">Review slip</button></div><button class="ghost" id="rs" hidden></button><div id="tf"></div></div>')
r('<div class="bet"><label for="bt">','<details class="bb" id="bb"><summary><svg class="sv" viewBox="0 0 24 24" aria-hidden="true"><path d="M13 3L5 14h6l-1 7 8-11h-6z"/></svg><b class="nw">Bet, boost and Flex</b><span class="nw" id="bbs"></span><svg class="sv c" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 9l7 7 7-7"/></svg></summary><div class="bet"><label for="bt">')
r('Go by the slip total.</p><p id="vd"></p>','Go by the slip total.</p></details><p id="vd"></p>')
r("""<b role="button" tabindex="0">${esc(x.d.p)}</b><span>${nm(x)}${S.sp=='nfl'?`<button class="tg""","""<b role="button" tabindex="0">${esc(x.d.p)}</b>"""+PC+"""<span><strong class="pk">${nm(x)}</strong>${S.sp=='nfl'?`<button class="tg""")
r("""<i>i</i></button>`:'<br>'}${pc(fs(x.d,x.s))} chance, ${form(x.d,x.s)}${x.d.nc?', '+x.d.nc.map(esc).join(' and ')+' could cut in':x.d.bu?', bigger role today':''}${lwarn(x)}""","""<i>i</i></button>`:''}<i class="mo">${pc(fs(x.d,x.s))} chance, ${form(x.d,x.s)}${x.d.nc?', '+x.d.nc.map(esc).join(' and ')+' could cut in':x.d.bu?', bigger role today':''}</i>${lwarn(x)}""")
r("""<b role="button" tabindex="0">${esc(x.d.p)}</b><span>${nm(x)}<br>${pc(fs(x.d,x.s))} chance, ${form(x.d,x.s)}${lwarn(x)}${tnote(x.d,1)}${fewt(x.d)}</span>""","""<b role="button" tabindex="0">${esc(x.d.p)}</b>"""+PC+"""<span><strong class="pk">${nm(x)}</strong><i class="mo">${pc(fs(x.d,x.s))} chance, ${form(x.d,x.s)}</i>${lwarn(x)}${tnote(x.d,1)}${fewt(x.d)}${cb(fs(x.d,x.s))}</span>""")
r("$('od').textContent=k?no?NOCH:'1 in '+Math.round(1/p):'None yet';","$('od').textContent=k?no?NOCH:'1 in '+Math.round(1/p):'None yet';$('odp').hidden=!k||no;$('odp').textContent=k&&!no?p1(p):'';")
r("$('slip').querySelector('.bet').hidden=!k;","$('slip').querySelector('.bet').hidden=!k;$('bb').hidden=$('rv').hidden=!k;$('bbs').textContent=[fx?'Flex':STD,b?usd(b):'',bo?pc(bo)+' boost':''].filter(Boolean).join(', ');$('slip').classList.toggle('rv',RV);$('rv').textContent=RV?'Done':'Review slip';$('rv').setAttribute('aria-pressed',RV);")
r("""`:'';
 {const o=!czon()&&!!S.own[ok()],h=""","""`:'';$('tf').hidden=!b||!e;
 {const o=!czon()&&!!S.own[ok()],h=""")
r("function slip(){if(","let RV=false; // Review slip: Swap, remove, last 10 and the notes\nfunction slip(){if(")
r("if(b.id=='shf'&&czon())","if(b.id=='rv'){RV=!RV;return slip()}if(b.id=='shf'&&czon())")
open(p,'w').write(s)
