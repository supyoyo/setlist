from lib import *
import subprocess
app=sys.argv[1] if len(sys.argv)>1 else hook(APP,D/'out/hm.html')
tag=pathlib.Path(app).stem
with ph(app=app) as g:   # hide everything by real taps, Home + Grid
    t=Touch(g); w=g.wait_for_timeout; t.on('#homescreen'); w(500); g.E("$('layout-grid').click(),S.hidden=source.slice(1).map(a=>a.id),change()"); w(400); t.on('#t-albums'); w(800); g.locator('[data-k^=h]').first.tap(); w(900); g.screenshot(path=f'out/zero_{tag}.png'); print('hide last album, Home+Grid:',g.errors,'message shown:',not g.evaluate('msg.hidden'),g.evaluate('msgt.textContent')); g.errors.clear()
    if not g.evaluate('msg.hidden'): t.on('#msgb'); w(900); print(' after Show them all',g.check())
with ph(app=app) as g:   # double tap in the edit bar
    t=Touch(g); w=g.wait_for_timeout; g.E("$('layout-grid').click()"); w(500)
    for i,n in enumerate(['Move','Replace','Make first','Hide']):
        g.E("choose(shown.use[1].id)"); w(700); ids=g.E('shown.use.map(a=>a.id).join()'); s0=g.E('S.size+S.layout'); p=g.E('past.length'); b=g.locator('.acts button').nth(i).bounding_box(); dbl2(g,b['x']+b['width']/2,b['y']+b['height']/2,110); w(1100); d=g.E('past.length')-p; print(n,'double tap: changes made',d,'(want',i//2,')',s0,'->',g.E('S.size+S.layout'),g.check()); g.E("choose()"); w(600)
for on in (1,):
    with ph(app=app,init="if(!window.__on){const F=fetch;window.fetch=(...a)=>window.__on?F(...a):Promise.reject(new TypeError('x'))}") as g:
        w=g.wait_for_timeout; w(800); print('start offline, signed in:',g.check(),g.evaluate('cap.textContent')); g.evaluate("window.__on=1"); g.evaluate("dispatchEvent(new Event('online'))"); w(2500); print(' online again:',g.check(),g.E('isSample'),g.errors)
