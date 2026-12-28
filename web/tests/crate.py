# Crate: flips on tap, shelves use all three periods with no repeats, every saved picture is the right album, stopping is safe
import sys,pathlib,io,base64; sys.path.insert(0,'/home/claude/sleeves/ut')
import harness; from harness import phone
from PIL import Image
A='/home/claude/setlist-work/web/dist/index.html'; bad=0
def ok(n,c,x=''):
    global bad; bad+=not c; print('ok  ' if c else 'FAIL',n,x if not c else '')
h=pathlib.Path(A).read_text(); i=h.rindex('\n}\n</script>'); T='/tmp/cr.html'
pathlib.Path(T).write_text(h[:i]+'\nObject.assign(window,{tiles,crate,crateLook,shelfLists,usable,S_:S,W_:W,H_:H,paint,pressing,PRESSINGS,seedOf,art,draw,setOrder,inCrate,forgotten});\n'+h[i:])
pathlib.Path('/tmp/pic').mkdir(exist_ok=True)
SH="window.S=[];navigator.canShare=()=>true;navigator.share=async d=>{if(window.CANCEL)throw new DOMException('x','AbortError');const o=[];for(const f of d.files)o.push([f.name,f.size,await new Promise(r=>{const x=new FileReader();x.onload=()=>r(x.result.split(',')[1]);x.readAsDataURL(f)})]);S.push(o)}"
f=[]
for sch,sz in(('light',(393,852)),('dark',(375,667)),('light',(440,956))):
    with phone(linked=True,app=T,scheme=sch,size=sz,init=SH) as g:
        calls=[]; g.on('request',lambda r:'top/tracks' in r.url and calls.append(r.url))
        c=lambda s:(g.evaluate("s=>document.querySelector(s).click()",s),g.wait_for_timeout(700)); cap=lambda:g.inner_text('#cap')
        if sz[0]==393:
            r=g.evaluate("""()=>{const b=[];for(const [W,H] of [[1290,2796],[1170,2532],[1320,2868],[750,1334],[1080,1920],[1290,1720],[1536,2048],[138,300]]){for(const layout of ['crate','vinyl']){const p=tiles(W,H,1,{layout,clock:true})[0],d=p.disc;if(p.y<H*.275-1||p.x<0||p.s<W*.2||d.y+d.r>H*.875+1||d.x+d.r>W||d.y-d.r<p.y)b.push([layout,W,H].join())}}return b}"""); ok('cover and record inside on eight screens',not r,r)
        if sz[0]==393:
            r=g.evaluate("""()=>{const b=[];for(const [W,H] of [[1290,2796],[1170,2532],[1320,2868],[750,1334],[1080,1920],[1290,1720],[1536,2048],[138,300]])for(let n=1;n<=24;n++){const t=tiles(W,H,n,{layout:'crate',clock:false}),id=[W,H,n].join();if(t.length!==n)b.push(id+' count '+t.length);for(const p of t){if(p.x<-1||p.y<-1||p.x+p.s>W+1||p.y+p.s>H+1||!(p.s>8))b.push(id+' out');for(const q of t)if(p!==q&&Math.min(p.x+p.s,q.x+q.s)-Math.max(p.x,q.x)>1&&Math.min(p.y+p.s,q.y+q.s)-Math.max(p.y,q.y)>1)b.push(id+' overlap')}}return b}"""); ok('collage: every album, whole, no overlap, 1 to 24 on eight screens',not r,r[:6])
        c('#layout-crate'); g.wait_for_timeout(1500); a=cap(); p=f'/tmp/pic/cr_{sz[0]}_page.png'; g.screenshot(path=p)
        seen=[a]
        for k in range(6 if sz[0]==393 else 3):
            q=f'/tmp/pic/cr_{sz[0]}_{k}.png'; g.locator('#phone').screenshot(path=q); f.append(q); g.locator('#cv').click(position={'x':90,'y':190}); g.wait_for_timeout(800); seen.append(cap())
        ok(f'{sz} each tap shows another album',len(set(seen))==len(seen),seen); ok(f'{sz} asks only for the two other periods',sorted({u.split("time_range=")[1].split("&")[0] for u in calls})==['long_term','short_term'],calls); before=len(calls)
        r=g.evaluate("(()=>{const all=inCrate(S_).map(a=>a.id),old=[...crate.old],y=crate.lists.long_term.slice(0,25).map(a=>a.id),w=crate.lists.short_term.map(a=>a.id);return [all.length,new Set(all).size,old.length,old.every(i=>all.includes(i)&&y.includes(i)&&!w.includes(i)),all[0]===usable()[0].id]})()"); ok(f'{sz} twelve albums, three forgotten, all from the year and none from 4 weeks',r==[12,12,3,True,True],r)
        still=lambda:g.evaluate("(()=>{const u=W_/393,px=k=>{const o={...S_,clock:true,at:k},c=document.createElement('canvas');c.width=W_;c.height=H_;const x=c.getContext('2d');paint(x,W_,H_,crateLook(W_,H_,o),o);return [x.getImageData(12*u|0,H_-Math.round(138*u),369*u|0,Math.round(130*u)).data,x.getImageData(0,0,W_,H_*.26|0).data]},a=px(1),b=px(4);return [0,1].map(j=>{let m=0;for(let i=0;i<a[j].length;i+=52)m=Math.max(m,Math.abs(a[j][i]-b[j][i]));return m})})()")
        r=still(); ok(f'{sz} crate stays still while the background follows the album',r[0]==0 and r[1]>8,r)
        c('#t-colour'); ok(f'{sz} switch is there and on',g.locator('#followrow').is_visible() and g.locator('#follow').is_checked()); q=f'/tmp/pic/cr_{sz[0]}_colour.png'; g.screenshot(path=q); c('#follow'); r=still(); ok(f'{sz} switched off, everything stays still',r==[0,0],r); c('#follow');
        for b in('paper','black','white'): c('#bg-'+b); r=still(); ok(f'{sz} {b} is fixed and the switch says off',r==[0,0] and not g.locator('#follow').is_checked(),r)
        c('#follow'); r=still(); ok(f'{sz} turning it on from a fixed color works',g.evaluate('S_.bg')=='rich' and g.locator('#follow').is_checked() and r[0]==0 and r[1]>8,r)
        for b in('light','deep'): c('#bg-'+b); r=still(); ok(f'{sz} {b} follows the album',r[0]==0 and r[1]>4 and g.locator('#follow').is_checked(),r)
        c('#t-layout')
        l=g.locator('#cap a'); ok(f'{sz} link opens the album on show',l.count()==1 and l.get_attribute('href').startswith('https://open.spotify.com/') and l.inner_text()=='Open in Spotify')
        c('#homescreen'); q=f'/tmp/pic/cr_{sz[0]}_collage.png'; g.locator('#phone').screenshot(path=q); f.append(q)
        r=g.evaluate("[crateLook(W_,H_,{...S_,clock:true,at:0}).all,crateLook(W_,H_,{...S_,clock:false,home:'collage'}).use].map(l=>l.map(a=>a.id).join())"); ok(f'{sz} collage holds the same albums as the crate',r[0]==r[1]); ok(f'{sz} collage asks Spotify for nothing more',len(calls)==before,calls)
        c('#size-shelf'); g.wait_for_timeout(1500); q=f'/tmp/pic/cr_{sz[0]}_home.png'; g.locator('#phone').screenshot(path=q); f.append(q)
        s=g.evaluate("shelfLists().map(r=>r.map(a=>a.id))"); flat=sum(s,[]); ok(f'{sz} three shelves, no repeats',len(s)==3 and len(set(flat))==len(flat),[len(x) for x in s])
        ok(f'{sz} asked for the two other periods only',sorted({u.split("time_range=")[1].split("&")[0] for u in calls})==['long_term','short_term'],calls)
        ok(f'{sz} shelves stay chosen',g.evaluate('S_.shelves')); n=len(calls); c('#clock'); c('#homescreen'); ok(f'{sz} periods asked for once',len(calls)==n)
        g.evaluate("document.querySelector('.home').style.display='none'") if g.locator('.home').count() else 0; g.wait_for_timeout(200); q=f'/tmp/pic/cr_{sz[0]}_bare.png'; g.locator('#phone').screenshot(path=q); f.append(q)
        c('#clock'); g.evaluate("document.querySelector('#saveboth').click()"); g.wait_for_function("!document.querySelector('#crategive').disabled",timeout=60000); g.screenshot(path=f'/tmp/pic/cr_{sz[0]}_sheet.png')
        g.locator('#crategive').click(); g.wait_for_timeout(2500); o=g.evaluate('S.at(-1)'); ok(f'{sz} twelve pictures, in order',[x[0] for x in o]==[f'setlist-crate-{k:02}.jpg' for k in range(1,13)],[x[0] for x in o])
        im=[Image.open(io.BytesIO(base64.b64decode(x[2]))).convert('RGB') for x in o]; want=g.evaluate('[W_,H_]'); ok(f'{sz} full size',all(list(m.size)==want for m in im)); ok(f'{sz} all different',len({m.resize((16,32)).tobytes() for m in im})==12); print('     size of the set, MB:',round(sum(x[1] for x in o)/1e6,1))
        # each picture against the same album shown on screen
        c('#crate [data-close]'); g.wait_for_timeout(600); miss=0
        for k in(0,5,11):
            e=g.evaluate("k=>{const o={...S_,clock:true,at:k},l=crateLook(W_,H_,o),c=document.createElement('canvas');c.width=W_;c.height=H_;paint(c.getContext('2d'),W_,H_,l,o);return c.toDataURL('image/png').split(',')[1]}",k); e=Image.open(io.BytesIO(base64.b64decode(e))).convert('RGB').resize((60,130)); d=im[k].resize((60,130)); miss=max(miss,max(abs(p-q) for A_,B_ in zip(e.get_flattened_data(),d.get_flattened_data()) for p,q in zip(A_,B_)))
        ok(f'{sz} right album in each',miss<=6,miss)
        g.evaluate("CANCEL=1;window.quick=HTMLCanvasElement.prototype.toBlob;HTMLCanvasElement.prototype.toBlob=function(f,...a){setTimeout(()=>quick.call(this,f,...a),150)};0"); g.evaluate("document.querySelector('#saveboth').click()"); g.wait_for_timeout(700); early=g.evaluate("document.querySelector('#crategive').disabled"); c('#crate [data-close]'); g.wait_for_timeout(900); ok(f'{sz} (it really was still working)',early); ok(f'{sz} closing early stops the work',g.evaluate('crate.files.length')==0 and not g.locator('#crate').is_visible()); g.evaluate("HTMLCanvasElement.prototype.toBlob=quick;0")
        g.evaluate("()=>{const b=document.querySelector('#saveboth');b.click();b.click()}"); g.wait_for_timeout(50); g.evaluate("document.querySelector('#saveboth').click()"); g.wait_for_function("!document.querySelector('#crategive').disabled",timeout=60000); c('#crategive'); ok(f'{sz} cancelled share can be tried again',g.locator('#crategive').is_enabled() and g.locator('#crate').is_visible()); c('#crate [data-close]')
        c('#size-s'); ok(f'{sz} six in the crate',g.evaluate('inCrate(S_).length')==6 and g.evaluate('crate.old.size')==1); c('#mix'); ok(f'{sz} forgotten ones can be turned off',g.evaluate('(inCrate(S_),crate.old.size)')==0); c('#mix'); c('#layout-vinyl'); ok(f'{sz} Color vinyl keeps Save crate',g.inner_text('#saveboth')=='Save crate'); c('#layout-grid'); ok(f'{sz} back to Save both',g.inner_text('#saveboth')=='Save both'); c('#homescreen'); ok(f'{sz} no errors',not g.errors,g.errors)
