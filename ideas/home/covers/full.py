# For a full page of apps: the collage in the dark, with one row of covers lit in the gap above the dock
import re,pathlib
exec(open('sheet2.py').read().split("stand([12],2")[0])
stand([1,0,12,7],0,'four.png')
def lit(ks,name,dim=.2):
    s=W/4; y0=2250-round(s); im=Image.new('RGB',(W,H)); first=-(-y0//round(s)); n=0
    for r in range(-first,3):
        for i in range(4):
            k=ks[i] if r==0 else ks[4+n%(len(ks)-4)]; n+=r!=0; im.paste(sq(C[k],round(s)+1),(round(i*s),y0+r*round(s)))
    a=np.asarray(im,float)*dim; y=np.arange(H)[:,None,None]; d=np.maximum(np.maximum(y0-y,y-(y0+round(s))),0); a*=1+1.1*np.exp(-d/70)*(d>0)          # a little light spills on the neighbors
    a[y0:y0+round(s)+1]=np.asarray(im,float)[y0:y0+round(s)+1]; Image.fromarray(a.clip(0,255).astype('uint8')).save(name)
order=[1,0,12,7,17,31,2,14,33,8,30,16,34,9,20,24,38,19,13,22,28,3,5,10,21,23,25,26,27,29,32,35,36,37,39,4,6,11,15,18]
lit(order,'lit.png')
src=open('../home/show.py').read(); ns={}; exec(src[src.index("names='"):src.index("ph=lambda")],ns); css=re.search(r"page=f'''(<style>.*?</style>)'''",src,re.S)[1].replace('{{','{').replace('}}','}')
apps=(''.join(ns['app'](r*4+c,r,c) for r in range(6) for c in range(4))+ns['dock']).replace('<q>Search</q>','')
ph=lambda f,x,t:f'<figure><div class="ph"><img src="{pathlib.Path(f).resolve().as_uri()}">{x}<u></u></div><figcaption>{t}</figcaption></figure>'
clock='<div style="top:76px;left:0;right:0;text-align:center;color:#fff;font:700 20px I">Monday, December 28<br><span style="font-size:92px;line-height:1;letter-spacing:-2px">9:41</span></div>'
css=css.replace('display:flex;gap:46px','display:grid;grid-template-columns:393px 393px;gap:26px 46px')+'<style>figure{margin:0;text-align:center}figcaption{font:700 24px I;color:#2b2520;margin:22px 0 6px}</style>'
page=css+ph(sys_L%0,clock,'Your Lock Screen')+ph('lit.png',apps,'A. The lit row')+ph('lit.png','','The lit row by itself')+ph('four.png',apps,'B. The lit row, plain wall')
pathlib.Path('f.html').write_text(page)
with sync_playwright() as p:
    b=p.chromium.launch(); q=b.new_page(viewport=dict(width=912,height=1000),device_scale_factor=1.6); q.goto(pathlib.Path('f.html').resolve().as_uri()); q.wait_for_timeout(800); q.screenshot(path='/home/claude/workshop/setlist-full-page-home.png',full_page=True)
