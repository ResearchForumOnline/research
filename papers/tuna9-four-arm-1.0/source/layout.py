"""PDF layout for the independent working paper. Coordinate y runs down the sheet."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
import os,math,re,json
from math import pi,sin,cos
src=Path(__file__).resolve().parent
dst=src.parent/'output/pdf'
dst.mkdir(parents=True,exist_ok=True)
PDF=dst/'Four-arm-readout-on-Tuna-9.pdf'
def load(name):return json.loads((src/'data'/(name+'.json')).read_bytes())
def font(name,f):
    p=Path(os.environ.get('PAPER_FONTS',str(Path(os.environ.get('SystemRoot','C:/Windows'))/'Fonts')))/f
    fm.registerFont(TTFont(name,str(p)))
for family,f in [('Body','cambria.ttc'),('Bold','cambriab.ttf'),('I','cambriai.ttf'),('S','calibri.ttf'),('B','calibrib.ttf'),('M','consola.ttf')]:
    font(family,f)
W,H=595.276,841.89
L=47.
R=W-L
D=R-L
ink='#162D3E';muted='#435D68';teal='#006964';copper='#9C441D';pale='#E4F3EF'
gray='#F0F4F5';line='#C9D8DA';white='#FFFFFF';rust='#FBEFE4';purple='#4F4989'
C=canvas.Canvas(str(PDF),pagesize=(W,H),pageCompression=1,invariant=1)
C.setDateFormatter(lambda *args:'D:20261229')
C.setCreator('Research manuscript | ReportLab')
C.setTitle('Four-arm readout on a five-degree rotation grid')
C.setAuthor('Shafaet Brady Hussain')
C.setSubject('Tuna-9 angular estimation, raw histogram analysis and matched reconstruction controls')
C.setKeywords('Quantum Inspire, Tuna-9, readout, interpolation, shot noise, robust estimation')
pg=0
missing=set()
def width(t,f,size):return fm.stringWidth(str(t),f,size)
def rect(x,y,w,h,fill):
    C.setFillColor(color(fill));C.rect(x,H-y-h,w,h,stroke=0,fill=1)
def rule(x,y,x1,y1,col=line,lw=.65):
    C.setLineWidth(lw);C.setStrokeColor(color(col));C.line(x,H-y,x1,H-y1)
def dot(x,y,r,col,stroke=None,lw=1):
    C.setFillColor(color(col))
    if stroke:C.setStrokeColor(color(stroke));C.setLineWidth(lw)
    C.circle(x,H-y,r,fill=1,stroke=int(bool(stroke)))
def path(points,col=ink,lw=1):
    p=C.beginPath();p.moveTo(points[0][0],H-points[0][1])
    for x,y in points[1:]:p.lineTo(x,H-y)
    C.setStrokeColor(color(col));C.setLineWidth(lw);C.drawPath(p)
def text(x,y,s,f='S',size=11,col=ink,align='l',maxw=None):
    s=str(s)
    for char in s:
        if ord(char) not in fm.getFont(f).face.charToGlyph:missing.add((f,char,ord(char)))
    m=width(s,f,size)
    if maxw and m>maxw+.1:raise ValueError(('width',pg,y,round(m,2),maxw,s))
    if align=='r':x-=m
    if align=='c':x-=m/2
    if x<16 or x+m>W-15:raise ValueError(('page edge',pg,s,x,x+m))
    C.setFont(f,size);C.setFillColor(color(col));C.drawString(x,H-y,s)
def para(y,s,*,x=L,w=D,f='Body',size=11.55,lead=15.55,col=ink,limit=None):
    buf=''
    for term in s.split():
        t=(buf+' '+term).strip()
        if width(t,f,size)>w and buf:
            text(x,y,buf,f,size,col,maxw=w+.3)
            y+=lead
            buf=term
        else:buf=t
    if buf:text(x,y,buf,f,size,col,maxw=w+.3)
    if limit and y>limit+.01:raise ValueError(('bottom',pg,round(y,1),limit,s[:48]))
    return y
def head(y,s,x=L):text(x,y,s,'B',15.7,teal,maxw=D)
def caption(y,s,end=None,x=L,w=D):return para(y,s,x=x,w=w,f='S',size=10.1,lead=12.7,col=muted,limit=end)
def label(y,s,x=L,col=teal):text(x,y,s,'B',9.55,col)
def page(n,section,title=None):
    global pg
    if n>1:C.showPage()
    pg=n
    C.bookmarkPage('p'+str(n));C.addOutlineEntry(title or 'Abstract and main finding','p'+str(n),0,False)
    rect(L,31,4,11,teal)
    text(L+11,40,'TUNA-9     /     FOUR-ARM READOUT','B',9.35,teal)
    text(R,40,section.upper(),'B',9.35,muted,'r')
    rule(L,52,R,52)
    if title:text(L,92,title,'Bold',23.7,ink,maxw=D)
    rule(L,793,R,793)
    text(L,810,'29 December 2026     /     Preprint 1.0     /     CC BY-NC 4.0     /     Not peer reviewed','S',9.45,muted)
    text(R,810,f'{n:02d}   /   12','B',10,teal,'r')
def box(y,h,txt,*,side=False,size=11.15):
    rect(L,y,D,h,rust if side else pale)
    rect(L,y,3,h,copper if side else teal)
    return para(y+17,txt,x=L+13,w=D-26,f='S',size=size,lead=14.0,col=ink,limit=y+h-7)
def equation(y,lines,h=0,size=13.2):
    h=h or 15+len(lines)*20
    rect(L,y,D,h,gray)
    for i,s in enumerate(lines):text(L+14,y+21+20*i,s,'Body',size,ink,maxw=D-27)
def table(y,cols,values,spans,*,heights=21,high=None,warning=None,al=None,fs=10.8,hs=10.0):
    high=high or [];warning=warning or []
    widths=[v/sum(spans)*D for v in spans]
    al=al or ['l']+['r']*(len(cols)-1)
    for j,row in enumerate([cols]+list(values)):
        assert len(row)==len(widths)
        shade=ink if not j else rust if j-1 in warning else pale if j-1 in high else (white if j%2 else gray)
        rect(L,y,D,heights,shade)
        x=L
        for i,(cell,w) in enumerate(zip(row,widths)):
            f='B' if not j or (j-1 in high+warning) else 'S'
            size=fs if j else hs
            c=white if not j else copper if j-1 in warning else teal if j-1 in high else ink
            text(x+(7 if al[i]=='l' else w-7 if al[i]=='r' else w*.5),y+heights/2+size*.33,cell,f,size,c,al[i],w-12)
            x+=w
        y+=heights
    rule(L,y,R,y)
    return y
def link(x,y,txt,url,size=10.8):
    text(x,y,txt,'B',size,teal,maxw=R-x)
    w=width(txt,'B',size)
    C.linkURL(url,(x,H-y-3,x+w,H-y+size),relative=0,thickness=0)
    rule(x,y+2,x+w,y+2,teal,.45)
def spiral(cx,cy,r):
    def xy(t,d):return cx+r*d*cos(t),cy-r*d*sin(t)
    dot(cx,cy,r,white,line,1)
    path([xy(pi/4+j*pi/2,1) for j in range(5)],'#93A7B0',.8)
    ratio=260.0475005107834/502.7626720819087
    dot(cx,cy,r*ratio,gray,'#A6B9BB',.7)
    for j in range(4):
        c=[teal,purple,ink,copper][j]
        path([xy(pi/4-5*pi*i/800+j*pi/2,i/200) for i in range(201)],c,1.1)
        for i in range(10):
            rho=(2*i+.5)/20
            dot(*xy(pi/4-5*pi*rho/4+j*pi/2,rho),1.85,c)
def finish():
    if missing:print('MISSING GLYPHS',sorted(missing))
    C.save()
    print(PDF,PDF.stat().st_size)
