"""Is the passcode or a key written anywhere public? Answers are encrypted to one public key, so this log shows nothing."""
import os,subprocess,base64,json,urllib.parse,hashlib,math,string,gzip,io,zipfile
from cryptography.hazmat.primitives import serialization,hashes
from cryptography.hazmat.primitives.asymmetric import padding
P=os.environ['BOARD_PASS'];K=os.environ['PROPLINE_KEY'];pb,kb=P.encode(),K.encode()
def forms(b):return {b,base64.b64encode(b).rstrip(b'='),b.hex().encode(),urllib.parse.quote(b).encode(),json.dumps(b.decode()).strip('"').encode()}
FP=forms(pb);FK=forms(kb);hp=hk=n=0;where=set();SC=[json.dumps(P).encode(),b"'"+pb+b"'",b'"'+pb+b'"',b'='+pb]
l=subprocess.run(['git','-C','/tmp/all','rev-list','--objects','--all'],capture_output=True).stdout.decode(errors='replace').split('\n');name={x[:40]:x[41:] for x in l if x}
c=subprocess.Popen(['git','-C','/tmp/all','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,bufsize=1<<20)
for o in name:
  c.stdin.write(o.encode()+b'\n');c.stdin.flush();h=c.stdout.readline().split()
  if len(h)<3:continue
  b=c.stdout.read(int(h[2]));c.stdout.read(1);n+=1;L=[b]
  if name[o].endswith('.gz'):
    try:L.append(gzip.decompress(b))
    except Exception:pass
  for x in L:
    if any(f in x for f in FP):hp+=1;where.add(name[o][:60]+(' quoted' if any(s in x for s in SC) else ' loose'))
    if any(f in x for f in FK):hk+=1;where.add('KEY '+name[o][:60])
cl=sum(k for k,s in((26,string.ascii_lowercase),(26,string.ascii_uppercase),(10,string.digits),(33,string.punctuation+' ')) if any(z in s for z in P))
r=dict(objects=n,passcode_objects=hp,key_objects=hk,where=sorted(where)[:8],length=len(P),classes=cl,upper_bits=round(len(P)*math.log2(max(cl,2))),letters_only=P.isalpha(),digits_only=P.isdigit(),words=len(P.replace('-',' ').replace('_',' ').split()),distinct=len(set(P)))
k=serialization.load_pem_public_key(open('pub.pem','rb').read());j=json.dumps(r).encode();print('SEC objects looked at',n);[print('SECRESULT',base64.b64encode(k.encrypt(j[i:i+300],padding.OAEP(padding.MGF1(hashes.SHA256()),hashes.SHA256(),None))).decode()) for i in range(0,len(j),300)]
