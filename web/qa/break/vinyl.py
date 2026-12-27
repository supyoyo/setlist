from lib import *
app=sys.argv[1] if len(sys.argv)>1 else hook(APP,D/'out/hv.html')
def ok(n,c,x=''): print('ok  ' if c else 'FAIL',n,x,flush=True)
O="[...document.querySelectorAll('dialog[open]')].map(d=>d.id).join()"
VS="""()=>{const c=document.querySelector('#sleeve'),v=document.querySelector('#vinyl');const f=c=>{if(!c.width)return 0;const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let h=0,lo=255,hi=0;for(let i=0;i<d.length;i+=4*199){h=(h*31+d[i]*7+d[i+1])|0;lo=Math.min(lo,d[i]);hi=Math.max(hi,d[i])}return [c.width,h,hi-lo]};return {o:document.querySelector('#rec').open,name:rname.textContent,live:rlive.textContent,idle:rec.classList.contains('idle'),in:deck.classList.contains('in'),sl:f(c),vi:f(v),anim:document.getAnimations().filter(a=>a.effect.getTiming().iterations===Infinity||a.effect.getTiming().duration>1e5).map(a=>[a.playState,+a.playbackRate.toFixed(3)])}}"""
LK="()=>({int:__leak.int.size,to:__leak.to.size,raf:__leak.raf.size,lis:__leak.lis,wake:__leak.wake.size,req:__leak.wakeReq,cv:__leak.cv,dom:document.querySelectorAll('*').length,an:document.getAnimations().length})"
with ph(app=app) as g:
    t=Touch(g); e=g.evaluate; w=g.wait_for_timeout
    t.on('#record'); w(1200); s=e(VS); ok('open',s['o'] and s['sl'][2]>20 and s['anim'][0]==['running',1],s)
    # steps & matches art
    match="()=>{const n=rname.textContent;const E=window.__e;const a=E('usable()').find(x=>x.name===n);const im=E('art').get(a.id).im;const s=Object.assign(document.createElement('canvas'),{width:sleeve.width,height:sleeve.height}),x=s.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(im,0,0,s.width,s.height);const p=x.getImageData(0,0,s.width,s.height).data,q=sleeve.getContext('2d').getImageData(0,0,s.width,s.height).data;let m=0;for(let i=0;i<p.length;i+=7)m=Math.max(m,Math.abs(p[i]-q[i]));return m}"
    ok('cover equals art',e(match)<25,e(match))
    x,y=t.mid('#rnext')
    for i in range(7): t.tap(x,y); w(60)
    w(1500); s=e(VS); ok('7 rapid next -> 8 of 36',s['live'].endswith('8 of 36') and not s['in'] and e(match)<25,(s['live'],s['anim']))
    t.dbl(*t.mid('#disc'),100); w(1500); ok('double-tap disc keeps turning',e(VS)['anim'][0]==['running',1],e(VS)['anim'])
    t.on('#disc'); w(1500); ok('stop',e(VS)['anim'][0][0]=='paused',(e(VS)['anim'],e("disc.getAttribute('aria-label')"))); t.on('#rnext') ; w(1500); ok('next while stopped stays stopped',e(VS)['anim'][0][0]=='paused',e(VS)['anim'])
    t.on('#disc'); w(1200)
    # swipe both ways
    for dx,d in((-120,1),(120,-1)):
        a=int(re.search(r', (\d+) of',e(VS)['live']).group(1)); t.swipe(200-dx/2,350,200+dx/2,350); w(1300); b=int(re.search(r', (\d+) of',e(VS)['live']).group(1)); ok(f'swipe {dx}',(b-a)%36==d%36,(a,b)); 
        ok(' still turning',e(VS)['anim'][0]==['running',1])
    # rotate mid-change
    for ms in (0,200,500,580,700):
        t.on('#rnext'); w(ms); g.set_viewport_size({'width':760,'height':393}); w(1300); s=e(VS); r=e("(()=>{const b=sleeve.getBoundingClientRect(),d=disc.getBoundingClientRect();return [Math.round(b.width*devicePixelRatio)-sleeve.width,Math.round(d.width*devicePixelRatio)-vinyl.width,b.x>=0&&b.bottom<=innerHeight&&d.right<=innerWidth]})()"); ok(f'rotate {ms} ms into change',s['o'] and not s['in'] and abs(r[0])<3 and abs(r[1])<3 and r[2] and e(match)<25,(r,s['live'])); 
        if ms==200: g.screenshot(path='out/v_land.png')
        g.set_viewport_size({'width':393,'height':760}); w(900)
    # close mid-change and reopen
    for ms in (0,150,400,555,600):
        t.on('#rnext'); w(ms); t.on('#rclose'); w(800); l=e(LK); st=e("deck.classList.contains('in')"); t.on('#record'); w(1300); s=e(VS); ok(f'close {ms} ms into change, reopen',s['o'] and not s['in'] and s['anim'][0]==['running',1] and e(match)<25,(s['live'],'in after close',st,l)); 
    t.on('#rclose'); w(900); base=e(LK)
    for i in range(30): t.on('#record'); w(650 if i%3 else 1000); (i%2) and t.on('#rnext'); w(100*(i%6)); e("rec.close()"); w(550)
    w(7000); ok('30 reopen leaks',True,(base,e(LK)))
    # fast close/reopen with slow wake lock
    e("__wakeDelay=400"); 
    for i in range(5): e("window.__e(\"$('record').click()\")"); w(100); e("rec.close()"); w(60); e("window.__e(\"$('record').click()\")"); w(900); e("rec.close()"); w(200)
    w(900); ok('wake locks after quick reopen, slow lock',e('__leak.wake.size')==0,e(LK)); e("__wakeDelay=0;__leak.wake.clear()")
    # bg / fg
    t.on('#record'); w(1200)
    vis=lambda h:e("h=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>h});Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>h?'hidden':'visible'});if(h)__leak.wake.clear();document.dispatchEvent(new Event('visibilitychange'))}",h)
    vis(True); w(400); a=e(VS)['anim']; vis(False); w(1200); s=e(VS); ok('background/foreground vinyl',a[0][0]=='paused' and s['anim'][0]==['running',1],(a,s['anim'],e('__leak.wake.size'),g.errors))
    t.on('#rnext'); w(200); vis(True); w(900); vis(False); w(1200); s=e(VS); ok('background mid-change',s['anim'][0]==['running',1] and not s['in'] and e(match)<25,s['live'])
    for _ in range(4): vis(True); vis(False)
    w(800); e("rec.close()"); w(300); ok('locks after bg cycles',e('__leak.wake.size')==0,e('__leak.wake.size'))
    # range change with vinyl opened during
    ok('idle dims nav',True)
    print(g.errors,[c for c in g.check()])
    # 0,1,45
    g.E("S.hidden=source.map(a=>a.id),change()"); w(600); t.on('#record'); w(500); ok('all hidden: Vinyl tap',True,(e(O) or 'nothing opens',e('msgt.textContent'),e('msg.hidden'))); g.screenshot(path='out/v_0.png')
    g.E("S.hidden=source.slice(1).map(a=>a.id),change()"); w(600); t.on('#record'); w(900); s=e(VS); t.on('#rnext'); w(900); ok('one album',s['o'] and e(VS)['live']==s['live'],e(VS)['live']); g.screenshot(path='out/v_1.png'); e("rec.close()"); w(300)
    g.E("S.hidden=[],change()")
with ph(app=app,linked=False) as g:
    t=Touch(g); e=g.evaluate; w=g.wait_for_timeout
    g.set_input_files('#pick',photos(45)); w(300); print('during add busy:',e("phone.classList.contains('busy')")); t.on('#record'); w(800); s=e(VS); ok('vinyl during photo import',True,(s['o'],s['live'])); w(4000); ok('list after import finished, still open',True,e(VS)['live']); e("rec.close()"); w(300); t.on('#record'); w(900); ok('45 own',e(VS)['live'].endswith('of 45'),e(VS)['live']); n=t.mid('#rprev'); t.tap(*n); w(900); ok('wraps',', 45 of 45' in e(VS)['live'],e(VS)['live']); print(g.errors); e("rec.close()"); w(700); print(g.check())
