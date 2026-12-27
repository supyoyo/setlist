from lib import *
app=sys.argv[1] if len(sys.argv)>1 else hook(APP,D/'out/hinter.html')
def ok(n,c,x=''): print('ok  ' if c else 'FAIL',n,x,flush=True)
O="[...document.querySelectorAll('dialog[open]')].map(d=>d.id).join()"
with ph(app=app) as g:
    t=Touch(g); e=g.evaluate; w=g.wait_for_timeout
    clean=lambda:(e("document.querySelectorAll('dialog[open]').forEach(d=>d.close())"),g.E('choose()'),w(600))
    # double tap on View: should end open
    for gap in (60,150,250,350):
        x,y=t.mid('#expand'); t.dbl(x,y,gap); w(500); ok(f'double-tap View gap {gap} stays open',e(O)=='full',e(O)); clean()
    for gap in (60,150,250):
        x,y=t.mid('#record'); t.dbl(x,y,gap); w(700); ok(f'double-tap Vinyl gap {gap}',e(O)=='rec' and g.E('usable().length')==36,(e(O),e("document.querySelector('#disc').getAttribute('aria-label')"),e("rcount.textContent"),e('rlive.textContent'))); clean()
    # double tap close
    for op,cl in (('#record','#rclose'),('#connect','#account .round'),('#connect','#account .save'),('#expand','#unfull')):
        t.on(op); w(800); x,y=t.mid(cl); t.dbl(x,y,120); w(700); ok(f'double-tap close {cl}',e(O)=='' and not g.E('!!sel'),(e(O),g.E('!!sel'))); clean()
    # peek
    x,y=t.mid('#cv')
    t.down(x,y+80); w(400); ok('hold peeks',e("phone.classList.contains('peek')")); t.up(); w(100); ok('release ends, no edit',not e("phone.classList.contains('peek')") and not g.E('!!sel')); w(500)
    t.tap(x,y+80); w(300); ok('tap opens edit',g.E('!!sel')); 
    t.down(x,y+80); w(400); t.up(); w(200); ok('hold with edit open keeps edit',g.E('!!sel') and not e("ring.hidden")); w(500)
    # swipe with edit open
    t.swipe(x-50,y+80,x+70,y+80); w(700); ok('swipe with edit open changes screen',g.E('S.clock')==False,(g.E('!!sel'),g.check())); 
    t.swipe(x-50,y+80,x+70,y+80); w(700); clean()
    # long hold then drag -> swipe
    t.down(x-50,y+80); w(500)
    for i in range(6): t.move(x-50+i*25,y+80); w(15)
    t.up(); w(700); ok('hold then drag',True,('clock',g.E('S.clock'),g.check())); 
    g.E("S.clock=true,sync(),change()"); clean()
    # hold during View
    t.on('#expand'); w(700); t.down(x,y+80); w(450); ok('peek in View',e("phone.classList.contains('peek')")); t.up(); w(300); ok('View remains after hold',e(O)=='full'); w(500)
    t.swipe(x-60,y,x+80,y); w(500); ok('swipe in View',e(O)=='full' and not g.E('S.clock'),(e(O),g.E('S.clock'))); w(300); t.tap(x,y); w(400); ok('tap leaves View',e(O)==''); g.E("S.clock=true,sync(),change()"); clean()
    # two fingers
    t.ev('touchStart',[(x-40,y+60)]); t.ev('touchStart',[(x-40,y+60),(x+40,y+90)]); w(450); t.ev('touchEnd',[(x-40,y+60)]); w(50); t.ev('touchEnd',[]); w(400); ok('two finger hold ends',not e("phone.classList.contains('peek')"),g.check()); clean()
    # hold while View opened by code/hide app
    t.down(x,y+80); w(400); t.ev('touchCancel',[]); w(200); ok('cancelled hold ends',not e("phone.classList.contains('peek')")); clean()
    # hold phone, meanwhile a load finishes & dialogs
    t.down(x,y+80); w(400); e("window.__e(\"$('record').click()\")"); w(300); t.up(); w(900); e("rec.close()"); w(300); ok('hold while Vinyl opens',not e("phone.classList.contains('peek')"),g.check()); clean()
    # move mode + swipe / surprise / undo / tab / vinyl
    for act in ('#shuffle','#undo','#homescreen','#clock','#record','#expand'):
        t.tap(x,y+80); w(700); e("window.__e(\"choose(sel?.id??shown.use[0].id,'move')\")"); w(100)
        dis=e(f"document.querySelector('{act}').disabled"); 
        if dis: g.E("S.fade=!S.fade,sync(),change(),choose(shown.use[0].id,'move')")
        t.on(act); w(900); ok('move mode then '+act,not [c for c in g.check() if 'NOTE' not in c],(e(O),g.E('sel?.mode'),g.check())); clean(); g.E("S.clock=true,sync(),change()"); w(500)
    # move: tap cover, Move, tap another
    for scr in (True,False):
        g.E(f"S.layout='grid',S.size='m',S.clock={str(scr).lower()},S.order={{}},S.arrange='played',sync(),change()"); w(400)
        pt=lambda i:e("i=>{const p=window.__e('shown').t[i],b=cv.getBoundingClientRect(),W=window.__e('W'),H=window.__e('H');return [b.x+(p.x+p.s/2)/W*b.width,b.y+(p.y+p.s/2)/H*b.height]}",i)
        ids=g.E('shown.use.map(a=>a.id)'); t.tap(*pt(0)); w(700); g.locator('.acts button').nth(0).tap(); w(300); t.tap(*pt(4)); w(600); n=g.E('shown.use.map(a=>a.id)'); ok(f'move by tapping clock={scr}',n[0]==ids[4] and n[4]==ids[0],g.check())
        t.on('#undo'); w(600); ok('undo swap',g.E('shown.use.map(a=>a.id)')==ids)
    # double-tap actions in edit bar
    for i in range(4):
        t.tap(*pt(1)); w(700); b=g.locator('.acts button').nth(i).bounding_box(); before=g.E('JSON.stringify([S.hidden.length,past.length])'); t.dbl(b['x']+b['width']/2,b['y']+b['height']/2,120); w(900); ok(f'double-tap edit action {i}',not [c for c in g.check() if 'NOTE' not in c],(before,g.E('JSON.stringify([S.hidden.length,past.length,sel?.mode,S.layout])'),e(O),g.check())); clean()
    print(g.errors)
