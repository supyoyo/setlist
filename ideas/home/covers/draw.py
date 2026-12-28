# Home Screens with real, whole covers. Invented albums.
from PIL import Image,ImageDraw,ImageFilter
import glob,colorsys,numpy as np
W,H=1179,2556
P=sorted(glob.glob('/home/claude/sleeves/ut/art/*.jpg')); C=[Image.open(p).convert('RGB') for p in P]
def stat(c):
    a=np.asarray(c.resize((24,24)),float)/255; h=[colorsys.rgb_to_hsv(*p) for p in a.reshape(-1,3)]; x=sum(np.cos(2*np.pi*q[0])*q[1]*q[2] for q in h); y=sum(np.sin(2*np.pi*q[0])*q[1]*q[2] for q in h); return a.mean(),(np.arctan2(y,x)/2/np.pi)%1,np.hypot(x,y)/576,a.reshape(-1,3).mean(0)
S=[stat(c) for c in C]

def grad(top,bot,h=H): 
    a=np.linspace(0,1,h)[:,None,None]; g=np.array(top)*(1-a)+np.array(bot)*a; n=np.random.default_rng(1).normal(0,.8,(h,W,1)); return Image.fromarray(np.clip(np.broadcast_to(g,(h,W,3))+n,0,255).astype('uint8'))
def tone(c,l):
    m=stat(c)[3]; m=m/max(m.max(),.05); return tuple(255*l*(.35+.65*m))
sq=lambda c,s:c.resize((s,s),Image.LANCZOS)
def edge(c,row=0): # mean color of a cover's top line, to continue it upward
    return np.asarray(c.resize((64,64)),float)[row].mean(0)
def one(k,name):                      # a cover as wide as the screen, standing on the bottom edge
    c=sq(C[k],W); t=edge(C[k])*.62; im=grad(tone(C[k],.13),tuple(t)); im.paste(c,(0,H-W)); d=Image.new('L',(W,H),0); ImageDraw.Draw(d).rectangle((0,H-W-4,W,H-W),fill=150); d=d.filter(ImageFilter.GaussianBlur(26)); d.paste(0,(0,H-W,W,H)); im.paste(Image.new('RGB',(W,H)),(0,0),d); im.save(name)
def row(ks,name,base):                # four covers side by side, in the space above the dock
    im=grad(tone(C[base],.2),tone(C[base],.13)); y=1968; s=W//4+1; sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rectangle((0,y,W,y+s),fill=170); sh=sh.filter(ImageFilter.GaussianBlur(30)); im.paste(Image.new('RGB',(W,H)),(0,0),sh)
    for i,k in enumerate(ks): im.paste(sq(C[k],s),(round(i*W/4),y))
    im.save(name)
def hues(ks,name,cols=3):             # a collage of covers that share a color, darkest at the top
    s=W//cols; n=-(-H//s); im=Image.new('RGB',(W,H)); off=(H-n*s)//2
    for i in range(n*cols): im.paste(sq(C[ks[i%len(ks)]],s+1),(i%cols*s,off+i//cols*s))
    im.save(name)
def night(ks,name):                   # the collage, lit from below
    im=Image.new('RGB',(W,H)); s=W//3; n=7; 
    for i in range(21): im.paste(sq(C[ks[i%len(ks)]],s),(i%3*s,H-(n-i//3)*s))
    a=np.asarray(im,float); y=np.linspace(0,1,H); lit=np.clip((y-.66)/.2,0,1); lit=lit*lit*(3-2*lit); g=.2+.8*lit; a=a*g[:,None,None]+np.array([10,9,12])*(1-g)[:,None,None]; Image.fromarray(a.clip(0,255).astype('uint8')).save(name)
if __name__=='__main__':
    ix={p.split('/')[-1]:i for i,p in enumerate(P)}
    import json,sys; json.dump(ix,open('ix.json','w'))
    T=Image.new('RGB',(8*150,150*(-(-len(C)//8))))
    for i,c in enumerate(C): T.paste(sq(c,150),(i%8*150,i//8*150))
    T.save('/tmp/all.png')
