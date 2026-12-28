# Gleam: one record, seen very close; every band of grooves is an album, lit by one raking light.
import json,sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d,gaussian_filter
W,H,S=1179,2556,2; K=3*S
def rgb(L,a,b):
    l=(L+.3963377774*a+.2158037573*b)**3;m=(L-.1055613458*a-.0638541728*b)**3;s=(L-.0894841775*a-1.291485548*b)**3
    return np.stack([4.0767416621*l-3.3077115913*m+.2309699292*s,-1.2684380046*l+2.6097574011*m-.3413193965*s,-.0041960863*l-.7034186147*m+1.707614701*s],-1)
def lit(p):   # the album color as light: strong, never too pale for white names
    L,a,b=p; c=np.hypot(a,b); h=np.degrees(np.arctan2(b,a))%360
    if 72<h<112: h=72+(h-72)*.35           # dark yellow goes olive; send it to amber
    t=min(c*1.2,.185)
    return t,np.radians(h)
def draw(pals,wall,out,seed=3,cx=292,cy=704,R=684):
    rng=np.random.default_rng(seed); n=len(pals)
    y,x=np.mgrid[0:H*S,0:W*S].astype(np.float32); x=x/K-cx; y=y/K-cy
    r=np.hypot(x,y); th=np.arctan2(-y,x)
    lab=88; r0=112; w=rng.uniform(.75,1.3,n); e=r0+np.r_[0,np.cumsum(w)/w.sum()]*(R-7-r0)
    # one-dimensional groove profiles, looked up by radius
    N=int((R+20)*12); q=np.arange(N)/12.
    def nz(s): v=gaussian_filter1d(rng.standard_normal(N),s*12); return v/v.std()
    fine,mid,wide=nz(.22),nz(1.3),nz(6)
    k=np.clip(np.searchsorted(e,q,'right')-1,0,n-1)
    gap=np.min(np.abs(q[:,None]-e[None]),1); groove=np.clip((gap-1.5)/1.2,0,1); groove[q<r0]=0; groove[q>e[-1]]=0
    off=rng.uniform(-.10,.10,n)[k]+.022*mid+.030*wide+.012*fine
    wd=rng.uniform(.8,1.3,n)[k]*(1+.10*mid)
    C=np.zeros((n,2));C2=np.zeros((n,2))
    for i,p in enumerate(pals):
        C[i]=lit(p[0]); C2[i]=lit(p[1] if len(p)>1 else p[0])
        if C2[i,0]<.3*C[i,0]:C2[i]=C[i]
    idx=np.clip((r*12).astype(np.int32),0,N-1); f=lambda v:v[idx].astype(np.float32)
    def lobe(a0,width,curve,o,ww):
        d=th-(a0+curve*(r/R-.5)+o); d=np.abs((d+np.pi/2)%np.pi-np.pi/2)   # two-sided, as on a real record
        d=d/(width*ww); return .62*np.exp(-d*d)+.38*np.exp(-d*1.25)
    o,ww=f(off),f(wd)
    A=lobe(np.radians(121),.27,-.30,o,ww); B=lobe(np.radians(83),.055,.12,o*.6,ww); D=lobe(np.radians(168),.10,-.1,o,ww)
    g=np.clip(A+.42*B+.36*D,0,1.05); G=f(groove); fi=f(np.clip(1+.11*fine+.08*mid,.6,1.4))
    ab=np.stack([C[:,0]*np.cos(C[:,1]),C[:,0]*np.sin(C[:,1])],1)[k]; ab2=np.stack([C2[:,0]*np.cos(C2[:,1]),C2[:,0]*np.sin(C2[:,1])],1)[k]
    m=np.clip(1.15*(1-A)-.12,0,1)                      # first color in the heart of the light, second at its edges
    L=.155+(.385*g)*fi*G+.035*G*(fi-1); s=np.clip(.30+1.0*g,0,1)*(.25+.75*G)
    a=(f(ab[:,0])*(1-m)+f(ab2[:,0])*m)*s; b=(f(ab[:,1])*(1-m)+f(ab2[:,1])*m)*s
    core=np.clip(g-.86,0,1)*G; L=L+.05*core
    # smooth vinyl: gaps, run-out, label
    sm=(1-G)*(r>lab); L+=sm*.07*A
    WL,Wc,Wh=wall
    li=r<lab; t=np.clip((-y-x*.5)/lab,-1,1)
    lr=np.radians(Wh); L=np.where(li,WL*.70+.03*t,L); a=np.where(li,Wc*.66*np.cos(lr),a); b=np.where(li,Wc*.66*np.sin(lr),b)
    for rr,am in((lab-.6,.10),(34,-.05),(r0-9,.05)): L+=am*np.exp(-((r-rr)/.7)**2)*(.3+.7*A)
    hole=r<4.2; L=np.where(hole,.10,L)
    # raised rim, then the wall
    L+=.42*np.exp(-((r-(R-2.2))/1.1)**2)*np.clip(A+B+.15,0,1)
    o_=np.clip(r-R,0,1); sh=np.exp(-np.clip(r-R,0,None)/16)
    wl=WL*.70*(1-.45*sh); wr=rgb(wl,Wc*.75*np.cos(np.radians(Wh))*(1-.3*sh),Wc*.75*np.sin(np.radians(Wh))*(1-.3*sh))
    v=rgb(np.clip(L,.03,.70),a,b)
    im=np.clip(v*(1-o_[...,None])+wr*o_[...,None],0,1).astype(np.float32)
    im=im.reshape(H,S,W,S,3).mean((1,3))
    im=im+.10*np.stack([gaussian_filter(im[...,c],36) for c in range(3)],-1)     # a little air around the light
    im=np.clip(im,0,1); im=np.where(im<=.0031308,12.92*im,1.055*im**(1/2.4)-.055)
    im+=rng.normal(0,.007,(H,W,1)); Image.fromarray((np.clip(im,0,1)*255).round().astype('uint8')).save(out)
def vivid(p): return sorted(p,key=lambda c:-np.hypot(c[1],c[2])*(1 if c[0]>.3 else .4))
if __name__=='__main__':
    d=json.load(open('/home/claude/setlist-work/iphone/fixtures/crate.json'))['albums'][:8]
    draw([vivid(a['palette_oklab']) for a in d],d[0]['ground_oklch']['rich'],'wallpaper.png')
    # very different: near-black metal, white minimal, sepia jazz, khaki, beige, grey photo, mauve, rust
    P=lambda *q:[(L,c*np.cos(np.radians(h)),c*np.sin(np.radians(h))) for L,c,h in q]
    two=[P((.55,.09,45),(.3,.05,30)),P((.95,.004,90),(.6,.01,250)),P((.6,.06,110),(.4,.05,130)),P((.18,.01,300),(.5,.02,280)),P((.86,.035,75),(.6,.05,50)),P((.5,.07,340),(.7,.04,320)),P((.62,.012,240),(.25,.01,240)),P((.45,.06,200),(.8,.03,180))]
    draw(two,(.40,.045,45),'wallpaper2.png',seed=8)
