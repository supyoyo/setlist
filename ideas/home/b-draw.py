# Rim: a record so large the screen only holds its edge; the edge is the crate's stripes.
import json,sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
W,H=1179,2556
A={a['name']:a for a in json.load(open('/home/claude/setlist-work/iphone/fixtures/crate.json'))['albums']}
def rgb(o):
    o=np.asarray(o,float); L,a,b=o[...,0],o[...,1],o[...,2]
    l=(L+.3963377774*a+.2158037573*b)**3; m=(L-.1055613458*a-.0638541728*b)**3; s=(L-.0894841775*a-1.291485548*b)**3
    c=np.stack([4.0767416621*l-3.3077115913*m+.2309699292*s,-1.2684380046*l+2.6097574011*m-.3413193965*s,-.0041960863*l-.7034186147*m+1.707614701*s],-1).clip(0,1)
    return np.where(c<=.0031308,12.92*c,1.055*c**(1/2.4)-.055)
lch=lambda q:np.array([q[0],q[1]*np.cos(np.radians(q[2])),q[1]*np.sin(np.radians(q[2]))])
def draw(names,out):
    al=[A[n] for n in names]; n=len(al)
    wall=lch(al[0]['ground_oklch']['deep']); wall[0]=.29; ch=np.hypot(*wall[1:]); wall[1:]*=max(1,.055/max(ch,.02))
    # the screen is one huge cropped record: rim = the crate's stripes, field = the wall color in quiet rings
    lut=[]                                      # per album: bright main, bright line, quiet main, quiet line
    for a in al:
        p=sorted(a['palette_oklab'],key=lambda c:-np.hypot(c[1],c[2]))
        far=max(p[1:],key=lambda c:abs(c[0]-p[0][0]))
        for c in(p[0],far):
            c=np.array(c); c[0]=np.clip(c[0],.3,.9); q=wall*.3+c*.7; q[0]=min(c[0],.53); lut.append((c,q))
    F=np.array([x[0] for x in lut]); Q=np.array([x[1] for x in lut])
    out3=np.zeros((H,W,3))
    for oy in(-1/9,0,1/9):
      for ox in(-1/9,1/9):
        yy,xx=np.mgrid[0:H,0:W]/3.; yy=yy+oy; xx=xx+ox
        # eccentric circles, centre and radius both linear in t, so the stripes open up to the right: solve for t
        c0,c1,r0,r1=np.array([88.,196]),np.array([150.,120]),508.,742.
        d=c1-c0; dr=r1-r0; ux,uy=xx-c0[0],yy-c0[1]
        qa=d@d-dr*dr; qb=-2*(ux*d[0]+uy*d[1]+r0*dr); qc=ux*ux+uy*uy-r0*r0
        t=(-qb-np.sqrt(np.maximum(qb*qb-4*qa*qc,0)))/(2*qa)
        u=t*n; i=np.clip(np.floor(u),0,n-1).astype(int); fr=u-np.floor(u); k=2*i+((fr>.68)&(fr<.80))
        g=np.clip((yy-612)/95,0,1); g=(g*g*(3-2*g))[...,None]
        rim=Q[k]*(1-g)+F[k]*g
        # field: seven broad tone-on-tone rings with hairline gaps, like tracks on a record
        v=-t*3.6; ring=np.floor(v); gap=np.minimum(v-ring,1-(v-ring))*232/3.6
        field=np.repeat(wall[None],H*W,0).reshape(H,W,3).copy()
        field[...,0]+=np.where(ring%2==0,.0,.026)-.05*(gap<.55)
        an=np.arctan2(yy-c0[1],xx-c0[0]); sh=np.exp(-((an-.72)/.17)**2)+.6*np.exp(-((an+.62)/.2)**2); sh*=np.clip((np.hypot(xx-c0[0],yy-c0[1])-60)/330,0,1)
        field[...,0]+=.055*sh; field[...,1:]*=(1+.25*sh)[...,None]
        o=np.where((t<0)[...,None],field,rim)
        o=np.where((t>1)[...,None],wall*np.array([.72,.8,.8]),o)
        out3+=rgb(o)/6
    im=out3
    r=np.random.default_rng(3); im+=(gaussian_filter(r.normal(size=(H,W)),.7)*.012)[...,None]
    Image.fromarray((im.clip(0,1)*255+.5).astype('u1')).save(out)
draw(['Room Inside a Room','Carmine Weather','The Last House on Linnet Road','Ask Me Again on Sunday','Konstrukt 5','Casa Sin Relojes','Long Way to Water','Picnic for One'],'wallpaper.png')
draw(['Lunch Break Disco','Long Way to Water','Understory','Cumulus Honey','The Last House on Linnet Road','Dizzy Is a Direction','Ask Me Again on Sunday','Room Inside a Room'],'wallpaper2.png')
