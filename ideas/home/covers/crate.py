# The dock is the crate: the Lock Screen's wooden front stays put, and four whole sleeves stand on its edge. All 24 app places stay free.
src_=open('space.py').read(); exec(src_[:src_.index("glass('glass.png')")]); exec(src_[src_.index("G=dict("):src_.index("al={8:")])
WOOD=Image.open('/home/claude/setlist-work/ideas/one-record/img/wood.webp').convert('RGB')
def crate_home(ks,n,name,size=78,top=744):
    im=ground(wall(n)); s=size*U; y=(top-size)*U
    d=Image.new('L',(W,H),0); q=ImageDraw.Draw(d)
    for c in range(4): x=(X(c)+30-size/2)*U; q.rectangle((x+4,y+16,x+s-4,y+s),fill=150)
    im.paste(Image.new('RGB',(W,H)),(0,0),d.filter(ImageFilter.GaussianBlur(20)))
    for c,k in enumerate(ks): im.paste(sq(C[k],s),(round((X(c)+30-size/2)*U),y))
    w,h=377*U,(852-top+20)*U; f=Image.new('RGB',(w,h)); p=WOOD.resize((round(w*1.12),h//2+2),Image.LANCZOS); f.paste(p,(-60,0)); f.paste(p.transpose(Image.FLIP_LEFT_RIGHT),(-30,h//2))
    a=np.asarray(f,float); v=np.linspace(0,1,h)[:,None,None]; a=a*(1.06-.34*v); a[:5]=a[:5]*1.35+18; j=h//2; a[j-4:j+2]*=.45; a[j+2:j+5]*=1.2; f=Image.fromarray(a.clip(0,255).astype('uint8'))
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h+60),18,fill=255)
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rectangle((24,top*U-6,24+w,H),fill=150); sh=sh.filter(ImageFilter.GaussianBlur(9)); im.paste(Image.new('RGB',(W,H)),(0,0),sh); im.paste(f,(24,top*U),m); im.save(name)
if __name__=='__main__':
    crate_home([1,0,12,7],0,'c0.png'); crate_home([12,1,2,14],2,'c2.png')
    clock='<div style="top:76px;left:0;right:0;text-align:center;color:#fff;font:700 20px I">Monday, December 28<br><span style="font-size:92px;line-height:1;letter-spacing:-2px">9:41</span></div>'
    page=css+ph(sys_L%0,clock,'Lock Screen, as now')+ph('c0.png',apps(),'Home Screen, all 24 apps')+ph(sys_L%2,clock,'Another crate')+ph('c2.png',apps(),'Its Home Screen')
    pathlib.Path('c.html').write_text(page)
    with sync_playwright() as p:
        b=p.chromium.launch(); q=b.new_page(viewport=dict(width=912,height=1000),device_scale_factor=1.6); q.goto(pathlib.Path('c.html').resolve().as_uri()); q.wait_for_timeout(1000); q.screenshot(path='/home/claude/workshop/setlist-crate-dock.png',full_page=True)
