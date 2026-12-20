"""Experimental V14 archive, version 1. Python 3 standard library only.
No account, encryption or keys. Intended for public data and accidental corruption.
Run with --help. Never replaces existing files.
"""
from __future__ import annotations
import argparse, io, os, struct, sys, zlib
from pathlib import Path
MAGIC=b'ZV14'
BLOCK=65520
M1=struct.Struct('>4sIII')
META=struct.Struct('>4sIIII')
ORDER=(1,10,13,11,12,3,4,6,8,0,2,5,7,9)
BOOK=(3629,7257,6325,4461,733,1465,2929,5857,6458,2894,4002,1658,5578,4782,7270,502,
      15882,9114,11602,10806,14726,12382,13490,9926,10525,13453,14917,15649,11921,10057,9125,12753)
MODES={'raw':0,'deflate':1,'pairs':2,'nine':3}
def need(check,msg='invalid archive'):
 if not check:raise ValueError(msg)
def padded(n):return ((n+4)//5)*5
def encoded(n):return (padded(n)//5)*14
def _lane(x,lane):
 return sum(((x>>pos)&1)<<(55-4*i-lane) for i,pos in enumerate(ORDER))
ENC=tuple(tuple(_lane(w,lane)for w in BOOK) for lane in range(4))
def _reverse(b,i):
 return sum(((b>>(7-k))&1)<<(14*(3-k%4)+ORDER[2*i+k//4])for k in range(8))
REV=tuple(tuple(_reverse(b,i)for b in range(256)) for i in range(7))
LOOK={v:k for k,v in enumerate(BOOK)}
def put20(s):
 return (ENC[0][s>>15]|ENC[1][(s>>10)&31]|ENC[2][(s>>5)&31]|ENC[3][s&31]).to_bytes(7,'big')
def get20(b):
 x=REV[0][b[0]]|REV[1][b[1]]|REV[2][b[2]]|REV[3][b[3]]|REV[4][b[4]]|REV[5][b[5]]|REV[6][b[6]]
 try:return LOOK[x>>42]<<15|LOOK[x>>28&16383]<<10|LOOK[x>>14&16383]<<5|LOOK[x&16383]
 except KeyError:raise ValueError('invalid V14 word')from None
def protect(data):
 d=data+b'\x00'*(padded(len(data))-len(data));out=bytearray()
 for i in range(0,len(d),5):
  t=int.from_bytes(d[i:i+5],'big');out.extend(put20(t>>20));out.extend(put20(t&1048575))
 return bytes(out)
def restore(data,n):
 need(len(data)==encoded(n),'missing or excess protected bytes')
 out=bytearray()
 for i in range(0,len(data),14):
  t=(get20(data[i:i+7])<<20)|get20(data[i+7:i+14]);out.extend(t.to_bytes(5,'big'))
 need(not any(out[n:]),'nonzero padding')
 return bytes(out[:n])
def reference_transform(data,mode,reverse=False):
 if mode<2:return data
 width=2 if mode==2 else 9
 units=len(data)//width;end=units*width;out=bytearray(data)
 # Group eight fields at a time. Keep any incomplete final group unchanged.
 if reverse:
  for i in range(units):
   bands=[data[j*units+i] for j in range(width)]
   if mode==2:bands[1]^=bands[0]
   v=0
   for k in range(7,-1,-1):
    for x in bands:v=(v<<1)|((x>>k)&1)
   out[width*i:width*(i+1)]=v.to_bytes(width,'big')
 else:
  for i in range(units):
   v=int.from_bytes(data[width*i:width*(i+1)],'big')
   for j in range(width):
    x=0
    for k in range(7,-1,-1):x=(x<<1)|((v>>(width*k+width-1-j))&1)
    out[j*units+i]=x
   if mode==2:out[units+i]^=out[i]
 return bytes(out)
def transform(data,mode,reverse=False):
 """Transpose every group at once. Each byte in a Python integer is an independent lane."""
 if mode<2:return data
 width=2 if mode==2 else 9
 count=len(data)//width;end=width*count
 if not count:return data
 planes=[int.from_bytes(data[j*count:(j+1)*count] if reverse else data[j:end:width],'little')for j in range(width)]
 dest=[0]*width
 if reverse and mode==2:planes[1]^=planes[0]
 mask=int.from_bytes(b'\x01'*count,'little')
 for sample in range(8):
  for field in range(width):
   byte,bit=divmod(sample*width+field,8)
   a,i,b,j=byte,7-bit,field,7-sample
   if reverse:a,i,b,j=b,j,a,i
   dest[b]|=((planes[a]>>i)&mask)<<j
 if mode==2 and not reverse:dest[1]^=dest[0]
 out=bytearray(data)
 for j,x in enumerate(dest):
  if reverse:out[j:end:width]=x.to_bytes(count,'little')
  else:out[j*count:(j+1)*count]=x.to_bytes(count,'little')
 return bytes(out)
def deflate(data,level):
 c=zlib.compressobj(level,zlib.DEFLATED,-15)
 return c.compress(data)+c.flush()
def inflate(data,n):
 d=zlib.decompressobj(-15)
 try:out=d.decompress(data,n+1)
 except zlib.error:raise ValueError('bad DEFLATE stream')from None
 need(len(out)==n and d.eof and not d.unused_data and not d.unconsumed_tail,'DEFLATE length or end marker')
 return out
def options(data,layout,level):
 yield 0,data
 if layout=='raw':return
 for mode in (1,2,3):
  if mode==1 or layout=='auto' or MODES[layout]==mode:
   yield mode,deflate(transform(data,mode),level)
def choose(data,layout,level):
 # Avoid a transform if the protected byte count ties.
 return min(options(data,layout,level),key=lambda t:(encoded(len(t[1])),t[0]))
def record(data,seq,final,mode,body):
 field=(int(final)<<31)|(mode<<28)|len(body)
 meta=M1.pack(MAGIC,seq,len(data),field)
 return protect(meta+struct.pack('>I',zlib.crc32(data,zlib.crc32(meta))))+protect(body)
def encode(src,dst,layout='auto',level=6,block=BLOCK):
 need(1<=block<=BLOCK and 0<=level<=9 and layout in (*MODES,'auto'),'unsupported parameters')
 chunk=src.read(block);seq=0;totals=[0]*4;count=0
 while True:
  nxt=src.read(block)
  code,body=choose(chunk,layout,level)
  dst.write(record(chunk,seq,not nxt,code,body))
  totals[code]+=1;count+=len(chunk);seq+=1
  if not nxt:return count,totals
  chunk=nxt
def decode(src,dst,limit=2**30):
 seq=0;total=0;stats=[0]*4
 while True:
  h=restore(src.read(56),20)
  magic,i,n,field,crc=META.unpack(h)
  final=field>>31;code=field>>28&7;length=field&0x0fffffff
  need(magic==MAGIC and i==seq and n<=BLOCK and code<4,'format, block number or size')
  need(n>0 or (i==0 and final),'empty record')
  need((length==n if code==0 else 0<length<n),'stored length')
  need(total+n<=limit,'output limit exceeded')
  body=restore(src.read(encoded(length)),length)
  data=transform(inflate(body,n),code,True)if code else body
  need(zlib.crc32(data,zlib.crc32(h[:16]))==crc,'CRC mismatch')
  if final:need(not src.read(1),'trailing bytes')
  dst.write(data);seq+=1;total+=n;stats[code]+=1
  if final:return total,stats
def pack(data,*args):
 out=io.BytesIO();_,stats=encode(io.BytesIO(data),out,*args)
 return out.getvalue(),stats
def unpack(data,limit=2**30):
 out=io.BytesIO();decode(io.BytesIO(data),out,limit)
 return out.getvalue()
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('action',choices=['pack','unpack'])
 ap.add_argument('input',type=Path);ap.add_argument('output',type=Path)
 ap.add_argument('--layout',choices=[*MODES,'auto'],default='auto',help='Pack only. Auto tries raw, DEFLATE, pair XOR and nine bit planes.')
 ap.add_argument('--level',type=int,default=6,choices=range(10))
 ap.add_argument('--block',type=int,default=BLOCK)
 ap.add_argument('--limit',type=int,default=2**30,help='Unpack limit in bytes, default 1 GiB')
 a=ap.parse_args()
 if not a.input.is_file():ap.error('expected an input file')
 with a.input.open('rb')as src:
  with a.output.open('xb')as out:
   try:
    n,stats=(encode(src,out,a.layout,a.level,a.block) if a.action=='pack' else decode(src,out,a.limit))
    out.flush()
   except BaseException:
    out.close()
    a.output.unlink(missing_ok=True)
    raise
 print('Uncompressed bytes',n,'| Destination bytes',a.output.stat().st_size,'| Blocks',dict(zip(MODES,stats)))
if __name__=='__main__':
 try:main()
 except (OSError,ValueError)as e:sys.exit(str(e))
