# Four different Home Screens that go with the crate Lock Screen. Invented albums.
import json,math,random,pathlib
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parent; I=(R.parent/'one-record/img').as_uri(); al=json.load(open(R.parent.parent/'iphone/fixtures/crate.json'))['albums']
cv=lambda k:f'{I}/cover{k}.webp'; rc=lambda k:f'{I}/rec{k}.webp'
cols=['#5cc26b','#3b86f0','#f3efe6','#e9574a','#f0b429','#7b61d9','#2ea7a0','#d9dde3']
icons=lambda ys:''.join(f'<i style="left:{27+k*93}px;top:{y}px;background:{cols[(n*3+k)%8]}"></i>' for n,y in enumerate(ys) for k in range(4))
def phone(style,body,ys=(480,574),dock='rgb(255 255 255/.2)'): return f'<div class="ph" style="{style}">{body}<div class="dock" style="background:{dock}"></div>{icons((*ys,762))}<u></u></div>'
wood=f'background:url({I}/wood.webp) center/118% 100%'
img=lambda src,x,y,s,css='':f'<img src="{src}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;{css}">'
sh='box-shadow:0 10px 26px rgb(0 0 0/.45);border-radius:3px;'
box=lambda x,y,w,h,css:f'<b style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{css}"></b>'
# 1 turntable
arm='''<svg viewBox="0 0 339 354" style="left:27px;top:80px;width:339px;height:354px"><g style="filter:drop-shadow(0 5px 5px rgb(0 0 0/.45))"><circle cx="293" cy="62" r="27" fill="#24211f"/><circle cx="293" cy="62" r="17" fill="#c9c6c0"/><circle cx="293" cy="62" r="8" fill="#77736d"/><path d="M293 34V62L288 190L247 246" fill="none" stroke="#dcd9d3" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><rect x="284" y="20" width="18" height="20" rx="4" fill="#8d8982"/><rect x="-10" y="-17" width="20" height="34" rx="3" fill="#24211f" transform="translate(241 254) rotate(37)"/></g><circle cx="304" cy="318" r="13" fill="#24211f"/><circle cx="304" cy="318" r="3" fill="#f3c26b"/></svg>'''
one=phone('background:linear-gradient(#24435a,#142a3a 60%,#0f2130)',box(27,80,339,354,'border-radius:26px;background:linear-gradient(145deg,#efe9df,#d5cdc0);box-shadow:0 16px 34px rgb(0 0 0/.5),inset 0 1px 0 #fff')+box(41,98,282,282,'border-radius:50%;background:#1b1a19;box-shadow:0 3px 8px rgb(0 0 0/.4),inset 0 0 0 5px #3a3836')+img(rc(2),52,109,260)+arm+img(cv(2),43,290,128,sh))
# 2 record shelf
rnd=random.Random(4)
def spines(x0,x1,base,h):
    o='';x=x0
    while x<x1-6:
        w=min(rnd.choice([7,8,9,10,12,14]),x1-x); p=al[rnd.randrange(12)]['palette_oklab']; a,b=p[0],p[1]; q=lambda c:f'oklab({c[0]} {c[1]} {c[2]})'; hh=h-rnd.choice([0,0,0,2,4])
        o+=box(x,base-hh,w,hh,f'background:linear-gradient(90deg,rgb(255 255 255/.22),transparent 25% 70%,rgb(0 0 0/.35)),linear-gradient({q(a)} 12%,{q(b)} 12% 15%,{q(a)} 15% 84%,{q(b)} 84% 86%,{q(a)} 86%)'); x+=w
    return o
board=lambda y:box(0,y,393,17,wood+';box-shadow:0 12px 22px rgb(0 0 0/.55),inset 0 1px 0 rgb(255 225 180/.35)')
two=phone('background:linear-gradient(#2b2622,#1d1916)',box(0,0,393,852,'background:radial-gradient(circle at 50% 24%,rgb(255 215 160/.2),transparent 48%)')+spines(0,74,424,236)+spines(319,393,424,236)+img(cv(6),76,182,242,sh)+board(424)+spines(0,393,836,150)+board(836),(486,580),'rgb(20 16 14/.55)')
# 3 gallery wall
fr=lambda k,x,y:box(x,y,158,158,'background:#fbf9f5;border:5px solid #211d1a;box-shadow:0 9px 16px rgb(70 55 40/.35)')+img(cv(k),x+20,y+20,128)
three=phone('background:linear-gradient(115deg,#ece5da,#dcd2c4 60%,#cfc3b3)',fr(1,22,82)+fr(0,203,82)+fr(3,22,263)+fr(7,203,263),dock='rgb(255 255 255/.45)')
# 4 the crate stays
four=phone('background:radial-gradient(circle at 50% 30%,oklch(.36 .055 248),oklch(.25 .042 248) 75%)',img(rc(2),153,111,214,'filter:drop-shadow(0 5px 9px rgb(0 0 0/.4))')+img(cv(2),35,96,244,sh)+box(8,716,377,150,wood+';border-radius:6px 6px 0 0;box-shadow:0 -4px 14px rgb(0 0 0/.45),inset 0 2px 0 rgb(255 225 180/.35)'),(430,528),'transparent')
page=f'''<style>@font-face{{font-family:I;src:url(file:///mnt/skills/examples/canvas-design/canvas-fonts/InstrumentSans-Bold.ttf)}}body{{margin:0;background:#c9c5bf;font:700 27px I;color:#221d19;display:grid;grid-template-columns:393px 393px;gap:44px 64px;padding:44px 44px 34px;width:max-content}}figure{{margin:0;text-align:center}}figcaption{{margin-top:24px}}
.ph{{position:relative;width:393px;height:852px;border-radius:56px;overflow:hidden;box-shadow:0 0 0 9px #101114}}.ph>*{{position:absolute}}.ph i{{width:60px;height:60px;border-radius:14px;box-shadow:0 3px 8px rgb(0 0 0/.3)}}.dock{{left:12px;right:12px;bottom:14px;height:92px;border-radius:36px}}.ph u{{top:12px;left:50%;width:120px;height:35px;margin-left:-60px;border-radius:20px;background:#000}}</style>'''+''.join(f'<figure>{p}<figcaption>{t}</figcaption></figure>' for p,t in((one,'1. The turntable'),(two,'2. The record shelf'),(three,'3. The gallery wall'),(four,'4. The crate stays')))
pathlib.Path('/tmp/four.html').write_text(page)
with sync_playwright() as p:
    b=p.chromium.launch(); q=b.new_page(viewport=dict(width=940,height=900),device_scale_factor=1.6); q.goto('file:///tmp/four.html'); q.wait_for_timeout(600); q.screenshot(path='/home/claude/workshop/setlist-four-home-screens.png',full_page=True)
