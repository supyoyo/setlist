# Big record: the disc stays whole and clear of the clock on every phone, no cover is drawn, and the pair saves
import sys,io,base64; sys.path.insert(0,'/home/claude/sleeves/ut')
from harness import phone
from PIL import Image
import pathlib
A='/home/claude/setlist-work/web/dist/index.html'; bad=0
def ok(n,c,x=''):
    global bad; bad+=not c; print('ok  ' if c else 'FAIL',n,x if not c else '')
h=pathlib.Path(A).read_text(); i=h.rindex('\n}\n</script>'); pathlib.Path('/tmp/br.html').write_text(h[:i]+'\nObject.assign(window,{tiles,LAYOUTS});\n'+h[i:])
pathlib.Path('/tmp/pic').mkdir(exist_ok=True); f=[]
SH="window.S=[];navigator.canShare=()=>true;navigator.share=async d=>{S.push(d.files.map(f=>f.name))}"
for sch,sz in(('light',(393,852)),('dark',(375,667)),('light',(440,956))):
    with phone(linked=True,app='/tmp/br.html',scheme=sch,size=sz,init=SH) as g:
        if sz[0]==393:
            r=g.evaluate("""()=>{const b=[];for(const [W,H] of [[1290,2796],[1170,2532],[1206,2622],[1320,2868],[1125,2436],[750,1334],[1080,1920],[1290,1720],[1536,2048],[138,300]])for(const clock of [true,false])for(const n of [1,2,45]){const t=tiles(W,H,n,{layout:'vinyl',clock}),d=t[0].disc,id=[W,H,clock].join();if(t.length!==1||!t[0].bare)b.push(id+' count');if(d.x-d.r<-1||d.x+d.r>W+1||d.y+d.r>H+1||d.y-d.r<(clock?H*.275:0)-1)b.push(id+' out')}return b}"""); ok('disc inside and below the clock on ten screens',not r,r)
        g.evaluate("document.querySelector('#layout-vinyl').click()"); g.wait_for_timeout(700)
        for bg in('deep','rich','light','black','white'):
            g.evaluate("b=>document.querySelector('#bg-'+b).click()",bg)
            for s in('#clock','#homescreen'):
                g.evaluate("s=>document.querySelector(s).click()",s); g.wait_for_timeout(600); p=f'/tmp/pic/br_{sz[0]}_{bg}_{s[1:]}.png'; g.locator('#phone').screenshot(path=p); f.append((sz[0],p))
        g.evaluate("()=>{document.querySelector('#bg-deep').click();document.querySelector('#clock').click()}"); g.wait_for_timeout(700)
        g.screenshot(path=f'/tmp/pic/br_{sz[0]}_page.png')
        hint=g.inner_text('#hint') if g.locator('#hint').is_visible() else ''; ok(f'{sz} hint',hint.startswith('Just the record'),hint)
        g.locator('#cv').click(position={'x':100,'y':200}); g.wait_for_timeout(700); g.screenshot(path=f'/tmp/pic/br_{sz[0]}_tap.png'); g.keyboard.press('Escape'); g.wait_for_timeout(700)
        g.evaluate("document.querySelector('#saveboth').click()"); g.wait_for_timeout(1500); ok(f'{sz} both save',g.evaluate('S.at(-1)')==['setlist-lock.png','setlist-home.png'])
        ok(f'{sz} no errors',not g.errors,g.errors)
for w in(393,375,440):
    im=[Image.open(p).convert('RGB') for q,p in f if q==w]; W,H=im[0].size; o=Image.new('RGB',(5*(W+8),2*(H+8)),'#777')
    for i,m in enumerate(im): o.paste(m,(i//2*(W+8),i%2*(H+8)))
    o.thumbnail((1700,1500)); o.save(f'/tmp/pic/br_{w}.png')
o=Image.new('RGB',(1640,900),'#777'); x=0
for n in('393_page','393_tap','375_page','440_page'): m=Image.open(f'/tmp/pic/br_{n}.png').convert('RGB'); m.thumbnail((400,890)); o.paste(m,(x,0)); x+=410
o.save('/tmp/pic/br_pages.png'); print('problems',bad)
