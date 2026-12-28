# The same idea on Home Screens as people really use them: other widgets, many apps, names under icons
import pathlib
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parent; I=(R.parent/'one-record/img').as_uri()
names='Mail Maps Photos Camera Notes Clock Bank Chat News Fitness Health Files Wallet Books Store Settings Travel Recipes Podcasts Tickets'.split()
cols=['#3b86f0','#5cc26b','#f3efe6','#8d9299','#f2cf5b','#23252b','#2ea7a0','#4fbd6a','#e9574a','#23252b','#f6f4f0','#4a90e2','#23252b','#f08c3a','#3b86f0','#9a9ea6','#7b61d9','#e8a03c','#a558d8','#e9574a']
Y=lambda r:80+r*97
def apps(cells,start=0): return ''.join(f'<i style="left:{27+c*93}px;top:{Y(r)}px;background:{cols[(start+n)%20]}"></i><em style="left:{12+c*93}px;top:{Y(r)+65}px">{names[(start+n)%20]}</em>' for n,(r,c) in enumerate(cells))
def w(x,r,wide,body,name,css=''):
    W=339 if wide else 156; return f'<div class="w" style="left:{x}px;top:{Y(r)}px;width:{W}px;height:156px;{css}">{body}</div><em style="left:{x}px;width:{W}px;top:{Y(r)+161}px">{name}</em>'
img=lambda f,x,y,s,css='':f'<img src="{I}/{f}.webp" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;{css}">'
sh='box-shadow:0 4px 12px rgb(0 0 0/.42);border-radius:2px;'
weather=w(27,0,False,'<p style="font-size:15px;top:14px">Portland</p><p style="font-size:46px;top:32px;font-weight:500">58°</p><p style="font-size:13px;top:112px;line-height:1.35">Partly cloudy<br>H:61° L:47°</p>','Weather','background:linear-gradient(#4f8fce,#86b6e2)')
cal=lambda x,r:w(x,r,False,'<p style="font-size:13px;top:14px;color:#e2463b">MONDAY</p><p style="font-size:34px;top:28px;color:#222;font-weight:500">28</p><p style="font-size:13px;top:92px;color:#222;line-height:1.4;border-left:3px solid #3b86f0;padding-left:7px">Dentist<br><span style="color:#777">2:30 PM</span></p>','Calendar','background:#fff')
small=lambda k,x,r,bg:w(x,r,False,img(f'rec{k}',50,27,102,'filter:drop-shadow(0 2px 4px rgb(0 0 0/.35))')+img(f'cover{k}',14,20,116,sh),'Setlist',f'background:{bg}')
arm='<svg viewBox="0 0 80 156" style="right:0;top:0;width:80px;height:156px"><g style="filter:drop-shadow(0 2px 2px rgb(0 0 0/.45))"><circle cx="52" cy="28" r="13" fill="#24211f"/><circle cx="52" cy="28" r="7" fill="#c9c6c0"/><path d="M52 14V30L49 88L28 112" fill="none" stroke="#dcd9d3" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><rect x="-5" y="-9" width="10" height="17" rx="2" fill="#24211f" transform="translate(26 115) rotate(40)"/></g><circle cx="58" cy="136" r="6" fill="#24211f"/><circle cx="58" cy="136" r="1.6" fill="#f3c26b"/></svg>'
deck=lambda k,r:w(27,r,True,f'<b style="left:140px;top:8px;width:140px;height:140px;border-radius:50%;background:#1b1a19;box-shadow:0 2px 5px rgb(0 0 0/.4)"></b>'+img(f'rec{k}',145,13,130)+arm+img(f'cover{k}',18,19,118,sh),'Setlist','background:linear-gradient(145deg,#efe9df,#d5cdc0)')
def phone(bg,body): return f'<div class="ph" style="background:{bg}"><b class="wood" style="background:url({I}/wood.webp) center/118% 100%"></b>{body}{"".join(f"<i style=left:{27+c*93}px;top:762px;background:{q}></i>" for c,q in enumerate(["#5cc26b","#3b86f0","#1fae5c","#f3efe6"]))}<q>Search</q><u></u></div>'
g=lambda h,c:f'radial-gradient(circle at 50% 25%,oklch(.37 {c} {h}),oklch(.255 {c*.8} {h}) 78%)'
rows=lambda a,b:[(r,c) for r in range(a,b) for c in range(4)]
P=[(phone(g(248,.055),weather+small(2,210,0,'oklch(.44 .06 248)')+apps(rows(2,6))),'Small: next to Weather,<br>with room for 16 apps'),
   (phone(g(25,.07),deck(1,0)+weather.replace(f'top:{Y(0)}px',f'top:{Y(2)}px').replace(f'top:{Y(0)+161}px',f'top:{Y(2)+161}px')+cal(210,2)+apps(rows(4,6),4)),'Medium: a turntable, with<br>Weather and Calendar'),
   (phone(g(60,.03),small(6,27,0,'oklch(.46 .05 60)')+apps([(0,2),(0,3),(1,2),(1,3)])+apps(rows(2,6),4)),'Small: no other widgets,<br>20 apps')]
page=f'''<style>@font-face{{font-family:I;font-weight:700;src:url(file:///mnt/skills/examples/canvas-design/canvas-fonts/InstrumentSans-Bold.ttf)}}@font-face{{font-family:I;font-weight:500;src:url(file:///mnt/skills/examples/canvas-design/canvas-fonts/InstrumentSans-Regular.ttf)}}body{{margin:0;background:#c9c5bf;font:700 25px/1.3 I;color:#221d19;display:flex;gap:52px;padding:44px 44px 30px;width:max-content}}figure{{margin:0;text-align:center}}figcaption{{margin-top:24px}}
.ph{{position:relative;width:393px;height:852px;border-radius:56px;overflow:hidden;box-shadow:0 0 0 9px #101114}}.ph>*,.w>*{{position:absolute;margin:0}}.ph i{{width:60px;height:60px;border-radius:14px;box-shadow:0 2px 6px rgb(0 0 0/.28)}}.ph em{{width:90px;font:500 12px/15px I;color:#fff;text-align:center}}.w{{border-radius:24px;overflow:hidden;color:#fff;text-align:left;box-shadow:0 5px 16px rgb(0 0 0/.3)}}.w p{{left:16px;font-weight:700}}
.wood{{left:8px;right:8px;top:738px;height:130px;border-radius:7px 7px 0 0;box-shadow:0 -4px 14px rgb(0 0 0/.42),inset 0 2px 0 rgb(255 225 180/.35)}}.ph q{{quotes:none;top:690px;left:50%;translate:-50%;padding:5px 15px;border-radius:15px;background:rgb(255 255 255/.17);font:500 13px/18px I;color:#fff}}.ph u{{top:12px;left:50%;width:120px;height:35px;margin-left:-60px;border-radius:20px;background:#000}}</style>'''+''.join(f'<figure>{p}<figcaption>{t}</figcaption></figure>' for p,t in P)
pathlib.Path('/tmp/real.html').write_text(page)
with sync_playwright() as p:
    b=p.chromium.launch(); q=b.new_page(viewport=dict(width=1380,height=1000),device_scale_factor=1.5); q.goto('file:///tmp/real.html'); q.wait_for_timeout(500); q.screenshot(path='/home/claude/workshop/setlist-everyday-home.png',full_page=True)
