src=open('/tmp/navmock/shot.py').read().split("  for w,h,dark in(")[0]
exec(src+"""
  import collections
  JS='''()=>{const lum=c=>{const v=c.map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]},P=s=>{const c=document.createElement('canvas').getContext('2d',{willReadFrequently:true});c.fillStyle=s;c.fillRect(0,0,1,1);return [...c.getImageData(0,0,1,1).data]},bgo=e=>{let L=[];for(let x=e;x;x=x.parentElement){const k=P(getComputedStyle(x).backgroundColor);if(k[3]>0){L.push(k);if(k[3]>250)break}}let o=[255,255,255];for(const k of L.reverse()){const a=k[3]/255;o=o.map((v,i)=>v*(1-a)+k[i]*a)}return o};
   const O={wide:document.documentElement.scrollWidth-innerWidth,small:[],low:[],cut:[]};
   for(const e of document.querySelectorAll('button,input,select,summary')){const r=e.getBoundingClientRect();if(r.width&&e.offsetParent&&!e.classList.contains('tg')&&e.type!='checkbox'&&(r.height<43.5||r.width<43))O.small.push((e.id||e.textContent).slice(0,24)+' '+Math.round(r.width)+'x'+Math.round(r.height))}
   for(const e of document.querySelectorAll('main *,#nav *')){if(!e.offsetParent||![...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim())||e.closest('svg,.vh,canvas,.im,.gc,option,select')||e.closest(':disabled'))continue;const s=getComputedStyle(e),r=e.getBoundingClientRect();if(!r.width||s.clipPath!='none')continue;const a=P(s.color).slice(0,3),g=bgo(e),x=lum(a),y=lum(g),c=(Math.max(x,y)+.05)/(Math.min(x,y)+.05),big=parseFloat(s.fontSize)>=24||parseFloat(s.fontSize)>=18.6&&+s.fontWeight>=700;let op=1;for(let z=e;z;z=z.parentElement)op*=+getComputedStyle(z).opacity;if(op==1&&c<(big?3:4.5))O.low.push(e.textContent.trim().slice(0,22)+' '+c.toFixed(1));if(r.right>innerWidth+1&&!e.closest('#jp,#lz,#sp,.bars,[style*=overflow]'))O.cut.push(e.textContent.trim().slice(0,24))}return O}'''
  bad=collections.Counter();n=0
  for w,h in((320,568),(360,740),(375,667),(390,844),(393,852),(430,932),(440,956),(852,393)):
    for dark in(0,1):
      q=opn(w,h,dark,(59,34) if h>700 else (20,0))
      for sp in('nfl','nba'):
        for v,pg in(('picks','slip'),('picks','two'),('picks','pd'),('picks','gy'),('injuries',''),('trends',''),('lines',''),('early',''),('record',''),('live','')):
          q.evaluate(f"__ev(\\"S.sp='{sp}';S.v='{v}';S.pg='{pg or 'slip'}';S.both=false;draw(1)\\")");q.evaluate(f"__ev(\\"{('S.pg=`slip`;{const R=DATA[S.sp].rows.filter(d=>!d.tm);S.own[ok()]=[R[0],R[1],R[4]].map(d=>[d.id,`o`]);draw(1);delete S.own[ok()]}' if pg=='two' else '0')}\\")");q.wait_for_timeout(60);o=q.evaluate(JS);n+=1
          if o['wide']>0:bad[('WIDE',w,v,o['wide'])]+=1
          for k in('small','low','cut'):
            for x in set(o[k]):bad[(k,v,x if k!='cut' else str(w)+' '+x)]+=1
      if q.er:bad[('ERR',q.er[0])]+=1
      q.context.close()
  print('FIT screens',n,'kinds of trouble',len(bad))
  for k,c in bad.most_common(40):print(c,k)
""")
