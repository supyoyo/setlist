import sys; sys.path.insert(0,'/home/claude/sleeves/ut')
from harness import phone
from PIL import Image
J="()=>{const r=e=>e.getBoundingClientRect(),p=r(phone);return [...document.querySelectorAll('.side')].map(s=>{const b=r(s);return +(Math.min(b.right,p.right)-Math.max(b.left,p.left)).toFixed(0)})}"
f=[]
for w,h in((900,700),(1040,992),(1280,800),(1440,900),(1920,1080),(768,1024),(820,1180),(1180,820),(393,760),(375,667),(852,393)):
    out=[]
    for a in('released','final'):
        app='/home/claude/sleeves/swarm/final/dist/index.html' if a=='final' else '/home/claude/setlist-main/index.html'
        with phone(linked=True,size=(w,h),scale=1,app=app) as g:
            out.append(g.evaluate(J)); 
            if a=='final' and (w,h) in((1040,992),(1280,800),(820,1180)): g.screenshot(path=f'/tmp/pic/w{w}.png'); f.append(f'/tmp/pic/w{w}.png')
    print(w,h,'overlap px live',out[0],'fixed',out[1])
o=Image.new('RGB',(1700,560),'#777');x=0
for i in f:
    m=Image.open(i).convert('RGB');m.thumbnail((760,550));o.paste(m,(x,5));x+=m.width+10
o.save('/tmp/pic/wide.png')
