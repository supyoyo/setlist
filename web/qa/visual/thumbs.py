"""Each layout button against the wallpaper it makes. python thumbs.py [app]"""
import sys; from common import *
app=hooked(sys.argv[1],'th_x.html') if len(sys.argv)>1 else hooked(APP,'th.html')
JS='''async n=>{await T.use(testCovers(n)); T.tab('layout'); const out=[]; for(const clock of [true,false]) for(const size of ['x','l','m','s']) { Object.assign(T.S,{clock,size,bg:'deep',fade:true,arrange:'played'});
 T.draw(); await new Promise(r=>setTimeout(r,120)); const th=[...document.querySelectorAll('#lay canvas')].map(c=>{const d=c.getContext('2d').getImageData(0,0,c.width,c.height);return [c.dataset.v,c.width,c.height,d.data]});
 for(const [v,w,h,d] of th){ if(![...(T.SIZES[v]||'m')].includes(size)) continue; T.S.layout=v; T.draw(); const o=new OffscreenCanvas(46,100).getContext('2d'); o.imageSmoothingQuality='high'; o.drawImage(T.cv,0,0,46,100); const a=o.getImageData(0,0,46,100).data; const q=new OffscreenCanvas(w,h); q.getContext('2d').putImageData(new ImageData(d,w,h),0,0); o.clearRect(0,0,46,100); o.drawImage(q,0,0,46,100); const b=o.getImageData(0,0,46,100).data; let s=0; for(let i=0;i<a.length;i++) s+=Math.abs(a[i]-b[i]); s/=a.length*.75; out.push([v,size,clock?'lock':'home',n,+s.toFixed(1)]) } T.S.layout='ranked' } return out}'''
for d in ('1170','1179','1125'):
    w,h,s=DEV[d]
    with dev(w,h,s,app=app) as g:
        r=[]; [r.extend(g.evaluate(JS,n)) for n in (5,8,13,14,21,24)]
        bad=[x for x in r if x[4]>12]; print(d,len(r),'compared, differing',len(bad),'worst',max(x[4] for x in r),sorted({' '.join(map(str,x)) for x in bad})[:14],g.errors)
