# Top five: covers whole and apart on every screen, record clear of the clock, few albums handled, pair saves
import sys,pathlib; sys.path.insert(0,'/home/claude/sleeves/ut')
from harness import phone
from PIL import Image
A='/home/claude/setlist-work/web/dist/index.html'; bad=0
def ok(n,c,x=''):
    global bad; bad+=not c; print('ok  ' if c else 'FAIL',n,x if not c else '')
h=pathlib.Path(A).read_text(); i=h.rindex('\n}\n</script>'); pathlib.Path('/tmp/tf.html').write_text(h[:i]+'\nObject.assign(window,{tiles,LAYOUTS});\n'+h[i:])
pathlib.Path('/tmp/pic').mkdir(exist_ok=True); f=[]
SH="window.S=[];navigator.canShare=()=>true;navigator.share=async d=>{S.push(d.files.map(f=>f.name))}"
for sch,sz in(('light',(393,852)),('dark',(375,667)),('light',(440,956))):
    with phone(linked=True,app='/tmp/tf.html',scheme=sch,size=sz,init=SH) as g:
        if sz[0]==393:
            r=g.evaluate("""()=>{const b=[];for(const [W,H] of [[1290,2796],[1170,2532],[1206,2622],[1320,2868],[1125,2436],[750,1334],[1080,1920],[1290,1720],[1536,2048],[138,300]])for(const clock of [true,false])for(const n of [0,1,2,4,5,6,45]){const t=tiles(W,H,n,{layout:'five',clock}),id=[W,H,clock,n].join();if(t.length!==(n>4?5:n?1:0))b.push(id+' count');for(const p of t){if(p.x<-1||p.y<(clock?H*.275:0)-1||p.x+p.s>W+1||p.y+p.s>H+1)b.push(id+' out');for(const q of t)if(p!==q&&Math.min(p.x+p.s,q.x+q.s)-Math.max(p.x,q.x)>.6&&Math.min(p.y+p.s,q.y+q.s)-Math.max(p.y,q.y)>.6)b.push(id+' overlap')}const d=t[0]?.disc;if(d&&(d.x-d.r<-1||d.x+d.r>W+1||d.y+d.r>(clock?H*.875:H)+1))b.push(id+' disc')}return b}"""); ok('whole, apart, clear of clock and buttons, ten screens',not r,r[:8])
        g.evaluate("document.querySelector('#layout-five').click()"); g.wait_for_timeout(700)
        for bg in('deep','rich','light','black'):
            g.evaluate("b=>document.querySelector('#bg-'+b).click()",bg)
            for s in('#clock','#homescreen'):
                g.evaluate("s=>document.querySelector(s).click()",s); g.wait_for_timeout(600); p=f'/tmp/pic/tf_{sz[0]}_{bg}_{s[1:]}.png'; g.locator('#phone').screenshot(path=p); f.append((sz[0],p))
        g.evaluate("()=>{document.querySelector('#bg-deep').click();document.querySelector('#clock').click()}"); g.wait_for_timeout(700); g.screenshot(path=f'/tmp/pic/tf_{sz[0]}_page.png')
        ok(f'{sz} hint',g.inner_text('#hint').startswith('Your first five'))
        g.evaluate("document.querySelector('#saveboth').click()"); g.wait_for_timeout(1500); ok(f'{sz} both save',g.evaluate('S.at(-1)')==['setlist-lock.png','setlist-home.png']); ok(f'{sz} no errors',not g.errors,g.errors)
ims=[Image.open(p).convert('RGB') for q,p in f if q!=440]; o=Image.new('RGB',(8*214,2*440),'#777')
for i,m in enumerate(ims): m.thumbnail((208,440)); o.paste(m,(i%8*214,i//8*440))
o.save('/tmp/pic/tf.png'); print('problems',bad)
