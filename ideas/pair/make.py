# Lock Screen and Home Screen as one place: the Home Screen is the crate's wood, with one opening. Drawn by the real app from invented albums.
import sys,pathlib,base64; sys.path.insert(0,'/home/claude/sleeves/ut')
from harness import phone
R=pathlib.Path(__file__).parent; h=(R.parent.parent/'web/dist/index.html').read_text(); i=h.rindex('\n}\n</script>'); T='/tmp/pair.html'
pathlib.Path(T).write_text(h[:i]+'\nObject.assign(window,{crateLook,paint,usable,S_:S,planks});\n'+h[i:])
with phone(linked=True,app=T,size=(393,852),scale=3) as g:
    g.wait_for_timeout(900); g.evaluate("()=>{S_.mix=false;S_.from='top';S_.size='m';window.ALL=usable().slice(0,12)}")
    def pic(k,H): return g.evaluate("([k,H])=>{const op={...S_,all:ALL,layout:'crate',clock:true,bg:'deep',follow:true,at:k,fade:true},c=document.createElement('canvas');c.width=1179;c.height=H;paint(c.getContext('2d'),1179,H,crateLook(1179,H,op),op);return c.toDataURL('image/jpeg',.93)}",[k,H])
    lock=pic(1,2556); a=pic(1,1887); b=pic(0,1887); err=list(g.errors)
wood='data:image/webp;base64,'+base64.b64encode((R.parent/'one-record/img/wood.webp').read_bytes()).decode()
cols=['#5cc26b','#3b86f0','#f3efe6','#e9574a','#f0b429','#7b61d9','#2ea7a0','#d9dde3']
ic=lambda n,y:''.join(f'<i style="left:{27+k*93}px;top:{y}px;background:{cols[(n+k)%8]}"></i>' for k in range(4))
planks=''.join(f'<s style="top:{k*213}px;transform:scaleX({-1 if k%2 else 1});filter:brightness({[1,.95,1.02,.96][k]})"></s>' for k in range(4))
home=lambda im:f'<div class="ph">{planks}<div class="sh"></div><div class="hole"><img src="{im}"></div>{ic(0,478)}{ic(4,572)}<div class="dock"></div>{ic(2,762)}<u></u></div>'
page=f'''<style>@font-face{{font-family:I;src:url(file:///mnt/skills/examples/canvas-design/canvas-fonts/InstrumentSans-Bold.ttf)}}body{{margin:0;background:#d8d3cb;font:700 24px I;color:#2a2420;display:flex;gap:56px;padding:56px 56px 40px;width:max-content}}figure{{margin:0;text-align:center}}figcaption{{margin-top:26px}}
.ph{{position:relative;width:393px;height:852px;border-radius:56px;overflow:hidden;background:#3a2515;box-shadow:0 0 0 9px #101114,0 30px 60px -20px rgb(40 25 10/.6)}}.ph>img{{width:100%;height:100%;display:block}}.ph s{{position:absolute;left:0;width:100%;height:213px;background:url({wood}) center/115% 100%;box-shadow:inset 0 -3px 3px rgb(20 8 0/.55),inset 0 1px 0 rgb(255 225 180/.14)}}
.sh{{position:absolute;inset:0;background:linear-gradient(rgb(0 0 0/.12),transparent 30%,rgb(0 0 0/.3))}}.hole{{position:absolute;left:27px;top:80px;width:339px;height:360px;border-radius:26px;overflow:hidden;box-shadow:0 0 0 1.5px rgb(255 222 175/.35),0 2px 0 2px rgb(255 222 175/.12)}}.hole img{{position:absolute;left:0;width:100%;top:-134px}}.hole::after{{content:"";position:absolute;inset:0;border-radius:26px;box-shadow:inset 0 12px 22px rgb(0 0 0/.5),inset 0 0 12px rgb(0 0 0/.35)}}
.ph i{{position:absolute;width:60px;height:60px;border-radius:14px;box-shadow:0 3px 8px rgb(0 0 0/.35);z-index:2}}.dock{{position:absolute;left:12px;right:12px;bottom:14px;height:92px;border-radius:36px;background:rgb(255 240 220/.2)}}.ph u,.isl{{position:absolute;top:12px;left:50%;width:120px;height:35px;margin-left:-60px;border-radius:20px;background:#000;z-index:3}}
.ck{{position:absolute;top:76px;left:0;right:0;text-align:center;color:#fff}}.ck b{{display:block;font-size:92px;line-height:1;letter-spacing:-2px}}.ck span{{font-size:20px}}</style>
<figure><div class="ph"><img src="{lock}"><div class="isl"></div><div class="ck"><span>Monday, December 28</span><b>9:41</b></div></div><figcaption>Lock Screen, as now</figcaption></figure>
<figure>{home(a)}<figcaption>Home Screen</figcaption></figure><figure>{home(b)}<figcaption>After one tap</figcaption></figure>'''
from playwright.sync_api import sync_playwright
pathlib.Path('/tmp/pairpage.html').write_text(page)
with sync_playwright() as p:
    b=p.chromium.launch(); q=b.new_page(viewport=dict(width=1410,height=990),device_scale_factor=1.5); q.goto('file:///tmp/pairpage.html'); q.wait_for_timeout(500); q.screenshot(path='/home/claude/workshop/setlist-one-place.png',full_page=True)
print(err)
