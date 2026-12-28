# Four ways to let covers use the app space itself
import re,pathlib
exec(open('sheet2.py').read().split("stand([12],2")[0])
order=[1,0,12,7,17,31,2,14,33,8,30,16,34,9,20,24,38,19,13,22,28,3,5,10,21,23,25,26,27,29,32,35,36,37,39,4,6,11,15,18]
U=3; Y=lambda r:80+r*97; X=lambda c:27+c*93
def glass(name):                       # every app sits in the middle of its own cover
    s=W/4; im=Image.new('RGB',(W,H)); n=0; mid=(Y(2)+Y(3)+68)/2*U      # edge to edge, lined up with the middle rows
    for r in range(-1,9):
        for c in range(4):
            im.paste(sq(C[order[n%40]],round(s)+1),(round(c*s),round(mid+(r-3)*s))); n+=1
    a=np.asarray(im,float); im=Image.fromarray((a*.62).astype('uint8')); im.save(name)
def sleeves(name):                     # a sleeve behind every app, the wall between them
    im=ground(wall(0)); s=round(80*U)
    for i in range(24):
        r,c=divmod(i,4); x=round((X(c)-10)*U); y=round((Y(r)-14)*U); m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rectangle((x,y+6,x+s,y+s+10),fill=120); im.paste(Image.new('RGB',(W,H)),(0,0),m.filter(ImageFilter.GaussianBlur(9))); im.paste(sq(C[order[i]],s),(x,y))
    im.save(name)
def behind(k,n,name):                  # one calm cover, screen wide, behind the apps
    im=ground(wall(n)); y=round(H*.5-W/2-60); shade(im,y,W); im.paste(sq(C[k],W),(0,y)); im.save(name)
glass('glass.png'); sleeves('sleeves.png'); behind(12,2,'behind.png'); ground(wall(0)).save('wall.png')
G=dict(mail='<rect x="3" y="5.5" width="18" height="13" rx="2.5"/><path d="M4 7.5l8 6 8-6"/>',map='<path d="M12 21s6.500-6 6.500-11a6.500 6.500 0 0 0-13 0c0 5 6.500 11 6.500 11z"/><circle cx="12" cy="10" r="2.200"/>',photo='<circle cx="12" cy="12" r="3"/><path d="M12 9V4M12 15v5M9 12H4M15 12h5M9.900 9.900L6.500 6.500M14.100 14.100l3.400 3.400M14.100 9.900l3.400-3.400M9.900 14.100l-3.400 3.400"/>',cam='<path d="M4 8h3l1.600-2.500h6.800L17 8h3v11H4z"/><circle cx="12" cy="13" r="3.400"/>',note='<path d="M6 4h12v16H6zM9 9h6M9 12.500h6M9 16h3"/>',clock='<circle cx="12" cy="12" r="8.500"/><path d="M12 7v5l3 2"/>',bank='<path d="M4 10l8-5 8 5zM6 10v7M10 10v7M14 10v7M18 10v7M4 19h16"/>',chat='<path d="M4 6h16v10H11l-4 4v-4H4z"/>',news='<path d="M5 5h14v14H5zM8 9h8M8 12.500h8M8 16h4"/>',fit='<circle cx="12" cy="12" r="8.500"/><circle cx="12" cy="12" r="4.500"/>',heart='<path d="M12 19.500S4 14.500 4 9.200A4.200 4.200 0 0 1 12 7a4.200 4.200 0 0 1 8 2.200c0 5.300-8 10.300-8 10.300z"/>',file='<path d="M3.500 6.500h6l2 2.500h9v10h-17z"/>',card='<rect x="3" y="6" width="18" height="12.500" rx="2"/><path d="M3 10h18"/>',book='<path d="M12 7c-2-2-5-2-8-1.500V18c3-.5 6-.5 8 1.500 2-2 5-2 8-1.500V5.500C17 5 14 5 12 7zM12 7v12"/>',bag='<path d="M5 8h14l-1 12H6zM9 8a3 3 0 0 1 6 0"/>',gear='<circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="7"/><path d="M12 2.500V5M12 19v2.500M2.500 12H5M19 12h2.500"/>',plane='<path d="M3 13l18-9-6 17-3.500-6.500z"/>',pot='<path d="M5 10h14v6a4 4 0 0 1-4 4H9a4 4 0 0 1-4-4zM3 10h18M9 6c0-1.500 1.500-1.500 1.500-3M13.500 6c0-1.500 1.500-1.500 1.500-3"/>',mic='<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.500 11.500a6.500 6.500 0 0 0 13 0M12 18v3"/>',tick='<path d="M3 8h18v3a1.500 1.500 0 0 0 0 3v3H3v-3a1.500 1.500 0 0 0 0-3zM14 8v9"/>',sun='<circle cx="12" cy="12" r="4"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.600 5.600L7 7M17 17l1.400 1.400M18.400 5.600L17 7M7 17l-1.400 1.400"/>',music='<path d="M9 17.500V6l10-2v11.500"/><circle cx="6.500" cy="17.500" r="2.500"/><circle cx="16.500" cy="15.500" r="2.500"/>',game='<rect x="3" y="7" width="18" height="11" rx="5.500"/><path d="M8 10.500v4M6 12.500h4"/><circle cx="16" cy="12.500" r="1"/>',web='<circle cx="12" cy="12" r="8.500"/><path d="M3.500 12h17M12 3.500c3 3 3 14 0 17M12 3.500c-3 3-3 14 0 17"/>',phone='<path d="M6 4h3l1.500 4.500-2 1.500a11 11 0 0 0 5 5l1.500-2 4.500 1.500v3c0 1-1 2-2 2A15.500 15.500 0 0 1 4 6c0-1 1-2 2-2z"/>')
names='Mail Maps Photos Camera Notes Clock Bank Chat News Fitness Health Files Wallet Books Store Settings Travel Recipes Podcasts Tickets Weather Music Shop Games'.split()
gl='mail map photo cam note clock bank chat news fit heart file card book bag gear plane pot mic tick sun music bag game'.split()
cols=['#3b86f0','#4fb562','#f3efe6','#80858d','#f2cf5b','#23252b','#2ea7a0','#4fbd6a','#e9574a','#23252b','#f6f4f0','#4a90e2','#23252b','#f08c3a','#3b86f0','#9a9ea6','#7b61d9','#e8a03c','#a558d8','#e9574a','#4f8fce','#ef4b63','#f6f4f0','#5b6ee1']
pale=lambda c:'#2a2521' if c in('#f3efe6','#f6f4f0','#f2cf5b') else '#fff'
svg=lambda g,c:f'<svg viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{G[g]}</svg>'
def apps(kind='',names_on=True,albums=()):
    o='<div class="dock"></div>'; n=0
    for i in range(24):
        r,c=divmod(i,4); p=f'left:{X(c)}px;top:{Y(r)}px;'
        if i in albums: k,t=albums[i]; o+=f'<i style="{p}background:url({pathlib.Path(P[k]).as_uri()}) center/cover"></i>'
        else: t=names[n]; o+=f'<i class="{kind}" style="{p}background-color:{cols[n]}">{svg(gl[n],"#fff" if kind else pale(cols[n]))}</i>'; n+=1
        if names_on: o+=f'<em style="left:{12+c*93}px;top:{Y(r)+65}px;width:90px">{t}</em>'
    return o+''.join(f'<i class="{kind}" style="left:{X(c)}px;top:762px;background-color:{q}">{svg(g,"#fff" if kind else pale(q))}</i>' for c,(q,g) in enumerate([('#4fbd6a','phone'),('#3b86f0','web'),('#1fae5c','chat'),('#f3efe6','music')]))
