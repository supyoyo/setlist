import re,pathlib,colorsys
from draw import *
from playwright.sync_api import sync_playwright
sys_L='/home/claude/setlist-work/ideas/one-record/img/lock%d.webp'
def wall(n):                          # the wall color of the matching Lock Screen
    i=np.asarray(Image.open(sys_L%n).convert('RGB').resize((393,852)),float); c=i[300:420,2:10].mean((0,1)); return c
def ground(c):
    im=grad(tuple(c*1.32),tuple(c*.92)); return im
def shade(im,y,h):
    s=Image.new('L',(W,H),0); ImageDraw.Draw(s).rectangle((0,y,W,y+h),fill=190); s=s.filter(ImageFilter.GaussianBlur(34)); im.paste(Image.new('RGB',(W,H)),(0,0),s)
def stand(ks,n,name):                 # 1, 2 or 4 whole covers across the screen; one reaches the bottom edge, the others end above the dock
    c=wall(n); im=ground(c); k=len(ks); s=round(W/k); y=H-s if k==1 else 2250-s; shade(im,y,s)
    for i,a in enumerate(ks): im.paste(sq(C[a],s+1),(round(i*W/k),y))
    im.save(name)
stand([12],2,'big.png'); stand([2],5,'big2.png'); stand([0,12],1,'pair.png'); stand([1,0,12,7],0,'four.png')
def night(ks,name):
    im=Image.new('RGB',(W,H)); s=W//3
    for i in range(21): im.paste(sq(C[ks[i%len(ks)]],s),(i%3*s,H-(7-i//3)*s))
    a=np.asarray(im,float); y=np.linspace(0,1,H); lit=np.clip((y-.745)/.12,0,1); lit=lit*lit*(3-2*lit); g=.23+.77*lit; a=a*g[:,None,None]; Image.fromarray(a.clip(0,255).astype('uint8')).save(name)
night([17,31,2,14,33,8,30,12,34,9,20,24,38,19,13,22,28,3,1,7,0],'night.png')
src=open('../home/show.py').read(); ns={}; exec(src[src.index("names='"):src.index("ph=lambda")],ns); css=re.search(r"page=f'''(<style>.*?</style>)'''",src,re.S)[1].replace('{{','{').replace('}}','}')
apps=lambda n:''.join(ns['app'](r*4+c,r,c) for r in range(n) for c in range(4))+ns['dock']
ph=lambda f,x,t:f'<figure><div class="ph"><img src="{pathlib.Path(f).resolve().as_uri()}">{x}<u></u></div><figcaption>{t}</figcaption></figure>'
css=css.replace('display:flex;gap:46px','display:grid;grid-template-columns:393px 393px;gap:20px 46px')
page=css+'<style>figure{margin:0;text-align:center}h2{font:700 34px I;margin:22px 0 4px;grid-column:1/3;color:#221d19}figcaption{font:700 21px I;color:#3b342e;margin:20px 0 6px}</style><h2>1. Front row</h2>'+ph('big.png',apps(4),'One cover, up to 16 apps')+ph('big2.png',apps(4),'Another album')+ph('pair.png',apps(5),'Two covers, up to 20 apps')+ph('four.png',apps(6),'Four covers, up to 24 apps')+'<h2>2. Lit from below</h2>'+ph('night.png','','By itself')+ph('night.png',apps(6),'With 24 apps')
pathlib.Path('p.html').write_text(page)
with sync_playwright() as p:
    b=p.chromium.launch(); q=b.new_page(viewport=dict(width=912,height=1000),device_scale_factor=1.4); q.goto(pathlib.Path('p.html').resolve().as_uri()); q.wait_for_timeout(800); q.screenshot(path='/home/claude/workshop/setlist-cover-homes.png',full_page=True)
