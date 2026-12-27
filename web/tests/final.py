import random
from harness import phone,CID
from PIL import Image
def sheet(n,fs,w=393,h=760):
    o=Image.new('RGB',((w+10)*len(fs),h),'#888'); [o.paste(Image.open(f).resize((w,h)),(i*(w+10),0)) for i,f in enumerate(fs)]; o.save(n)
with phone(size=(375,667)) as g:
    f=[]; snap=lambda n:(g.wait_for_timeout(700),g.screenshot(path=f'f_{n}.png'),f.append(f'f_{n}.png'))
    g.click('#save'); snap('s1'); g.click('#st1 .save'); snap('s2'); g.click('#copyr'); g.wait_for_timeout(100); print('copy:',g.inner_text('#copyr'),g.inner_text('#copymsg')); g.click('#st2 .save'); snap('s3')
    for v in ('','me@mail.com','https://open.spotify.com/x',CID[:20]):
        g.fill('#cid',v); g.click('#go'); print(repr(v),'->',g.inner_text('#ciderr'))
    snap('s4'); g.fill('#cid','z'); print('cleared:',g.inner_text('#ciderr')=='')
    g.click('#setup [data-close]'); g.wait_for_timeout(300); g.click('#save'); g.wait_for_timeout(700); print('kept:',g.input_value('#cid'))
    g.fill('#cid',CID[:16]+' '+CID[16:]+' '); g.click('#go'); g.wait_for_selector('#agree'); g.go_back(); g.wait_for_timeout(1800); print('back:',g.inner_text('#msgt'),'|',g.inner_text('#msgb')); snap('s5')
    g.click('#msgb'); g.wait_for_timeout(700); g.click('#go'); g.click('#agree'); g.wait_for_timeout(2500); print(g.inner_text('#cap'),g.errors); sheet('f_setup.png',f,375,667)
with phone(linked=True,scheme='dark') as g:
    f=[]
    for l in ('spotlight','steps','scatter','poster','spiral','shelf','solo'):
        g.locator('#layout-'+l).dispatch_event('click'); g.wait_for_timeout(700); g.screenshot(path=f'f_{l}.png'); f.append(f'f_{l}.png') if l in('steps','scatter','poster','spiral') else 0
    g.get_by_text('Home',exact=True).click(); g.wait_for_timeout(700); g.screenshot(path='f_home.png'); f.append('f_home.png'); sheet('f_lay.png',f); print(g.errors)
for sz in ((852,393),(1280,800)):
    with phone(linked=True,size=sz,scale=1) as g: g.screenshot(path=f'f_{sz[0]}.png')
for linked in (True,False):
    with phone(linked=linked,scale=1) as g:
        r=random.Random(5); bad=0
        for i in range(450):
            g.touchscreen.tap(r.randint(2,390),r.randint(2,756))
            if 'github' not in g.url: g.goto('https://me.github.io/setlist/'); g.wait_for_timeout(500)
            if i%50==49: g.wait_for_timeout(1600); bad+=g.evaluate("document.querySelector('#phone').classList.contains('busy')")
        print('monkey',linked,'errors',g.errors,'stuck',bad)
