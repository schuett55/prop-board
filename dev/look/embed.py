import base64,re
p='/home/claude/out/nav/index.html';s=open(p).read();D='/tmp/fonts/node_modules/@fontsource/'
W=[('Barlow','barlow',w,'normal') for w in(400,500,600)]+[('Barlow Condensed','barlow-condensed',600,'normal'),('Barlow Condensed','barlow-condensed',700,'normal'),('Barlow Condensed','barlow-condensed',800,'italic')]
css=''.join(f"@font-face{{font-family:'{f}';font-weight:{w};font-style:{st};src:url(data:font/woff2;base64,{base64.b64encode(open(f'{D}{d}/files/{d}-latin-{w}-{st}.woff2','rb').read()).decode()})}}" for f,d,w,st in W)
s,n=re.subn(r'<link[^>]*fonts\.googleapis\.com/css2[^>]*>',lambda m:'<style>'+css+'</style>',s);print('links replaced',n,len(s)//1024,'KB');open(p,'w').write(s)