# few albums, and samples
with phone(app=T,init=SH) as g:
    c=lambda s:(g.evaluate("s=>document.querySelector(s).click()",s),g.wait_for_timeout(600)); c('#layout-crate'); ok('samples flip','Samples shown' in g.inner_text('#cap'),g.inner_text('#cap'))
    for n in(1,2,4,7,14):
        g.evaluate("n=>{const ids=usable().map(a=>a.id);S_.hidden=[...S_.hidden,...ids.slice(n)];draw()}",n) if 0 else g.evaluate("n=>{window.ALL??=usable().map(a=>a.id);S_.hidden=ALL.slice(n);draw()}",n); c('#homescreen'); n>4 and c('#size-shelf') if n%2 else c('#size-m') if g.locator('#size-m').count() else 0; q=f'/tmp/pic/cr_few_{n}.png'; g.locator('#phone').screenshot(path=q); f.append(q); c('#clock')
    ok('few albums, no errors',not g.errors,g.errors)
# Spotify refuses the other periods: shelves still show
old=harness.route
def route(r,app):
    if 'top/tracks' in r.request.url and 'medium_term' not in r.request.url: return r.fulfill(status=500,headers=harness.CORS)
    return old(r,app)
harness.route=route
with phone(linked=True,app=T,init=SH) as g:
    g.evaluate("document.querySelector('#layout-crate').click()"); g.wait_for_timeout(500); g.evaluate("document.querySelector('#homescreen').click()"); g.wait_for_timeout(500); g.evaluate("document.querySelector('#size-shelf').click()"); g.wait_for_timeout(2500); ok('other periods fail: shelves still show, no message',g.evaluate("shelfLists().length")==3 and not g.locator('#msg').is_visible() and not g.errors,g.errors)
harness.route=old
w,hh=230,500; o=Image.new('RGB',(9*(w+6),((len(f)+8)//9)*(hh+6)),'#777')
for i,p in enumerate(f): m=Image.open(p).convert('RGB'); m.thumbnail((w,hh)); o.paste(m,(i%9*(w+6),i//9*(hh+6)))
o.save('/tmp/pic/crate.png'); o=Image.new('RGB',(1640,900),'#777')
for i,n in enumerate(('393_page','393_sheet','375_page','375_colour')): m=Image.open(f'/tmp/pic/cr_{n}.png').convert('RGB'); m.thumbnail((400,890)); o.paste(m,(i*410,0))
o.save('/tmp/pic/crate_pages.png'); print('problems',bad)
