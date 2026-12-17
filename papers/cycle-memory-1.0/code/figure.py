"""Optional vector figures for the manuscripts. Needs ReportLab."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as color
from core import ROOT
from wall import DT,PLAN,line
import numpy as np
from math import pi,sqrt,sin,cos
teal='#006d69'; copper='#ad492d';navy='#234c6b';grey='#526477'
def chart(where,curves,xticks,yticks,xf,yf):
    c=canvas.Canvas(str(ROOT/'tex'/(where+'.pdf')),pagesize=(444,121),invariant=True)
    c.setAuthor('Shafaet Brady Hussain')
    c.setTitle(where)
    def X(x):return 34+396*xf(x)
    def Y(y):return 17+79*yf(y)
    c.setFont("Helvetica",8)
    c.setFillColor(color(grey)); c.setLineWidth(.5);c.setStrokeColor(color('#c8d4d7'))
    for value,label in xticks:
        x=X(value);c.drawCentredString(x,5,label);c.line(x,17,x,96)
    for value,label in yticks:
        y=Y(value);c.drawRightString(29,y-2.6,label);c.line(34,y,430,y)
    for i,(name,tone,data,style) in enumerate(curves):
        c.setStrokeColor(color(tone));c.setLineWidth(1.8);c.setDash(style)
        x=34+i*(400/len(curves));c.line(x,110,x+16,110);c.drawString(x+20,107.5,name)
        path=c.beginPath()
        for j,(x,y) in enumerate(data):(path.lineTo if j else path.moveTo)(X(x),Y(y))
        c.drawPath(path)
    c.save()
def trace():
    T=np.linspace(0,4*DT,321)
    lines=[]
    for t in T:
        i=min(3,int(t/DT));v=line(PLAN[:i])[:,0]
        p=abs(line([PLAN[i]],t-i*DT)@v)**2
        lines.append([p[2],p[1],abs(line([1],t)[2,0])**2])
    chart('arrival',[(n,c,list(zip(T,d)),s) for n,c,d,s in zip(
        ('Right, switched','Middle, switched','Right, fixed'),(teal,navy,copper),zip(*lines),([], [2,2],[6,2]))],
        [(k*DT,('0','0.565','1.131','1.696','2.261')[k]) for k in range(5)],
        [(v,str(v))for v in [0,.25,.5,.75,1]],lambda x:x/(4*DT),lambda y:y)
    x=np.arange(3,121)
    upper=[sqrt(3)*sin(2*pi/(3*b))/(2+cos(2*pi/(3*b))) for b in x]
    lower=[1/(12*(2*b-1)+2) for b in x]
    chart('overlap',[('Achievable overlap',teal,zip(x,upper),[]),('Uniform lower bound',copper,zip(x,lower),[6,2])],
          [(v,str(v))for v in [3,5,10,20,40,80,120]],[(v,str(v))for v in [.0005,.002,.01,.05,.2,.5]],
          lambda v:np.log(v/3)/np.log(40),lambda v:np.log(v/.0003)/np.log(.5/.0003))
if __name__=='__main__':trace()

