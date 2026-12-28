# The four Home Screens of a crate, and saving the full set
import sys,pathlib,json,base64,io; sys.path.insert(0,'/home/claude/sleeves/ut')
from harness import phone
from PIL import Image,ImageChops
import numpy as np
A=pathlib.Path(__file__).resolve().parent.parent/'dist/index.html'; h=A.read_text(); i=h.rindex('\n}\n</script>'); T='/tmp/homes.html'; bad=0
pathlib.Path(T).write_text(h[:i]+'\nObject.assign(window,{S_:S,crate,crateLook,paint,usable,inCrate,heroes,heroOf,homeOf,art,W_:W,H_:H,draw,sync,change,store,choose,lent,shelfLists});\n'+h[i:])
def ok(n,v,more=''):
    global bad; bad+=not v; print('ok  ' if v else 'BAD ',n,more if not v else '')
SHARE="window.shared=[];navigator.canShare=()=>true;navigator.share=async d=>{window.shared.push(d.files.map(f=>[f.name,f.type,f.size]))};"
DRAW="""([k,W,H])=>{const o={...S_,layout:'crate',clock:false,home:'expand',hero:usable()[k].id,all:usable()},c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d',{willReadFrequently:true}),t=performance.now();paint(x,W,H,crateLook(W,H,o),o);const ms=performance.now()-t,d=document.createElement('canvas');d.width=W;d.height=H;const y=d.getContext('2d',{willReadFrequently:true});y.imageSmoothingQuality='high';y.drawImage(art.get(usable()[k].id).im,0,H-W,W,W);
 const p=x.getImageData(0,H-W,W,W).data,q=y.getImageData(0,H-W,W,W).data;let worst=0;for(let i=0;i<p.length;i++){const e=Math.abs(p[i]-q[i]);if(e>worst)worst=e}
 const lin=v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4},rows=[148,245,342,439].map(r=>{const P=852*(H/W)/(852/393),y0=Math.round(r/852*H),s=x.getImageData(0,y0-Math.round(W*.015),W,Math.round(W*.03)).data;let L=0,n=0;for(let i=0;i<s.length;i+=4){L+=.2126*lin(s[i])+.7152*lin(s[i+1])+.0722*lin(s[i+2]);n++}return 1.05/(L/n+.05)});
 return {worst,ms,rows}}"""
for size,scheme in(((393,760),'light'),((375,667),'dark'),((320,568),'light')):
    with phone(linked=True,app=T,size=size,scheme=scheme,init=SHARE) as g:
        g.wait_for_timeout(1000); c=lambda q:(g.locator(q).dispatch_event('click'),g.wait_for_timeout(700)); tall=g.evaluate('H_/W_')>=2
        c('#layout-crate'); c('#homescreen'); ok(f'{size} Home starts expanded',g.evaluate('homeOf(S_)')=='expand')
        ok(f'{size} dock only where it fits',(g.locator('#size-dock').count()==1)==tall)
        first=g.evaluate('heroOf(S_,inCrate(S_)).id'); g.locator('#cv').click(position=dict(x=40,y=120)); g.wait_for_timeout(700); second=g.evaluate('heroOf(S_,inCrate(S_)).id'); ok(f'{size} a tap brings another cover',first!=second); ok(f'{size} it is remembered',g.evaluate("store.get('settings').hero")==second)
        c('#undo'); ok(f'{size} undo brings it back',g.evaluate('heroOf(S_,inCrate(S_)).id')==first)
        for v in(['dock'] if tall else [])+['collage','shelf','expand']: c('#size-'+v); ok(f'{size} {v}',g.evaluate('homeOf(S_)')==v and not g.errors,g.errors)
        over=g.evaluate("[...document.querySelectorAll('#size label')].filter(l=>l.scrollWidth>l.clientWidth+1).length+(document.documentElement.scrollWidth>innerWidth)"); ok(f'{size} choices fit',over==0)
        c('#clock'); ok(f'{size} lock still has its sizes',g.locator('#size-m').count()==1); g.click('#saveboth')
        g.wait_for_function("!document.getElementById('cratehomego').disabled",timeout=60000); ok(f'{size} both pictures shown',g.locator('#cratehome').is_visible() and g.locator('#cratelock').is_visible())
        g.click('#crategive'); g.wait_for_timeout(300); g.click('#cratehomego'); g.wait_for_timeout(300); sh=g.evaluate('shared')
        ok(f'{size} the shuffle pictures and the Home picture are saved apart',len(sh)==2 and len(sh[0])==12 and all('crate' in f[0] for f in sh[0]) and sh[1][0][0]=='setlist-home.png' and sh[1][0][2]>50000,sh)
        same=g.evaluate("""async()=>{const b=await createImageBitmap(crate.home),o={...S_,clock:false},c=document.createElement('canvas');c.width=W_;c.height=H_;const x=c.getContext('2d',{willReadFrequently:true});paint(x,W_,H_,crateLook(W_,H_,o),o);const p=x.getImageData(0,0,W_,H_).data;x.drawImage(b,0,0);const q=x.getImageData(0,0,W_,H_).data;let d=0;for(let i=0;i<p.length;i+=97)d+=Math.abs(p[i]-q[i])>1;return [b.width===W_&&b.height===H_,d]}"""); ok(f'{size} the saved picture is the one on show, full size',same[0] and same[1]==0,same)
        g.click('#crate .save >> nth=0') if 0 else None; g.keyboard.press('Escape'); g.wait_for_timeout(200)
        ok(f'{size} no errors',not g.errors,g.errors)
        if size[0]==393:
            n=g.evaluate('usable().length'); res=[g.evaluate(DRAW,[k,1179,2556]) for k in range(n)]
            ok(f'{n} covers untouched, pixel for pixel',max(r['worst'] for r in res)==0,[r['worst'] for r in res]); low=min(min(r['rows']) for r in res); ok('names on the wall at least 4.5 to 1',low>=4.5,round(low,2)); print('     slowest',round(max(r['ms'] for r in res)),'ms, lowest contrast',round(low,2))
            for W,H in((750,1334),(1320,2868),(1206,2622)): w=max(g.evaluate(DRAW,[k,W,H])['worst'] for k in range(0,n,4)); ok(f'{W}x{H} untouched',w==0,w)
