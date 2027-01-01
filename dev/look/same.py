import sys,json;src=open('/tmp/navmock/shot.py').read().split("  for w,h,dark in(")[0]
exec(src.replace("def opn(w,h,dark,inset=(59,34)):","def opn(w,h,dark,inset=(59,34),f='test'):").replace("file:///tmp/navmock/test.html","file:///tmp/navmock/'+f+'.html")+"""
  T='2027-01-01T16:00:00Z';bad=n=0
  for f in('old','test'):
    pass
  def states(f):
    c=b.new_context(viewport=dict(width=393,height=852),timezone_id='America/Chicago');q=c.new_page();q.er=[];q.on('pageerror',lambda e:q.er.append(str(e)));q.route('**/*',lambda r:r.continue_() if r.request.url[:4]=='file' else r.abort());q.clock.install(time=T);q.goto(f'file:///tmp/navmock/{f}.html');q.clock.run_for(2000);q.clock.set_fixed_time(T);o={}
    R=q.evaluate('''()=>window.__ev(`(()=>{const O={},t=i=>document.getElementById(i);const norm=E0=>{const e=E0.cloneNode(true);e.querySelectorAll('.nw').forEach(x=>x.remove());const w=document.createTreeWalker(e,4),o=[];while(w.nextNode()){const v=w.currentNode.nodeValue.split(/[^!-~\u00a0-\uffff]+/).filter(Boolean).join(' ');if(v)o.push(v)}return o.sort().join('|')+'@@'+e.textContent.replace(/[^!-~]+/g,'')};
     for(const ap of ['ud'])for(const sp of ['nfl','nba'])for(const ou of ['b','o'])for(const z of [3,4,5])for(const fx of [false,true])for(const pg of ['slip','pd','gy']){S.ap=ap;S.sp=sp;S.v='picks';S.both=false;S.side={...S.side,[sp]:ou};S.sz=z;S.fx=fx;S.pg=pg;S.bt='5';S.bo='';S.own={};draw(1);const k=[sp,ou,z,fx,pg].join();O[k]=norm(document.querySelector('[data-v=picks]'));O[k+' legs']=cur().map(x=>x.d.id+x.s+fs(x.d,x.s)).join('|')+JSON.stringify(worth(cur(),fx?1:0,0)&&[worth(cur(),fx?1:0,0).p,worth(cur(),fx?1:0,0).full])}
     for(const sp of ['nfl','nba'])for(const v of ['injuries','trends','lines','early','record','live'])for(const e of v=='early'?['team','q1','h1']:['']){S.sp=sp;S.v=v;if(e)S.e=e;S.both=false;draw(1);O[sp+v+e]=norm(document.querySelector(v=='live'?'#lone,[data-v=live]':'[data-v='+v+']'))}
     S.v='picks';S.both=true;S.pg='slip';draw(1);O.both=norm(document.querySelector('[data-v=picks]'));S.both=false;S.pg='slip';S.sp='nfl';draw(1);return O})()`)''')
    return R,q.er
  A,e1=states('old');B,e2=states('test');D=[k for k in A if not any(x==y for x,y in zip(A[k].split('@@'),B.get(k,'').split('@@')))];print('SAME CHECK states',len(A),'different',len(D),'errors',e1[:2],e2[:2],'characters read',sum(map(len,A.values())))
  for k in D[:4]:
    x,y=A[k],B.get(k,'');i=next((i for i,(a,c) in enumerate(zip(x,y)) if a!=c),0);print(k,'|',x[max(0,i-60):i+80],'|||',y[max(0,i-60):i+80])
""")
