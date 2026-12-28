# What an expanded cover would look like. Uses an invented cover; the extra sky is painted by code, not by an AI.
src_=open('space.py').read(); exec(src_[:src_.index("glass('glass.png')")]); exec(src_[src_.index("G=dict("):src_.index("al={8:")])
def sky(name):
    c=np.asarray(sq(C[12],W),float); top=H-W; im=np.zeros((H,W,3)); im[top:]=c
    e=c[4:40].mean(0); k=121; pad=np.pad(e,((k//2,k//2),(0,0)),'edge'); e=np.stack([np.convolve(pad[:,i],np.ones(k)/k,'valid') for i in range(3)],1); mean=e.mean(0)
    t=np.linspace(0,1,top)[:,None,None]; up=np.array([9,20,44.]); g=(up*(1-t**1.3)+mean*t**1.3)+(e-mean)[None]*t**3
    r=np.random.default_rng(3); n=c[:240].mean(2); n=(c[:240]-np.asarray(Image.fromarray(c[:240].astype('uint8')).filter(ImageFilter.GaussianBlur(6)),float)).std(); g=g+r.normal(0,n,(top,W,1)); im[:top]=g
    out=Image.fromarray(im.clip(0,255).astype('uint8')); d=Image.new('L',(W,H),0); q=ImageDraw.Draw(d)
    for _ in range(150): x,y,s=r.integers(0,W),r.integers(0,top),r.choice([1.2,1.6,2.2,3]); q.ellipse((x-s,y-s,x+s,y+s),fill=int(r.integers(90,230)))
    out.paste(Image.new('RGB',(W,H),(226,236,245)),(0,0),d)
    b=np.asarray(out,float); j=np.arange(-30,31)[:,None,None]; m=np.asarray(out.crop((0,top-90,W,top+90)).filter(ImageFilter.GaussianBlur(14)),float)[60:121]; w_=np.exp(-(j/14.)**2)*.7; b[top-30:top+31]=b[top-30:top+31]*(1-w_)+(m+r.normal(0,n,(61,W,1)))*w_; Image.fromarray(b.clip(0,255).astype('uint8')).save(name)
sky('sky.png'); sq(C[12],W).save('cov.png')
cover=f'<img src="{pathlib.Path("cov.png").resolve().as_uri()}" style="inset:auto;left:0;top:230px;width:393px;height:393px">'
page=css+'<style>.pl{background:#c9c5bf!important;box-shadow:none!important;border-radius:0!important}</style>'+f'<figure><div class="ph pl">{cover}</div><figcaption>The square cover</figcaption></figure>'+ph('sky.png',apps(),'Expanded, with 24 apps')
pathlib.Path('e.html').write_text(page)
with sync_playwright() as p:
    b=p.chromium.launch(); q=b.new_page(viewport=dict(width=912,height=1000),device_scale_factor=1.6); q.goto(pathlib.Path('e.html').resolve().as_uri()); q.wait_for_timeout(1000); q.screenshot(path='/home/claude/workshop/setlist-expanded-cover.png',full_page=True)
