# python3 make.py album rows out.png   rows = how many rows of apps the owner keeps (4, 5, 6)
import sys,json,numpy as np
from PIL import Image,ImageDraw,ImageFilter
I='/home/claude/setlist-work/ideas/one-record/img/'
S=3;W,H=1179,2556
M1=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]])
M2=np.array([[.2104542553,.793617785,-.0040720468],[1.9779984951,-2.428592205,.4505937099],[.0259040371,.7827717662,-.8086757660]])
def lab(a):
    a=a/255.;l=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);return np.cbrt(l@M1.T)@M2.T
def rgb(o):
    l=((o@np.linalg.inv(M2).T)**3)@np.linalg.inv(M1).T;l=np.clip(l,0,1)
    return np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055)*255
def smooth(x,a,b):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def blur(a,s,ax):
    r=int(3*s);k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum()
    p=[(0,0)]*a.ndim;p[ax]=(r,r);return np.apply_along_axis(lambda v:np.convolve(v,k,'valid'),ax,np.pad(a,p,'edge'))
def make(n,rows,out):
    D=json.load(open('/home/claude/setlist-work/iphone/fixtures/crate.json'))
    cov=Image.open(f'{I}cover{n}.webp').convert('RGB');rec=Image.open(f'{I}rec{n}.webp').convert('RGBA')
    L=lab(np.asarray(cov.resize((96,96),Image.LANCZOS)).astype(float))
    # the one rule: the album fills the room between the last app name and Search; six rows, it stands beside Search
    if rows>=6: ledge,size,x0=738,70,27
    else:
        ledge=672;size=min(ledge-(80+(rows-1)*97+80)-14,250);x0=(393-size*1.2)/2
    top=ledge-size
    # wall: the lock screen's deep color
    lk=np.asarray(Image.open(f'{I}lock{n}.webp').convert('RGB').crop((0,20,780,420)).resize((1,1),Image.BOX)).astype(float)
    wall=lab(lk)[0,0];wall[0]=min(wall[0],.30)
    # light: the cover's own colors, let go upward from its top edge
    f=blur(blur(L,1.5,1),20,0)
    y,x=np.mgrid[0:H:3,0:W:3]/S
    t=np.clip((top-y)/top,0,1);e=t**1.15
    l=x0*(1-e)+(-30)*e;r=(x0+size)*(1-e)+423*e
    u=(x-l)/(r-l);v=np.clip(t*.92,0,1)
    from numpy import clip
    ui=clip(u,0,1)*95;vi=v*95;a=ui.astype(int).clip(0,94);b=vi.astype(int).clip(0,94);fu=(ui-a)[...,None];fv=(vi-b)[...,None]
    c=(f[b,a]*(1-fu)+f[b,a+1]*fu)*(1-fv)+(f[b+1,a]*(1-fu)+f[b+1,a+1]*fu)*fv
    c=c.copy();c[...,0]=.33+.235*clip(c[...,0],0,1)**1.3          # never brighter than a white name can stand on
    ch=np.hypot(c[...,1],c[...,2]);k=np.minimum(1.1,.15/np.maximum(ch,1e-4));c[...,1:]*=k[...,None]
    edge=.015+.05*t
    m=smooth(u,-edge,edge)*smooth(1-u,-edge,edge)*(y<top)*(1-.25*t)
    o=wall*(1-m[...,None])+c*m[...,None]
    o[...,0]-=.05*smooth(y,ledge,852)
    im=Image.fromarray(np.uint8(clip(rgb(o),0,255))).resize((W,H),Image.BICUBIC)
    g=np.random.default_rng(1).normal(0,1.6,(H,W,1));im=Image.fromarray(np.uint8(clip(np.asarray(im)+g,0,255)))
    P=lambda q:int(round(q*S))
    def shadow(box,rad,al,round_=False):
        s=Image.new('L',(W,H),0);d=ImageDraw.Draw(s);(d.ellipse if round_ else d.rectangle)([P(q) for q in box],fill=al)
        im.paste((0,0,0),(0,0),s.filter(ImageFilter.GaussianBlur(rad*S)))
    # ledge: the crate's rail
    lh=7 if rows>=6 else 9;xa,xb=(0,393) if rows>=6 else (0,393)
    shadow((xa,ledge+3,xb,ledge+lh+6),6,120)
    w=Image.open(I+'wood.webp').convert('RGB');w=w.crop((0,20,w.width,20+int(w.width*lh/393))).resize((W,P(lh)),Image.LANCZOS)
    w=np.asarray(w).astype(float);w[:3]*=1.35;w[-6:]*=.6;w=Image.fromarray(np.uint8(clip(w,0,255)))
    R=P(size*.94)
    def record(cx,cy):
        q=rec.resize((R,R),Image.LANCZOS);im.paste(q,(P(cx)-R//2,P(cy)-R//2),q)
    rad=size*.47
    if rows>=6:
        shadow((366-2*rad+2,ledge-2*rad+3,366+2,ledge),4,130,True);record(366-rad,ledge-rad)
    else:
        shadow((x0+size*.3,top+size*.06,x0+size*1.2,ledge),6,120,True);record(x0+size*1.2-rad,ledge-rad)
    shadow((x0,top+3,x0+size+1,ledge),4 if rows>=6 else 7,150)
    im.paste(cov.resize((P(size),)*2,Image.LANCZOS),(P(x0),P(top)));im.paste(w,(0,P(ledge)))
    im.save(out)
    # worst contrast of white against every name's place
    z=np.asarray(im.convert('RGB')).astype(float)/255;z=np.where(z<=.04045,z/12.92,((z+.055)/1.055)**2.4)@[.2126,.7152,.0722]
    print(n,rows,'worst name contrast',round(min(1.05/(np.percentile(z[P(145+q*97):P(160+q*97),P(12+c*93):P(102+c*93)],98)+.05) for q in range(min(rows,6)) for c in range(4)),2))
if __name__=='__main__': make(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
