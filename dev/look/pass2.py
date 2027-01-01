import re
p='/tmp/navmock/skin.css';s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
r("#gs{position:relative}#gs::after{content:\"\";position:absolute;inset:-3px}","")
r("body.nfl{--top:#1f8a3f;","body.nfl{--top:#1e873d;")
r("linear-gradient(#02110866,#020e07b8),var(--tex,none);background-position:center 30%","linear-gradient(#01140899,#011007d1),var(--tex,none);background-position:center 30%;padding-top:calc(8px + env(safe-area-inset-top))!important")
r("linear-gradient(#1a0a0259,#120702b0)","linear-gradient(#1a0a0273,#120702c7)");r("linear-gradient(#1a0a0266,#120702b8)","linear-gradient(#1a0a0273,#120702c7)")
s+="""header .when{margin-top:3px;margin-bottom:0;font-size:14.5px;padding-bottom:0}#topr{margin-bottom:0}#slip{padding-top:0}#slip>.bar{margin-top:9px;min-height:0}#sp button:disabled svg:not(.lk){filter:saturate(.75) brightness(.72) drop-shadow(0 3px 3px #0009);opacity:1}.tk,.bc,.b4,.sb,.gr,.my,.bb,#cz,#topr button,#lall .lg1,.add{background-image:linear-gradient(light-dark(#fff,#ffffff08),light-dark(#f8faf7,#ffffff02))}
"""
open(p,'w').write(s)
p='/tmp/nav/index.html';t=open(p).read()
def g(id,st):
    global t
    t,n=re.subn(r'(<radialGradient id="%s"[^>]*>).*?(</radialGradient>)'%id,lambda m:m.group(1)+''.join(f'<stop{"" if o==0 else f" offset=\"{o}\""} stop-color="{c}"/>' for o,c in st)+m.group(2),t);assert n==1
g('gfb',[(0,'#d28a55'),(.45,'#8f4620'),(1,'#3d1806')]);g('gbb',[(0,'#ffbd72'),(.42,'#f0832c'),(1,'#a23c05')]);g('gwh',[(0,'#ffffff'),(.6,'#e6ebe7'),(1,'#8f9b94')]);g('gpk',[(0,'#6b747b'),(.5,'#2c3236'),(1,'#0b0d0e')])
open(p,'w').write(t)
