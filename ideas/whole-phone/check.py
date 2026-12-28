# Walks through the whole phone and takes pictures
from playwright.sync_api import sync_playwright
from PIL import Image
import pathlib,shutil; R=pathlib.Path(__file__).resolve().parent; T=pathlib.Path('/tmp/whole'); shutil.rmtree(T,ignore_errors=True); shutil.copytree(R.parent/'one-record/img',T/'img'); shutil.copy(R/'index.html',T); bad=0
def ok(n,v):
    global bad; bad+=not v; print('ok  ' if v else 'BAD ',n)
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,(w,h) in enumerate(((393,700),(360,570),(1200,800))):
        c=b.new_context(viewport=dict(width=w,height=h),device_scale_factor=2,has_touch=True); g=c.new_page(); err=[]; g.on('pageerror',lambda e:err.append(str(e))); g.goto((T/'index.html').as_uri()); g.wait_for_timeout(1200); f=[]
        def snap(s): g.screenshot(path=f'/tmp/w{n}_{s}.png'); f.append(f'/tmp/w{n}_{s}.png')
        lab=lambda:g.get_attribute('#sl','aria-label'); cap=lambda:g.inner_text('#cap'); W=g.wait_for_timeout
        snap('lock'); g.click('#flip',position=dict(x=80,y=200)); W(700); ok('flip',g.get_attribute('#wl','src')!='img/lock2.webp')
        g.click('#ul'); W(600); snap('home'); a=lab(); g.click('#sl'); W(800); ok('tap: next record, tucked in',lab()!=a and 'tucked' in lab())
        g.click('[data-app=music]'); W(500); g.click('[data-p="1"]'); W(200); snap('music'); g.click('#music [data-home]'); W(2300); ok('leaving Spotify: record out','Carmine' in lab() and 'playing' in lab()); snap('out')
        g.click('#sl'); W(900); ok('tap again: another, tucked in','tucked' in lab()); g.click('#sl'); W(1500); ok('and back','Carmine' in lab() and 'playing' in lab())
        g.click('[data-app=music]'); W(400); g.click('[data-p="5"]'); g.click('#ml'); W(500); snap('player'); ok('locked from Spotify: not noticed','Carmine' in lab()); g.click('#ul'); W(500); snap('late'); g.click('#sl'); W(1500); ok('tap catches up','Casa' in lab() and 'playing' in lab())
        g.click('#hr'); W(1000); ok('an hour later: same sleeve, tucked in','Casa' in lab() and 'tucked' in lab()); g.click('[data-app=music]'); W(400); g.click('[data-p="99"]'); g.click('#music [data-home]'); W(1200); ok('podcast changes nothing','Casa' in lab() and 'tucked' in lab())
        g.click('[data-m="0"]'); g.click('[data-app=music]'); W(400); g.click('[data-p="1"]'); g.click('#music [data-home]'); W(1200); ok('decoration only: ignores music','Casa' in lab()); g.click('#sl'); W(900); ok('and still flips','Casa' not in lab() and 'tucked' in lab())
        g.click('[data-app=set]'); W(500); snap('set'); g.click('#fresh'); W(400); g.click('#set [data-home]'); W(500)
        ok(f'{w}: errors {err}',not err); ok('fits',g.evaluate('document.documentElement.scrollWidth<=innerWidth && document.documentElement.scrollHeight<=innerHeight+1'))
        ims=[Image.open(x).convert('RGB') for x in f]; ims=[i.resize((round(i.width*600/i.height),600)) for i in ims]; S=Image.new('RGB',(sum(i.width+8 for i in ims),600),'#777'); x=0
        for i in ims: S.paste(i,(x,0)); x+=i.width+8
        S.save(f'/tmp/whole{n}.png'); c.close()
print(bad,'problems')
