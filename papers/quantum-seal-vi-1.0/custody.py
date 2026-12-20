"""Disposable functional tests. All roles coexist in a simulator, with no physical isolation.
No file input, key storage, login, remote service, or real authorization. Do not deploy.
"""
import os,json,hashlib,collections
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from cryptography.hazmat.primitives.keywrap import aes_key_wrap,aes_key_unwrap,InvalidUnwrap
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature,InvalidTag
from witness import accepted,N,L,LEV,points
D=b'QS-VI / synthetic trial only / v1'
def blob(v):return json.dumps(v,separators=(',',':'),sort_keys=True).encode('ascii')
def key():return AESGCM.generate_key(bit_length=256)
@dataclass(frozen=True,repr=False)
class Data:
 nonce:bytes
 enc:bytes
 wrap:bytes
 @property
 def label(self):return hashlib.sha256(D+self.nonce+self.wrap+self.enc).hexdigest()
def make(a,b,text):
 k=key();n=os.urandom(12)
 return Data(n,AESGCM(k).encrypt(n,text,D),aes_key_wrap(b,aes_key_wrap(a,k)))
def two(d,a,b):
 if a is None or b is None:return None
 try:
  k=aes_key_unwrap(a,aes_key_unwrap(b,d.wrap))
  return AESGCM(k).decrypt(d.nonce,d.enc,D)
 except (InvalidTag,InvalidUnwrap):return None
def frame(oid,attempt,h):
 return blob(dict(domain=D.hex(),session=attempt.hex(),object=oid,histogram=h,groups=N,threshold=LEV,
                  weights=points.tolist(),units=L,mode='LOCAL_SIMULATION_ONLY'))
@dataclass(frozen=True)
class Ticket:
 hist:tuple
 signature:bytes
def issue(sk,d,attempt,c):
 # This is a trusted simulated referee. There is no origin or isolation check.
 h=tuple(map(int,c))
 if not accepted(h):return None
 return Ticket(h,sk.sign(frame(d.label,attempt,h)))
class Custodian:
 def __init__(self,vk):
  self.vk=vk;self.spent=set()
 def test_only(self,d,a,b,attempt,ticket):
  if ticket is None or a is None or b is None or attempt in self.spent or not accepted(ticket.hist):return None
  try:self.vk.verify(ticket.signature,frame(d.label,attempt,ticket.hist))
  except InvalidSignature:return None
  self.spent.add(attempt)
  return two(d,a,b)
def main():
 sk=Ed25519PrivateKey.generate();store=Custodian(sk.public_key())
 w=json.loads(Path('witness.json').read_text());P=np.array(w['score_laws']);C=np.array(w['classical'])
 p=494659/600000;rng=np.random.default_rng(612189);total=collections.Counter()
 for i in range(512):
  plain=os.urandom([0,1,15,16,17,1023,4096,65535][i%8]);a=key();b=key()
  d=make(a,b,plain);challenge=os.urandom(32)
  # Samples are offline iid draws from exact count distributions. No network credentials.
  ticket=issue(sk,d,challenge,rng.multinomial(N,(1-p)*P[0]+p*P[1]))
  direct=issue(sk,d,challenge,rng.multinomial(N,C))
  assert ticket is not None and direct is None
  total['v_fit_issued']+=1;total['classical_held']+=1
  for name,test in [
    ('two_key_control',two(d,a,b)==plain),
    ('a_absent',store.test_only(d,None,b,challenge,ticket) is None),
    ('b_absent',store.test_only(d,a,None,challenge,ticket) is None),
    ('no_ticket',store.test_only(d,a,b,challenge,None) is None),
    ('fresh_challenge_needed',store.test_only(d,a,b,os.urandom(32),ticket) is None),
    ('different_object',store.test_only(make(a,b,plain),a,b,challenge,ticket) is None),
    ('issued_once',store.test_only(d,a,b,challenge,ticket)==plain),
    ('second_use_held',store.test_only(d,a,b,challenge,ticket) is None)]:
   assert test,name
   total[name]+=1
  # A referee with both inputs can generate a passing answer distribution classically.
  # This positive control is a separate simulated authorization on the same test envelope.
  cc=os.urandom(32);tc=issue(sk,d,cc,rng.multinomial(N,P[1]))
  assert store.test_only(d,a,b,cc,tc)==plain
  total['central_control_opened']+=1
  assert two(d,a,b)==plain
  total['raw_both_keys_still_sufficient']+=1
 assert len(store.spent)==1024 and set(total.values())=={512}
 print(dict(total))
 Path('custody.json').write_text(json.dumps(dict(records=512,checks=total,hardware=0,mode='local functional tests only'),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
