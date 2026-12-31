"""Opens the saved injury looks. Only here, in the private project: the key is INJ_KEY and is never in the public one."""
import base64,gzip,json,os
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey,X25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
def opener(key=None):
  k=X25519PrivateKey.from_private_bytes(base64.b64decode(key or os.environ['INJ_KEY'],validate=True));me=k.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw);d=lambda x:base64.b64decode(x,validate=True)
  def go(name,b):  # name: where it was found. A file under another name does not open
    o=json.loads(b);once=d(o['once'])
    if o['v']!=2:raise ValueError('not a lock we know')
    K=HKDF(hashes.SHA256(),32,None,b'prop-board injury look 2'+once+me).derive(k.exchange(X25519PublicKey.from_public_bytes(once)));g=AESGCM(K).decrypt(d(o['iv']),d(o['data']),name.encode());n=int.from_bytes(g[:4],'big');return json.loads(gzip.decompress(g[4:4+n]))
  return go
