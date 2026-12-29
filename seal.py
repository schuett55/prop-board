"""zip /tmp/out, encrypt it for the one key in export_pub.pem, cut into pieces"""
import os,sys,shutil,json,base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import serialization,hashes
from cryptography.hazmat.primitives.asymmetric import padding
f=shutil.make_archive('/tmp/all','zip','/tmp/out');K=AESGCM.generate_key(256);p=serialization.load_pem_public_key(open('export_pub.pem','rb').read())
os.makedirs('/tmp/sealed',exist_ok=True);D=open(f,'rb').read();N=40_000_000;n=0
for i in range(0,len(D),N):iv=os.urandom(12);open(f'/tmp/sealed/{n:03d}.bin','wb').write(iv+AESGCM(K).encrypt(iv,D[i:i+N],None));n+=1
json.dump(dict(key=base64.b64encode(p.encrypt(K,padding.OAEP(padding.MGF1(hashes.SHA256()),hashes.SHA256(),None))).decode(),n=n,size=len(D)),open('/tmp/sealed/key.json','w'));print('SEALED',n,'pieces, MB',round(len(D)/1e6,1))
