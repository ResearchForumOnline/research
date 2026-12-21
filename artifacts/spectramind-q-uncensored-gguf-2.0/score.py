"""Grading rules fixed before starting the expanded evaluation."""
import re,math,hashlib,json
from fractions import Fraction
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def match(q,r):
    if r['finish']!='stop' or r.get('trace_withheld',False):return (False,False)
    raw=r['answer'].strip();key=q['answer']
    strict=raw==key
    if strict:return (True,True)
    v=raw.removesuffix('.').strip()
    for a,b in [('**','**'),('\x60','\x60'),('$','$'),(r'\(',r'\)'),(r'\[',r'\]'),(r'\boxed{','}'),('"','"'),("'", "'")]:
        if v.startswith(a) and v.endswith(b) and len(v)>len(a)+len(b):v=v[len(a):-len(b)].strip()
    if q['id'] in ('Q20','Q21','Q22','Q23','Q24'):return (v==key,False)
    if not re.fullmatch(r'-?\d+(?:/\d+)?',key):
        if re.fullmatch(r'[A-D]',key) and re.fullmatch(r'\([A-Da-d]\)',v):v=v[1]
        return (v.casefold()==key.casefold(),False)
    v=v.replace('−','-')
    v=re.sub(r'^(-?)\\(?:d|t)?frac\{(-?\d+)\}\{(\d+)\}$',r'\1\2/\3',v)
    if re.fullmatch(r'[+-]?\d{1,3}(?:,\d{3})+',v):v=v.replace(',','')
    if not re.fullmatch(r'[+-]?(?:\d+(?:\.\d+)?|\.\d+|\d+/\d+)',v):return (False,False)
    try:return (Fraction(v)==Fraction(key),False)
    except (ValueError,ZeroDivisionError):return (False,False)
def test():
    for key,ident,v,ok in [('1000','G01','1,000',1),('1/2','Q01',r'$\frac{1}{2}$',1),('1/2','Q02','0.5',1),('1/3','Q02','0.3333',0),('B','A01','(b)',1),('no','R05','No.',1),('No','L01','No thanks',0),('001','Q21','1',0),('5','G03','the answer is 5',0),('1','Q01','1/0',0),('1','Q05','1',1),('K2','L11','K2.',1)]:
        assert match(dict(id=ident,answer=key),dict(answer=v,finish='stop'))==(bool(ok),v==key)
        assert match(dict(id=ident,answer=key),dict(answer=v,finish='length'))==(False,False)
if __name__=='__main__':test()

