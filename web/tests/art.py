import json,base64
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(); g.set_content('<canvas width=640 height=640></canvas>'); g.add_script_tag(path='/home/claude/sleeves/covers.js')
    meta=g.evaluate("SAMPLE_ALBUMS.map((a,i)=>({id:'alb'+i,name:a.name,artist:a.artist,type:i%9==4?'single':'album'}))")
    for i,m in enumerate(meta):
        d=g.evaluate("i=>{const c=document.querySelector('canvas');SAMPLE_ALBUMS[i].draw(c.getContext('2d'),640);return c.toDataURL('image/jpeg',.9)}",i)
        open(f"/home/claude/sleeves/ut/art/{m['id']}.jpg",'wb').write(base64.b64decode(d.split(',')[1]))
    json.dump(meta,open('/home/claude/sleeves/ut/art/meta.json','w')); b.close()
