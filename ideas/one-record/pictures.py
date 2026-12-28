# Pictures for the demo, drawn by the real web app from invented albums
import sys,pathlib,base64,io,json; sys.path.insert(0,'/home/claude/sleeves/ut')
from harness import phone
from PIL import Image
R=pathlib.Path(__file__).parent; A=R.parent.parent/'web/dist/index.html'; O=R/'img'
h=A.read_text(); i=h.rindex('\n}\n</script>'); T='/tmp/one.html'
pathlib.Path(T).write_text(h[:i]+'\nObject.assign(window,{crateLook,paint,usable,S_:S,art,pressing,ground,toneOf,css,W_:W,H_:H});\n'+h[i:])
def save(d,name,w,q=82,fmt='WEBP'):
    im=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))); im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS); im.save(O/name,fmt,quality=q)
out=[]
with phone(linked=True,app=T,size=(393,852),scale=3) as g:
    g.wait_for_timeout(900); g.evaluate("()=>{S_.mix=false;S_.from='top';S_.size='m';window.ALL=usable().slice(0,12)}")
    pick=[0,1,2,3,5,6,7,9]
    pic=lambda o:g.evaluate("o=>{const op={...S_,all:ALL,...o},c=document.createElement('canvas');c.width=W_;c.height=H_;paint(c.getContext('2d'),W_,H_,crateLook(W_,H_,op),op);return c.toDataURL('image/png')}",o)
    save(pic(dict(layout='crate',clock=False,bg='deep',shelves=False,fade=True)),'home.webp',780)
    for n,k in enumerate(pick):
        save(pic(dict(layout='crate',clock=True,bg='deep',follow=True,at=k,fade=True)),f'lock{n}.webp',780)
        save(g.evaluate("k=>pressing(ALL[k]).toDataURL('image/png')",k),f'rec{n}.webp',420)
        a=g.evaluate("k=>{const a=ALL[k];return {name:a.name,artist:a.artist,src:a.src.split('/').pop(),bg:css(ground({bg:'deep'},toneOf(a)))}}",k)
        Image.open(f"/home/claude/sleeves/ut/art/{a.pop('src')}.jpg").convert('RGB').resize((480,480),Image.LANCZOS).save(O/f'cover{n}.webp','WEBP',quality=84); out.append(a)
w=Image.open(R.parent.parent/'iphone/fixtures/pictures/crate-01-deep-1179x2556.jpg').convert('RGB').crop((60,2140,1119,2290)); w.save(O/'wood.webp','WEBP',quality=84)
print(json.dumps(out,ensure_ascii=False))
