# Save both: the right two pictures, in the right order, from either screen, and sharing or cancelling behaves
import sys,hashlib,base64; sys.path.insert(0,'/home/claude/sleeves/ut')
from harness import phone
from PIL import Image
import io, numpy as np
A='/home/claude/setlist-work/web/dist/index.html'
I="""window.S=[];navigator.canShare=()=>true;navigator.share=async d=>{const o=[];for(const f of d.files)o.push([f.name,await new Promise(r=>{const x=new FileReader();x.onload=()=>r(x.result.split(',')[1]);x.readAsDataURL(f)})]);S.push(o);if(window.CANCEL)throw new DOMException('x','AbortError')}"""
pic=lambda f:np.asarray(Image.open(io.BytesIO(base64.b64decode(f[1]))).convert('RGB')).astype(int)
# Gradients are smoothed slightly differently off screen: at most 2 of 255. The other screen's picture differs in 32% or more of its pixels.
same=lambda a,b:a.shape==b.shape and abs(a-b).max()<=2
bad=0
def ok(n,c,x=''):
    global bad; bad+=not c; print('ok  ' if c else 'FAIL',n,x if not c else '')
with phone(linked=True,app=A,init=I) as g:
    last=lambda:g.evaluate('S.at(-1)'); tap=lambda s:(g.evaluate("s=>document.querySelector(s).click()",s),g.wait_for_timeout(700))
    for l in 'ranked spotlight grid wall steps scatter poster spiral shelf record vinyl solo'.split():
        tap('#layout-'+l); one={}
        for n,s in(('lock','#clock'),('home','#homescreen')):
            tap(s); tap('#save'); g.wait_for_timeout(600); one[n]=pic(last()[0]); tap('#saved .save')
        for n,s in(('lock','#clock'),('home','#homescreen')):
            tap(s); tap('#saveboth'); g.wait_for_timeout(1500); b=last(); tap('#saved .save')
            ok(f'{l} both from {n}',[x[0] for x in b]==['setlist-lock.png','setlist-home.png'] and same(pic(b[0]),one['lock']) and same(pic(b[1]),one['home']) and not same(pic(b[0]),one['home']))
    tap('#clock'); n=g.evaluate('S.length'); g.evaluate("()=>{const b=document.querySelector('#saveboth');b.click();b.click();b.click()}"); g.wait_for_timeout(2000); ok('three quick taps share once',g.evaluate('S.length')==n+1); tap('#saved .save')
    g.evaluate('CANCEL=1'); tap('#saveboth'); g.wait_for_timeout(1500); ok('cancel leaves no sheet',not g.locator('#saved').is_visible()); ok('button text back',g.inner_text('#saveboth')=='Save both'); ok('no errors',not g.errors,g.errors)
with phone(app=A) as g: ok('hidden before connecting',not g.locator('#saveboth').is_visible())
f=[]
for sch,sz in(('light',(393,760)),('dark',(375,667))):
    with phone(linked=True,app=A,scheme=sch,size=sz,init=I) as g:
        g.screenshot(path=f'/tmp/pic/b_{sch}.png'); f.append(f'/tmp/pic/b_{sch}.png'); g.click('#saveboth'); g.wait_for_timeout(2500); g.screenshot(path=f'/tmp/pic/b_{sch}2.png'); f.append(f'/tmp/pic/b_{sch}2.png')
o=Image.new('RGB',(1620,770),'#777'); x=0
for p in f: m=Image.open(p).convert('RGB'); m=m.resize((m.width//2,m.height//2)); o.paste(m,(x,5)); x+=m.width+12
o.save('/tmp/pic/both.png'); print('problems',bad)
