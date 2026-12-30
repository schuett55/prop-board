"""Is the page that is up right now main's page, and does the board name the same version? Read only."""
import hashlib,json,re,sys
m=open('/tmp/main.html').read();l=open('/tmp/live.html').read();v=hashlib.sha256(m.encode()).hexdigest()[:12];b=json.load(open('/tmp/board.json'));ok=l==m.replace("VER='PAGEVER'",f"VER='{v}'") and b.get('ver')==v
print('LIVE page is main:',l==m.replace("VER='PAGEVER'",f"VER='{v}'"),'| board names it:',b.get('ver')==v,'| board from',b.get('at'),'|',re.search(r'CZSP=\{[^}]*\}',l)[0]);print('LIVE RESULT','PASS' if ok else 'FAIL');sys.exit(not ok)