# found in review: a Home Screen that fails must not take the crate with it, shelves of a friend's crate, and choosing from the list
with phone(linked=True,app=T,init=SHARE) as g:
    g.wait_for_timeout(1000); c=lambda q:(g.locator(q).dispatch_event('click'),g.wait_for_timeout(700)); c('#layout-crate')
    g.evaluate("window.real=CanvasRenderingContext2D.prototype.createImageData;CanvasRenderingContext2D.prototype.createImageData=function(w,h){if(w*h>3e5)throw new RangeError('memory');return real.call(this,w,h)};0"); g.click('#saveboth'); g.wait_for_function("!document.getElementById('crategive').disabled",timeout=60000)
    ok('no memory for the Home Screen: the crate can still be saved',g.locator('#cratehomego').is_disabled() and 'could not be made' in g.inner_text('#cratenote'),g.inner_text('#cratenote')); g.evaluate("CanvasRenderingContext2D.prototype.createImageData=real;0"); g.keyboard.press('Escape'); g.wait_for_timeout(300)
    g.click('#saveboth'); g.wait_for_timeout(150); g.keyboard.press('Escape'); g.wait_for_timeout(60); g.click('#saveboth'); g.wait_for_function("!document.getElementById('cratehomego').disabled",timeout=60000); ok('closed and opened again at once: no double pictures',g.evaluate("crate.files.map(f=>f.name).join()===[...new Set(crate.files.map(f=>f.name))].sort().join()&&crate.files.length===12"))
    g.keyboard.press('Escape'); g.wait_for_timeout(300); ok('memory is given back on closing',g.evaluate('crate.home===null'))
    c('#homescreen'); other=g.evaluate('heroes(inCrate(S_))[3].id'); g.evaluate("choose(heroOf(S_,inCrate(S_)).id)"); g.wait_for_timeout(200); g.get_by_role('button',name='Replace').click(); g.wait_for_timeout(200); name=g.evaluate("inCrate(S_).find(a=>a.id===%r).name"%other); g.get_by_role('button',name='Use '+name,exact=True).click(); g.wait_for_timeout(900); ok('Replace changes the Home Screen cover',g.evaluate('heroOf(S_,inCrate(S_)).id')==other and not g.errors,g.errors)
with phone(linked=True,app=T,init=SHARE) as g:
    g.wait_for_timeout(1000); c=lambda q:(g.locator(q).dispatch_event('click'),g.wait_for_timeout(700)); c('#layout-crate'); c('#homescreen')
    g.evaluate("S_.bg='own';S_.tint='#8a1020';draw()"); top=g.evaluate("(()=>{const d=document.getElementById('cv').getContext('2d').getImageData(200,20,60,20).data;let s=[0,0,0];for(let i=0;i<d.length;i+=4)for(let k=0;k<3;k++)s[k]+=d[i+k]/(d.length/4);return s})()"); ok('a color picked by hand reaches the wall',top[0]>90 and top[1]<50 and top[2]<65,top)
    g.click('#save'); g.wait_for_timeout(1500); ok('saving only the Home picture gives Home steps',g.locator('#homesteps').is_visible() and not g.locator('#onesteps').is_visible()); g.keyboard.press('Escape'); g.wait_for_timeout(200)
    g.evaluate("S_.bg='deep';S_.from='dark';S_.home='shelf';draw()"); ok('shelves follow the chosen crate',g.evaluate("(()=>{const a=new Set(inCrate(S_).map(x=>x.id));return shelfLists().flat().every(x=>a.has(x.id))})()")); c('#clock'); g.click('#save'); g.wait_for_timeout(1500); ok('a Lock picture keeps its own steps',g.locator('#onesteps').is_visible())
# settings from before this version: a collage or shelves
for was,want in((dict(layout='crate',clock=False,shelves=True),'shelf'),(dict(layout='crate',clock=False,shelves=False),'expand'),(dict(layout='crate',clock=False,home='nonsense'),'expand'),(dict(layout='crate',clock=False,home='collage',hero='gone'),'collage')):
    with phone(linked=True,app=T,init="if(!localStorage['sleeves.settings'])localStorage['sleeves.settings']=%s"%json.dumps(json.dumps(was))) as g: g.wait_for_timeout(1000); ok(f'old settings {was}',g.evaluate('homeOf(S_)')==want and not g.errors,(g.evaluate('S_.home'),g.errors))
print(bad,'problems'); sys.exit(bad>0)
