# Runs the real web code over invented albums and writes the numbers and pictures the iPhone app has to match.
# Needs the test harness from the workspace it was written in; the results are committed, so it only runs again when the design changes.
import sys,pathlib,json,base64,shutil; sys.path.insert(0,'/home/claude/sleeves/ut')
from harness import phone
R=pathlib.Path(__file__).parent; F=R/'fixtures'; A=R.parent/'web/dist/index.html'
h=A.read_text(); i=h.rindex('\n}\n</script>'); T='/tmp/fx.html'
pathlib.Path(T).write_text(h[:i]+'\nObject.assign(window,{tiles,crateLook,paint,usable,S_:S,art,paletteOf,seedOf,PRESSINGS,pressing,ground,toneOf,colourOf,inCrate,WOOD,css,W_:W,H_:H,packCrate,takeCrate});\n'+h[i:])
JS="""()=>{const r=v=>typeof v==='number'?+v.toFixed(6):Array.isArray(v)?v.map(r):v&&typeof v==='object'?Object.fromEntries(Object.entries(v).map(([k,x])=>[k,r(x)])):v;
 S_.mix=false;S_.from='top';S_.size='m';S_.layout='crate';const all=usable().slice(0,12);window.ALL=all;
 const albums=all.map(a=>{const i=art.get(a.id),seed=seedOf(a);return {name:a.name,artist:a.artist,cover:a.src.split('/').pop()+'.jpg',link:a.url,color:r({hue:i.hue,light:i.light,chroma:i.chroma,accent:i.accent}),palette_oklab:r(paletteOf(a)),seed,pressing:PRESSINGS[(Math.imul(seed^seed>>>15,2246822519)>>>16)%5],ground_oklch:Object.fromEntries(['deep','rich','light','paper','black','white'].map(bg=>[bg,r(ground({bg},toneOf(a)))]))}});
 const geo={};for(const [W,H] of [[1320,2868],[1290,2796],[1260,2736],[1206,2622],[1179,2556],[1170,2532],[1125,2436],[1080,2340],[828,1792],[750,1334]]){geo[W+'x'+H]=Object.fromEntries(['crate','vinyl'].map(layout=>[layout,r(tiles(W,H,1,{layout,clock:true})[0])]));geo[W+'x'+H].collage=Object.fromEntries([6,12,24].map(n=>[n,r(tiles(W,H,n,{layout:'crate',clock:false}).map(p=>[p.x,p.y,p.s]))]))}
 return {wood_oklch:WOOD,albums,geometry_pixels:geo,link_text:packCrate(all)}}"""
out={}
for size,scale in(((393,852),3),((375,667),2)):
    with phone(linked=True,app=T,size=size,scale=scale) as g:
        g.wait_for_timeout(800); d=g.evaluate(JS); w,H=g.evaluate('[W_,H_]')
        if not out:
            out=d
            for a in d['albums']: shutil.copy(f"/home/claude/sleeves/ut/art/{a['cover']}",F/'covers'/a['cover'])
        def pic(name,opts,q=.92):
            s=g.evaluate("([o,q])=>{const op={...S_,all:ALL,...o},c=document.createElement('canvas');c.width=W_;c.height=H_;paint(c.getContext('2d'),W_,H_,crateLook(W_,H_,op),op);return c.toDataURL('image/jpeg',q)}",[opts,q]); (F/'pictures'/f'{name}-{w}x{H}.jpg').write_bytes(base64.b64decode(s.split(',')[1]))
        for k in(0,1,3,7): pic(f'crate-{k+1:02}-deep',dict(layout='crate',clock=True,bg='deep',follow=True,at=k,fade=True))
        pic('crate-02-rich',dict(layout='crate',clock=True,bg='rich',follow=True,at=1,fade=True)); pic('crate-02-light',dict(layout='crate',clock=True,bg='light',follow=True,at=1,fade=True)); pic('vinyl-02-deep',dict(layout='vinyl',clock=True,bg='deep',at=1,fade=True)); pic('home-12-deep',dict(layout='crate',clock=False,bg='deep',shelves=False,fade=True))
        if scale==3:
            for k in range(12):
                s=g.evaluate("k=>pressing(ALL[k]).toDataURL('image/png')",k)
                from PIL import Image; import io
                Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).resize((466,466),Image.LANCZOS).quantize(256).save(F/'pictures'/f'record-{k+1:02}.png')
(F/'crate.json').write_text(json.dumps(out,indent=1,ensure_ascii=False)); print([(a['name'],a['pressing']) for a in out['albums']])
