"""No albums left on the home screen. python crash.py [app]"""
import sys; from common import *
from PIL import Image
app=hooked(sys.argv[1],'c_x.html') if len(sys.argv)>1 else hooked(APP,'c.html'); t='_x' if len(sys.argv)>1 else ''
with dev(393,852,2,app=app) as g:
    for l in ('ranked','record','grid','wall','scatter','solo','spotlight','poster','spiral','shelf','steps'):
        g.errors.clear(); g.evaluate("l=>{T.S.hidden=[];Object.assign(T.S,{layout:l,clock:false});T.sync();T.draw()}",l)
        n=g.evaluate("T.usable().length"); g.evaluate("T.tab('albums')"); g.wait_for_timeout(700)
        for _ in range(n): g.locator('#list li:not(.off) [data-k^=h]').first.dispatch_event('click')
        print(l,n,'errors',g.errors[:1],'message',g.is_visible('#msg') and g.inner_text('#msgt'),'| caption',g.inner_text('#cap'),'| drawn',g.evaluate('T.shown.use.length'))
        if l=='record': g.screenshot(path=f'out/crash{t}.png')
