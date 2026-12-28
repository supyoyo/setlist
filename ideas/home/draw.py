# Glassine: python3 draw.py <main album> <comma list of neighbours> out.png
import sys,json,numpy as np,cv2
W,H,S=1179,2556,3.0
D=json.load(open('/home/claude/setlist-work/iphone/fixtures/crate.json'))['albums']
A=D[int(sys.argv[1])]; NB=[D[int(i)] for i in sys.argv[2].split(',')]
rng=np.random.default_rng(A['seed']%2**32)
def rgb(lab):  # oklab -> linear rgb
    lab=np.asarray(lab,np.float32)
    M=np.array([[1,.3963377774,.2158037573],[1,-.1055613458,-.0638541728],[1,-.0894841775,-1.291485548]],np.float32)
    N=np.array([[4.0767416621,-3.3077115913,.2309699292],[-1.2684380046,2.6097574011,-.3413193965],[-.0041960863,-.7034186147,1.707614701]],np.float32)
    return np.clip(((lab@M.T)**3)@N.T,0,1)
def lch(l,c,h): h=np.radians(h); return np.array([l,c*np.cos(h),c*np.sin(h)],np.float32)
def noise(sx,sy,h=H,w=W):
    q=max(1,int(min(sx,sy)/3)); n=rng.standard_normal((h//q+2,w//q+2)).astype(np.float32)
    n=cv2.GaussianBlur(n,(0,0),sx/q,sigmaY=sy/q); n=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)
    return (n-n.mean())/n.std()
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
blur=lambda im,s:cv2.GaussianBlur(im,(0,0),s)
mix=lambda a,b,t:a+(b-a)*(t[...,None] if np.ndim(t)==2 else t)
Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); y=Yp/S; x=Xp/S
rich=np.array(A['ground_oklch']['rich']); hue=rich[2]; chroma=min(rich[1],.115)
pal=[np.array(p,np.float32) for p in A['palette_oklab']]

# --- the back of the crate, in shade: wood rim, then the sleeves behind
wood=cv2.imread('/home/claude/setlist-work/ideas/one-record/img/wood.webp')[...,::-1].astype(np.float32)/255
wood=cv2.resize(wood**2.2,(W+200,170),interpolation=cv2.INTER_CUBIC)[:,100:100+W]
img=np.zeros((H,W,3),np.float32)+np.array([.006,.004,.003])
def sleeve(top,a,shade,tilt=0,amb=1.0):
    """a filed sleeve seen from the front and above: lit top edge, face falling into shade"""
    global img
    e=top+tilt*(x-196)/196
    # shadow on whatever stands behind
    sh=np.exp(-np.clip(e-y,0,99)/7)*(y<e)
    img*=(1-.62*sh)[...,None]
    p=[np.array(q,np.float32) for q in a['palette_oklab']]
    c=p[0].copy(); c[0]=np.clip(c[0],.3,.8)
    d=y-e; f=(d>.1)
    face=c.copy(); 
    g=np.exp(-np.clip(d,0,999)/22)
    L=c[0]*(.56+.40*g)*shade
    lab=np.stack([L,c[1]*(.6+.3*g)*shade,c[2]*(.6+.3*g)*shade],-1)
    # a printed stripe from the album's second colour, as on the Lock Screen
    q=p[1%len(p)]; st=ss(6.2,6.5,d)*(1-ss(8.6,8.9,d)); lab=mix(lab,q*np.array([.85*shade,.8*shade,.8*shade],np.float32),st*.9)
    col=rgb(lab)*(1+.035*card)[...,None]
    img=np.where(f[...,None],col,img)
    lip=ss(-.35,.4,d)*(1-ss(1.7,2.3,d))      # board thickness catching the light
    hi=rgb(np.array([min(.95,c[0]+.17),c[1]*.8,c[2]*.8]))*shade**1.5
    img=mix(img,hi*(1+.05*card[...,None])*(.72+.28*np.exp(-((x-130)/170)**2))[...,None],lip)
card=noise(1.2,1.2)*.5+noise(9,2)*.5
rim=wood*np.linspace(1.35,.6,170)[:,None,None]
img[:48]=rim[60:108]; img[48:51]*=.25
img[48:]*=ss(-10,60,y[48:]*1.0)[...,None]
for k,t in enumerate((18,27,37,48)): sleeve(t,NB[k%len(NB)],.60+.07*k,tilt=(.5,-.4,.3,-.5)[k])

