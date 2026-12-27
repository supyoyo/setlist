import sys; sys.path.insert(0,'/home/claude/sleeves/ut')
from harness import phone
from PIL import Image
A='/home/claude/sleeves/swarm/final/dist/index.html'
L='ranked spotlight grid wall steps scatter poster spiral shelf record solo'.split()
for sch,size in(('light',(393,760)),('dark',(375,667))):
    with phone(linked=True,scheme=sch,size=size,app=A) as g:
        ims=[]
        for scr in('#clock','#homescreen'):
            g.locator(scr).dispatch_event('click'); g.wait_for_timeout(400)
            for l in L:
                g.locator('#layout-'+l).dispatch_event('click'); g.wait_for_timeout(650); f=f'/tmp/pic/{sch}_{scr[1:]}_{l}.png'; g.locator('#phone').screenshot(path=f); ims.append(Image.open(f).convert('RGB'))
        w,h=ims[0].size; o=Image.new('RGB',((w+8)*11,(h+8)*2),'#777')
        for i,m in enumerate(ims): o.paste(m.resize((w,h)),(i%11*(w+8),i//11*(h+8)))
        o.thumbnail((2000,2000)); o.save(f'/tmp/pic/sheet_{sch}.png'); print(sch,g.errors)
