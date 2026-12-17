"""Original vector charts for the manuscript. Run after analyze.py."""
from pathlib import Path
import csv
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
D=Path(__file__).resolve().parent
ink='#142f43';muted='#526a78';pale='#d5dfe3';green='#007064';clay='#a54b28';blue='#436399';ash='#637789'
order=['fixed','wall','pair','direct']
color=dict(zip(order,[ash,clay,green,blue]))
title=dict(zip(order,['Fixed','Wall','Pair','Direct']))
def get(key):
    with (D/'tables'/(key+'.csv')).open() as f:return list(csv.DictReader(f))
def start(name,h):
    global c
    c=Canvas(str(D/'manuscript'/(name+'.pdf')),pagesize=(459,h),invariant=1)
    c.setTitle('Tuna-9 transfer study / '+name)
    c.setAuthor('Shafaet Brady Hussain')
def lab(x,y,s,size=9,col=ink,how='left',bold=False):
    c.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
    c.setFillColor(HexColor(col))
    {'left':c.drawString,'mid':c.drawCentredString,'end':c.drawRightString}[how](x,y,s)
def line(x,y,u,v,w=0.6,col=pale):
    c.setLineWidth(w);c.setStrokeColor(HexColor(col));c.line(x,y,u,v)
def dot(x,y,r,col):
    c.setFillColor(HexColor(col));c.circle(x,y,r,stroke=0,fill=1)
def primary():
    start('matched',179)
    rows=get('edges')
    X=lambda v:80+314*v
    for i in range(6):
        x=X(i/5)
        lab(x,5,f'{20*i}%',9,muted,'mid')
        line(x,19,x,155)
    lab(2,164,'Method',9,muted,bold=True)
    lab(80,164,'Destination fraction on each directed edge',9,muted,bold=True)
    lab(454,164,'Mean',9,muted,'end',True)
    for j,k in enumerate(order):
        vals=[float(r['score']) for r in rows if r['key']==k and r['round'] in ('a','b')]
        y=136-j*33;col=color[k]
        lab(2,y-3,title[k],11,col,'left',True)
        line(X(min(vals)),y,X(max(vals)),y,1,col)
        for i,val in enumerate(vals):dot(X(val),y+(4.1 if i<4 else -4.1),2.35,col)
        avg=sum(vals)/len(vals)
        line(X(avg),y-9,X(avg),y+9,2,ink)
        lab(454,y-3,f'{100*avg:.2f}%',10,ink,'end',True)
    c.showPage();c.save()
def diagnostic():
    start('phase',166)
    rows={r['method']:r for r in get('axis')}
    for y,t in ((24,'0%'),(90,'50%'),(156,'100%')):
        line(38,y,455,y)
        lab(34,y-3,t,9,muted,'end')
    for i,(k,t) in enumerate(zip(['same20','same110','diff90','diff180'],['20°, 20°','110°, 110°','20°, 110°','20°, -160°'])):
        x=91+101*i
        r=rows[k];v=float(r['score']);ideal=float(r['ideal'])
        col=green if i<2 else clay
        line(x-27,24+132*ideal,x+27,24+132*ideal,2,ink)
        dot(x,24+132*v,4,col)
        lab(x,24+132*v+(-16 if v>.72 else 10),f'{100*v:.2f}%',10,col,'mid',True)
        lab(x,6,t,10,ink,'mid')
    c.showPage();c.save()
if __name__=='__main__':
    primary()
    diagnostic()
