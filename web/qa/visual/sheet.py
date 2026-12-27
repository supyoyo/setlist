"""Contact sheets from the real canvas. python sheet.py <sheet name> <device> <mode> spec...   spec = layout,size,lock|home,n,bg[,tint]  mode = art|test"""
import sys,io,base64; from common import *
from PIL import Image
def run(jobs,app=None):
    byd={}
    for name,d,mode,specs in jobs: byd.setdefault(d,[]).append((name,mode,specs))
    for d,js in byd.items():
        w,h,s=DEV[d]
        with dev(w,h,s,app=app) as g:
            g.evaluate("window.real=T.source.concat()"); g.evaluate("T.tab('colour')")
            for name,mode,specs in js:
                ims=[]
                for sp in specs:
                    l,size,scr,n,*bg=sp.split(','); b=bg[0] if bg else 'deep'
                    u=g.evaluate('''async([l,size,lock,n,b,mode,arr])=>{const hex=b[0]=='#'; const L=mode=='art'?real.filter(a=>T.art.has(a.id)):testCovers(45); T.S.singles=true; await T.use(L.slice(0,n)); Object.assign(T.S,{layout:l,size,clock:lock,bg:hex?'own':b,tint:hex?b:'',fade:true,arrange:arr?'colour':'played'}); T.draw(); return T.cv.toDataURL('image/png')}''',[l,size,scr=='lock',int(n),b,mode,len(bg)>1 and bg[1]=='c'])
                    im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); im.save(V/f'out/full_{name}_{len(ims)}.png'); ims.append(im)
                H=900; W=round(H*ims[0].width/ims[0].height); cols=4; rows=(len(ims)+cols-1)//cols
                o=Image.new('RGB',(cols*(W+14),rows*(H+14)),'#c33')
                for i,im in enumerate(ims): o.paste(im.resize((W,H),Image.LANCZOS),(7+i%cols*(W+14),7+i//cols*(H+14)))
                o.save(V/f'out/sheet_{name}.png'); print(name,o.size,g.errors)
if __name__=='__main__': run([(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4:])])
