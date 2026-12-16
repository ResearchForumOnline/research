"""Read a trusted local SpectraMind Q file and retrieve its embedded prompt template."""
import struct, hashlib
from pathlib import Path
from capture import TEMPLATE
def output_info(model):
    with model.open('rb') as stream:
        def number(code):
            return struct.unpack('<'+code,stream.read(struct.calcsize('<'+code)))[0]
        def string():return stream.read(number('Q'))
        def skip(t,n=1):
            if t==8:
                for _ in range(n):stream.seek(number('Q'),1)
            elif t==9:
                s=number('I');l=number('Q')
                assert s!=9
                skip(s,l)
            else:stream.seek(n*{0:1,1:1,2:2,3:2,4:4,5:4,6:4,7:1,10:8,11:8,12:8}[t],1)
        assert stream.read(4)==b'GGUF' and number('I')==3
        nt=number('Q');nk=number('Q');align=32
        for _ in range(nk):
            key=string()
            t=number('I')
            if key==b'general.alignment':align=number('I')
            elif key==b'tokenizer.chat_template':
                assert t==8
                tmpl=string()
                assert hashlib.sha256(tmpl).hexdigest()==TEMPLATE
            else:skip(t)
        for _ in range(nt):
            name=string()
            shape=tuple(number('Q')for _ in range(number('I')))
            dt=number('I');off=number('Q')
            if name==b'output.weight':
                assert shape==(2048,248320) and dt==14
                where=off
        return where+(stream.tell()+align-1)//align*align,tmpl


if __name__=='__main__':
    import sys
    offset,template=output_info(Path(sys.argv[1]))
    Path(sys.argv[2]).write_bytes(template)
