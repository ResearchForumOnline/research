import numpy as np
import sys, subprocess, json
from pathlib import Path
here=Path(__file__).parent
read="from PIL import Image;import sys;im=Image.open(sys.argv[1]);assert im.size==(1200,1200) and im.mode=='RGB';sys.stdout.buffer.write(im.tobytes())"
rgb=np.frombuffer(subprocess.check_output([sys.argv[1],'-I','-B','-c',read,sys.argv[2]]),dtype=np.uint8).reshape(1200,1200,3)
lum=rgb @ np.array([0.2126,0.7152,0.0722])
# Image array rows increase down, take math y upward.
ang=np.arange(1440)*2*np.pi/1440
sn,cs=np.sin(ang),np.cos(ang)
def sample(x0,y0,radii):
    x=x0+radii[:,None]*cs
    y=y0-radii[:,None]*sn
    i,j=x.astype(int),y.astype(int)
    dx,dy=x-i,y-j
    return (1-dy)*((1-dx)*lum[j,i]+dx*lum[j,i+1])+dy*((1-dx)*lum[j+1,i]+dx*lum[j+1,i+1])
def circle(rad):
    x0=y0=599.5
    for rep in range(3):
        r=np.arange(rad-13,rad+13,.25)
        s=sample(x0,y0,r)
        loc=s.argmax(0)
        maxima=s.max(0)
        pts=r[loc]
        ok=(maxima>np.percentile(maxima,10))&(np.abs(pts-np.median(pts))<6)
        # r(theta) = radius + dx cos(theta) - dy sin(theta), small-offset fit
        A=np.array([np.ones_like(ang),cs,-sn]).T
        rr,dx,dy=np.linalg.lstsq(A[ok],pts[ok],rcond=None)[0]
        x0+=dx;y0+=dy;rad=rr
    print('circle',x0,y0,rr,np.median(abs(pts[ok]-rr)),ok.sum())
    return [float(x) for x in (x0,y0,rr)]
outer=circle(501);inner=circle(260)
corners=[]
for img in [lum,lum.T]:
    for sl in [230,940]:
        edge=img[sl:sl+28,365:835].mean(1)
        top=edge.argmax()
        cuts=slice(top-1,top+2)
        corners.append(float(sl+np.average(np.arange(28)[cuts],weights=edge[cuts])))
print('top bottom left right',corners)
r=np.arange(17.,216.)
s=sample(inner[0],inner[1],r)
z=np.fft.rfft(s,axis=1)/len(ang)
z=z[:,1:10]
print('rms by symmetry',np.round(np.mean(abs(z)**2,0)**.5,2).tolist())
# Search log radius and linear spiral fits without assuming arm count.
fits=[]
for kind,u in [('log',np.log(r/inner[2])),('linear',r/inner[2])]:
    rates=np.linspace(-30,30,2401)
    M=np.exp(1j*rates[:,None]*u)
    for k in range(1,7):
        y=z[:,k-1];coefs=(M@y)/abs(y).sum()
        idx=abs(coefs).argmax()
        fits.append((float(abs(coefs[idx])),kind,k,float(rates[idx]/k),float(-np.angle(coefs[idx])/k)))
print('top fits (coherence, basis, arms, rate, phase)',sorted(fits,reverse=True)[:6])
print('scope r=17..215')
obj=dict(outer=outer,inner=inner,top_bottom_left_right=corners,fits=fits)
(here/'geometry.json').write_text(json.dumps(obj,indent=2))