# --- the record
R,cx,cy=292.,203.,313.
r=np.hypot(x-cx,y-cy); th=np.arctan2(y-cy,x-cx)
P=sorted(pal,key=lambda p:-np.hypot(p[1],p[2])); c0=pal[0]; c1=pal[1%len(pal)]; kind=A['pressing']
if kind=='smoke': n=noise(120,60)+.25*noise(40,28); n=n+1.1*np.exp(-(((x-215)/75)**2+((y-55)/45)**2)); m=ss(-1.7,.35,n)**1.2; rec=mix(np.broadcast_to(np.array([.13,0,0],np.float32),(H,W,3)),c0,m)
elif kind=='splatter':
    m=np.zeros((H,W),np.float32)
    for _ in range(420):
        a=rng.uniform(-np.pi,np.pi); d=rng.uniform(100,290)*S; l=rng.gamma(1.4,16)*S; w=rng.uniform(.6,3.2)*S
        q=(int((cx*S+d*np.cos(a))),int(cy*S+d*np.sin(a))); cv2.ellipse(m,q,(int(l/2+w),max(1,int(w))),np.degrees(a),0,360,float(rng.choice([1.,2.])),-1,cv2.LINE_AA)
    rec=mix(np.broadcast_to(c0,(H,W,3)),c1,np.clip(m,0,1)*(m<1.5)); rec=mix(rec,pal[-1],(m>=1.5)*1.)
elif kind=='split': m=ss(-.4,.4,(x-cx)*np.sin(.72)+(y-cy)*np.cos(.72)); rec=mix(np.broadcast_to(c0,(H,W,3)),c1,m)
elif kind in('marble','swirl','blob','camo'): m=ss(-.06,.06,noise(62,62)+.4*noise(26,26)); rec=mix(np.broadcast_to(c0,(H,W,3)),c1,m)
else: rec=np.broadcast_to(c0,(H,W,3)).copy()
rec=np.asarray(rec,np.float32)
base=rgb(rec); 
gro=.5+.5*np.sin(r*2*np.pi/1.15); bands=np.zeros_like(r)
for b in (281,243,208,168,131): bands+=np.exp(-((r-b)/.8)**2)
spec=sum(a*np.exp(-((np.angle(np.exp(1j*(th-t))))/w)**2) for t,w,a in((-2.05,.16,.55),(-1.78,.05,.35),(-.98,.13,.28),(1.1,.2,.4)))
grown=(r<279)
recL=base*(.80+.13*gro*grown)[...,None]*(1-.5*bands)[...,None]+(spec*(.4+.6*gro)*.38)[...,None]
edge=np.exp(-((r-R+1.6)/1.0)**2); recL=recL+(edge*(.16+.3*ss(-.2,.9,-np.sin(th))))[...,None]
lab_=(r<97); recL=np.where(lab_[...,None],np.array([.012,.012,.014]),recL)
disc=1-ss(R-.4,R+.3,r)
sh=ss(R+16,R-6,np.hypot(x-cx-2,y-cy+0)); img*=(1-.65*sh)[...,None]
img=mix(img,recL,disc)