css=re.search(r"page=f'''(<style>.*?</style>)'''",open('../home/show.py').read(),re.S)[1].replace('{{','{').replace('}}','}').replace('display:flex;gap:46px','display:grid;grid-template-columns:393px 393px;gap:26px 46px')+'<style>figure{margin:0;text-align:center}figcaption{font:700 24px I;color:#2b2520;margin:22px 0 6px}.ph i{display:grid;place-items:center}.ph i svg{width:32px;height:32px}.ph i.g{background:linear-gradient(145deg,rgb(255 255 255/.34),rgb(255 255 255/.12))!important;backdrop-filter:blur(5px) brightness(.82);box-shadow:inset 0 0 0 1px rgb(255 255 255/.45),0 2px 8px rgb(0 0 0/.35)}</style>'
ph=lambda f,x,t:f'<figure><div class="ph"><img src="{pathlib.Path(f).resolve().as_uri()}">{x}<u></u></div><figcaption>{t}</figcaption></figure>'
al={8:(1,'Room Inside'),9:(0,'Carmine'),10:(12,'Linnet Road'),11:(7,'Picnic')}
page=css+ph('glass.png',apps('g',False),'1. See-through apps')+ph('wall.png',apps(albums=al),'2. Albums as apps')+ph('sleeves.png',apps(),'3. A sleeve behind every app')+ph('behind.png',apps(),'4. One calm cover')
pathlib.Path('s.html').write_text(page)
with sync_playwright() as p:
    b=p.chromium.launch(); q=b.new_page(viewport=dict(width=912,height=1000),device_scale_factor=1.6); q.goto(pathlib.Path('s.html').resolve().as_uri()); q.wait_for_timeout(1000); q.screenshot(path='/home/claude/workshop/setlist-app-space.png',full_page=True)
