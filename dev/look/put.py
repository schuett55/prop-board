import json,re
T=json.load(open('/tmp/navmock/tex.json'));g=open('/tmp/navmock/grain.txt').read();css=open('/tmp/navmock/skin.css').read().replace('@NFL@',T['nfl']).replace('@NBA@',T['nba']).replace('@GRAIN@',g).strip()
p='/tmp/nav/index.html';s=open(p).read();assert s.count('<style id="look">')==1;s=re.sub(r'<style id="look">.*?</style>\n',lambda m:'<style id="look">\n'+css+'\n</style>\n',s,count=1,flags=re.S);open(p,'w').write(s);print(len(s)//1024,'KB')