# --- the glassine inner sleeve in front of it, tinted by the album
edgeY=70+1.1*np.sin(x/61+.6)+.5*np.sin(x/23)
pm=ss(-.25,.25,y-edgeY)
light=np.exp(-(((x-110)/330)**2+((y-190)/390)**2))
fall=1-ss(430,665,y)
G=np.stack([.30+.150*light+.03*fall,]*3,-1); G[...,1]=np.cos(np.radians(hue))*chroma*(.72+.50*light); G[...,2]=np.sin(np.radians(hue))*chroma*(.72+.50*light)
# record glowing through: sharper where the paper touches the disc near the mouth
under=np.where(lab_[...,None],np.array([.17,0,0],np.float32),rec)*disc[...,None]
b1=blur(np.asarray(under,np.float32),9); b2=blur(np.asarray(under,np.float32),30); da=blur(disc.astype(np.float32),9)
touch=1-ss(75,330,y); thru=mix(b2,b1,.45+.55*touch)
T=thru.copy(); T[...,0]=.235+.335*np.clip(thru[...,0],0,.86)+.05*light+blur((spec*disc*(1-lab_)).astype(np.float32),14)*.11   # squeezed so white names always read
T[...,1:]*=.80; T[...,0]+=.012*blur((gro*grown*(r>101)).astype(np.float32),.6)*da
neu=np.clip(1-np.hypot(T[...,1],T[...,2])/.07,0,1)[...,None]; dk=1-ss(.2,.6,b2[...,0])[...,None]; T[...,0]-=.045*dk[...,0]; T[...,1:]+=neu*(1-.62*dk)*lch(0,chroma*.95,hue)[1:]   # greys take the paper's tint, not mud
amt=da*(.72*(1-.50*ss(300,640,y))+.10*touch)
lab=mix(G,T,amt)
# relief: rim of disc pressed into the paper, creases, fibre
h=blur(((1-ss(R-3,R+7,r))*3.2+(1-ss(94,101,r))*1.2+np.exp(-((r-281)/3)**2)*.5).astype(np.float32),5)
h+=noise(120,170)*2.6+noise(30,46)*.32
cre=np.zeros((H,W),np.float32)
for _ in range(15):   # soft folds: sharp along the crease, dying away at both ends
    px,py=rng.uniform(0,393),rng.uniform(60,640); a=rng.normal(1.25,.45); ln=rng.uniform(45,150)
    u=(x-px)*np.cos(a)+(y-py)*np.sin(a); v=-(x-px)*np.sin(a)+(y-py)*np.cos(a)+u*u*rng.normal(0,.0006)
    cre+=np.exp(-np.sqrt(v*v+.5)/rng.uniform(7,20))*np.exp(-(u/ln)**2)*rng.uniform(.5,1.3)*rng.choice([-1,1])
h+=cre*2.6
gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8
rel=np.clip(-(gx*.5+gy*.9)*-1,-.4,.4)
fib=noise(1,5)*.5+noise(5,1)*.4+noise(.8,.8)*.5
lab[...,0]+=np.clip(rel*.62,-.055,.06)+fib*.0045
# folded side seam, double thickness
for sx,w in((377.,99),): 
    s=ss(sx-.4,sx+.4,x+ (y-300)*.004); lab[...,0]+=s*.022-np.exp(-((x+(y-300)*.004-sx+1.5)/2.2)**2)*.02
paper=rgb(lab); lum=paper@np.array([.2126,.7152,.0722],np.float32); paper=paper*np.minimum(1,.158/np.maximum(blur(lum,12),1e-4))[...,None]   # white names keep 4.5:1 on any album
lip=ss(0,.3,y-edgeY)*(1-ss(.8,1.6,y-edgeY)); paper=mix(paper,rgb(lch(.80,.05,hue)),lip*.8)
paper=paper+rgb(lch(.6,.09,hue))*(np.exp(-np.clip(y-edgeY,0,99)/7)*.10)[...,None]
paper=paper*(1-.80*ss(560,668,y))[...,None]                       # falls into the crate
shadow=np.exp(-np.clip(edgeY-y,0,99)/5)*(y<edgeY); img*=(1-.5*shadow)[...,None]
img=mix(img,paper,pm)

# --- the sleeves filed in front, tight, coming towards the camera
tops=(661,675,693,716,745,784)
for k,t in enumerate(tops): sleeve(t,NB[(k+4)%len(NB)],.84+.03*k,tilt=(.9,-.8,.6,-1.1,.8,-.3)[k])
# light on the whole
img*=(1-.22*np.clip(((x-196)/240)**2,0,1))[...,None]
img*=(1-.45*ss(745,852,y))[...,None]
out=np.where(img<=.0031308,img*12.92,1.055*np.clip(img,1e-6,1)**(1/2.4)-.055)
out+=rng.normal(0,.0055,(H,W,1))
cv2.imwrite(sys.argv[3],(np.clip(out,0,1)[...,::-1]*255+.5).astype(np.uint8))
# name contrast in the six rows
lin=(np.clip(out,0,1)**2.2)@np.array([.2126,.7152,.0722])
print('worst name contrast',[round(min(1.05/(np.percentile(lin[int((80+r*97+65)*3):int((80+r*97+80)*3),int((12+c*93)*3):int((102+c*93)*3)],95)+.05) for c in range(4)),1) for r in range(6)])
