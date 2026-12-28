# Uses every part of the demo and takes pictures
from playwright.sync_api import sync_playwright
from PIL import Image
import pathlib; P=pathlib.Path(__file__).parent/'index.html'; f=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,(w,h) in enumerate(((393,700),(360,580),(1100,760))):
        c=b.new_context(viewport=dict(width=w,height=h),device_scale_factor=2,has_touch=True); g=c.new_page(); err=[]; g.on('pageerror',lambda e:err.append(str(e))); g.goto(P.as_uri()); g.wait_for_timeout(1500)
        def snap(s,force=False):
            if n==0 or force: g.screenshot(path=f'/tmp/one_{n}_{s}.png'); f.append(f'/tmp/one_{n}_{s}.png')
        cap=lambda:g.inner_text('#cap'); snap('a',True)
        g.click('#wid .hit'); g.wait_for_timeout(600); g.click('#p3'); g.click('#p3'); snap('play',True); g.click('#ps'); g.wait_for_timeout(1800); snap('half',True); print(cap())
        g.click('#day'); print(cap()); g.click('#wid .hit'); g.wait_for_timeout(500); g.click('#pe'); g.click('#ps'); g.wait_for_timeout(3500); snap('next'); print(cap(),'|',g.inner_text('.nm'))
        for _ in range(3): g.click('#day'); g.wait_for_timeout(100)
        g.wait_for_timeout(1500); print(g.inner_text('.nm')); g.click('#lk'); g.wait_for_timeout(500); g.click('#flip'); g.wait_for_timeout(700); snap('lock')
        g.click('[data-v=few]'); g.wait_for_timeout(500); snap('few',True); g.click('#wid .hit >> nth=0'); g.wait_for_timeout(500); g.click('#pe'); g.click('#ps'); g.wait_for_timeout(2500); snap('few2'); print(cap())
        g.click('[data-v=crate]'); g.wait_for_timeout(400); g.click('#flipw'); g.wait_for_timeout(1500); snap('crate')
        g.click('[data-v=side]'); g.wait_for_timeout(400); snap('side'); g.click('#wid .hit >> nth=1'); g.wait_for_timeout(500); g.click('#p3'); g.wait_for_timeout(2800); snap('side2'); g.click('[data-b]'); g.wait_for_timeout(500); g.click('#p3'); g.wait_for_timeout(2800); print(cap())
        print(w,'errors',err,'overflow',g.evaluate('[document.documentElement.scrollWidth-innerWidth,document.documentElement.scrollHeight-innerHeight]')); c.close()
ims=[Image.open(x).convert('RGB') for x in f]; ims=[i.resize((round(i.width*620/i.height),620)) for i in ims]; rows=[ims[:7],ims[7:]]; W=max(sum(i.width+8 for i in r) for r in rows); S=Image.new('RGB',(W,1250),'#888')
for k,r in enumerate(rows):
    x=0
    for i in r: S.paste(i,(x,k*628)); x+=i.width+8
S.save('/tmp/one.png')
