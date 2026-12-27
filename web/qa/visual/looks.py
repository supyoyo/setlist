import sys; from common import *
from PIL import Image
app=hooked(sys.argv[1],'l_x.html') if len(sys.argv)>1 else hooked(APP,'l.html')
def go(name,d,specs,test):
    w,h,_=DEV[d]; f=[]
    with dev(w,h,2,app=app) as g:
        g.evaluate("window.real=T.source.concat()")
        for i,(l,sz,lock,n,bg,ti) in enumerate(specs):
            g.evaluate("async([l,sz,lock,n,bg,ti,test])=>{await T.use((test?testCovers(45):real).slice(0,n));Object.assign(T.S,{layout:l,size:sz,clock:lock,bg,tint:ti,fade:true,arrange:'played'});T.sync();T.draw()}",[l,sz,lock,n,bg,ti,test]); g.wait_for_timeout(500)
            b=g.locator('#phone').bounding_box(); p=f'out/look_{name}_{i}.png'; g.screenshot(path=p,clip={'x':b['x']-8,'y':b['y']-8,'width':b['width']+16,'height':b['height']+16}); f.append(Image.open(p).convert('RGB'))
            print(name,i,l,lock,bg,ti,g.evaluate("getComputedStyle(document.getElementById('phone')).getPropertyValue('--clock')+' '+getComputedStyle(document.getElementById('phone')).getPropertyValue('--label')"))
    W,H=f[0].size; o=Image.new('RGB',(5*W,((len(f)+4)//5)*H))
    for i,x in enumerate(f): o.paste(x,(i%5*W,i//5*H))
    o.save(f'out/looks_{name}.png'); print(o.size)
G=[('light',''),('white',''),('paper',''),('rich',''),('black','')]
go('a','1179',[('grid','m',False,24,b,t) for b,t in G]+[('poster','m',True,24,'own',t) for t in ('#8a8a8a','#9b8a3c','#7a7f3a','#b5651d','#ff2bd6')],False)
go('b','1125',[('poster','l',False,24,b,t) for b,t in G]+[('shelf','l',False,24,'own',t) for t in ('#8a8a8a','#9b8a3c','#d9d2c0','#b7c4a0','#333300')],True)
