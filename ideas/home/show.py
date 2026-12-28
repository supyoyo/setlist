# python3 show.py wallpaper.png out.png : the wallpaper bare, under 24 apps, and under widgets with 8 apps
import sys,pathlib
from playwright.sync_api import sync_playwright
src=pathlib.Path(sys.argv[1]).resolve().as_uri(); out=sys.argv[2]
names='Mail Maps Photos Camera Notes Clock Bank Chat News Fitness Health Files Wallet Books Store Settings Travel Recipes Podcasts Tickets Weather Music Shop Games'.split()
cols=['#3b86f0','#5cc26b','#f3efe6','#8d9299','#f2cf5b','#23252b','#2ea7a0','#4fbd6a','#e9574a','#23252b','#f6f4f0','#4a90e2','#23252b','#f08c3a','#3b86f0','#9a9ea6','#7b61d9','#e8a03c','#a558d8','#e9574a','#4f8fce','#ef4b63','#f6f4f0','#5b6ee1']
Y=lambda r:80+r*97
app=lambda n,r,c:f'<i style="left:{27+c*93}px;top:{Y(r)}px;background:{cols[n]}"></i><em style="left:{12+c*93}px;top:{Y(r)+65}px;width:90px">{names[n]}</em>'
dock='<div class="dock"></div>'+''.join(f'<i style="left:{27+c*93}px;top:762px;background:{q}"></i>' for c,q in enumerate(['#5cc26b','#3b86f0','#1fae5c','#f3efe6']))+'<q>Search</q>'
full=''.join(app(r*4+c,r,c) for r in range(6) for c in range(4))+dock
W=lambda x,r,w,h,css,t,n:f'<div class="w" style="left:{x}px;top:{Y(r)}px;width:{w}px;height:{h}px;{css}">{t}</div><em style="left:{x}px;width:{w}px;top:{Y(r)+h+5}px">{n}</em>'
wid=W(27,0,156,156,'background:linear-gradient(#4f8fce,#86b6e2)','<b>Portland</b><p>58°</p>Partly cloudy','Weather')+W(210,0,156,156,'background:#fff;color:#222','<b style="color:#e2463b">Monday</b><p>28</p>Dentist, 2:30','Calendar')+''.join(app(r*4+c-8,r,c) for r in range(2,4) for c in range(4))+dock
ph=lambda x:f'<div class="ph"><img src="{src}">{x}<u></u></div>'
page=f'''<style>@font-face{{font-family:I;src:url(file:///mnt/skills/examples/canvas-design/canvas-fonts/InstrumentSans-Regular.ttf)}}@font-face{{font-family:I;font-weight:700;src:url(file:///mnt/skills/examples/canvas-design/canvas-fonts/InstrumentSans-Bold.ttf)}}body{{margin:0;background:#c9c5bf;display:flex;gap:46px;padding:40px;width:max-content;font:500 13px/1.3 I}}
.ph{{position:relative;width:393px;height:852px;border-radius:56px;overflow:hidden;box-shadow:0 0 0 9px #101114}}.ph>*{{position:absolute}}.ph>img{{inset:0;width:100%;height:100%;object-fit:cover}}.ph i{{width:60px;height:60px;border-radius:14px;box-shadow:0 1px 5px rgb(0 0 0/.22)}}.ph em{{font:500 12px/15px I;color:#fff;text-align:center;text-shadow:0 0 3px rgb(0 0 0/.35)}}.dock{{left:12px;right:12px;bottom:14px;height:92px;border-radius:36px;background:rgb(255 255 255/.2);backdrop-filter:blur(14px)}}.ph q{{quotes:none;top:690px;left:50%;translate:-50%;padding:5px 15px;border-radius:15px;background:rgb(255 255 255/.2);backdrop-filter:blur(10px);color:#fff}}.ph u{{top:12px;left:50%;width:120px;height:35px;margin-left:-60px;border-radius:20px;background:#000}}.w{{border-radius:24px;padding:14px 16px;box-sizing:border-box;color:#fff}}.w p{{font-size:42px;line-height:1.1;margin:0 0 24px}}</style>'''+ph('')+ph(full)+ph(wid)
t=pathlib.Path(out).with_suffix('.html'); t.write_text(page)
with sync_playwright() as p:
    b=p.chromium.launch(); q=b.new_page(viewport=dict(width=1360,height=940),device_scale_factor=1.5); q.goto(t.resolve().as_uri()); q.wait_for_timeout(500); q.screenshot(path=out,full_page=True)
