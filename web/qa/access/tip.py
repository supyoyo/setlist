from lib import *
from contrast_all import audit
for sz in((393,760),(375,667),(320,568),(844,390),(1280,800)):
  for sch in('light','dark'):
    with phone(linked=True,app=APP,size=sz,scheme=sch,scale=1) as g:
        g.tap('#record') if sz[0]<900 else g.click('#record'); g.wait_for_timeout(1000)
        r=g.evaluate("[rtip,rtime,rclose].map(e=>{const g=document.createRange();g.selectNodeContents(e);const r=(e.id=='rclose'?e:g).getBoundingClientRect();return [r.left,r.right,r.top,r.bottom].map(Math.round)})")
        hit=r[0][0]<r[1][1] and r[0][3]>r[1][2] and r[0][2]<r[1][3] or r[0][1]>r[2][0]
        res=[]; audit(g,'t',res); g.screenshot(path=f'tip_{sz[0]}_{sch}.png'); d=g.locator('#disc').bounding_box(); g.wait_for_timeout(500)
        g.mouse.click(d['x']+d['width']*.5,d['y']+20); g.wait_for_timeout(300); a=g.evaluate("[rtip.hidden,disc.ariaLabel]"); g.evaluate("rec.close();record.click()"); g.wait_for_timeout(200)
        print(sz,sch,'overlap' if hit else 'clear',r,[x[1] for x in res if 'rtip' in x[3]],a,'reopen hidden',g.evaluate("rtip.hidden"),g.errors)
