from lib import *
app=sys.argv[1] if len(sys.argv)>1 else hook(APP,D/'out/hs.html')
def ok(n,c,x=''): print('ok  ' if c else 'FAIL',n,x,flush=True)
O="[...document.querySelectorAll('dialog[open]')].map(d=>d.id).join()"
CMP="""async()=>{const f=__share.files.at(-1);const b=await createImageBitmap(f);const E=__e;const c=Object.assign(document.createElement('canvas'),{width:b.width,height:b.height}),x=c.getContext('2d',{willReadFrequently:true});x.drawImage(b,0,0);const p=x.getImageData(0,0,b.width,b.height).data,q=E('cx').getImageData(0,0,b.width,b.height).data;let m=0;for(let i=0;i<p.length;i++)m=Math.max(m,Math.abs(p[i]-q[i]));return [b.width,b.height,m,f.name,f.type,f.size]}"""
with ph(app=app,scale=3) as g:
    t=Touch(g); e=g.evaluate; w=g.wait_for_timeout; bad=0;k=0
    vis=lambda h:e("h=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>h});document.dispatchEvent(new Event('visibilitychange'))}",h)
    for scr in ('lock','home'):
        t.on('#clock' if scr=='lock' else '#homescreen'); w(600)
        for l in g.E('LAYOUTS.map(l=>l[0])'):
            g.E(f"$('layout-{l}').click(),reveal('layout-{l}')"); w([0,120,700][k%3]); n=e('__share.calls')
            x,y=t.mid('#save'); (t.dbl(x,y,100) if k%2 else t.tap(x,y)); w(2200); r=e(CMP); c=[c for c in g.check() if 'NOTE' not in c]; k+=1
            good=r[0]==1179 and r[1]==2556 and r[2]==0 and e(O)=='saved' and e('__share.calls')==n+1 and not c and not g.errors
            si=e("async()=>{const i=savimg;await i.decode();return [i.naturalWidth,i.naturalHeight]}")
            if not good or si!=[1179,2556]: ok(f'save {scr} {l}',False,(r,e(O),e('__share.calls')-n,c,si,g.errors))
            else: bad+=1
            e("saved.close()"); w(600)
    print('saves good',bad,'of 22; last',r)
    e("__share.mode='cancel'"); t.on('#save'); w(1200); ok('cancelled share: nothing opens, can retry',e(O)=='' and not g.check(),g.check()); e("__share.mode='ok'"); t.on('#save'); w(1500); ok('retry works',e(O)=='saved'); e("saved.close()"); w(600)
    e("__share.mode='fail'"); t.on('#save'); w(1200); ok('refused share shows picture',e(O)=='saved',e('savhint.textContent')); e("saved.close();__share.mode='ok'"); w(600)
    # share sheet sends app to background and back
    for ms in (0,50,400):
        e("__share.wait=1000"); t.on('#save'); w(500); vis(True); w(200); vis(False); w(300+ms if ms else 310); w(900); ok(f'share while app goes to background ({ms})',e(O)=='saved' and not g.errors,(e(O),e('__share.wait'),g.errors,e('window.__rej'))); e("window.__rej=[];saved.open&&saved.close()"); w(600)
    e("__share.wait=0;__share.during=()=>{document.dispatchEvent(new Event('visibilitychange'))}"); t.on('#save'); w(1500); ok('return from share sheet redraws just before share resolves',e(O)=='saved',(e(O),e('window.__rej'))); e("window.__rej=[];saved.open&&saved.close();delete __share.during"); w(800)
    # change layout while saving is encoding
    g.E("$('layout-grid').click()"); t.on('#save'); w(5); g.E("$('layout-wall').click()"); w(1800); e("saved.open&&saved.close()"); w(600); t.on('#save'); w(1500); ok('save after changing layout during a save',e(CMP)[2]==0,e(CMP)); e("saved.open&&saved.close()"); w(600)
    g.E("$('layout-grid').click()"); t.on('#save'); w(20); g.E("$('layout-solo').click()"); w(100)
    n=e('__share.calls'); w(60); t.on('#save'); w(1500); ok('save again at once',e(CMP)[2]==0,(e('__share.calls')-n,e(CMP)));  e("saved.open&&saved.close()"); w(600); print(g.errors,g.check())
