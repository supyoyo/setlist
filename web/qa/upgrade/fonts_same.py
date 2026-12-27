# With normal fonts, is the finished picture the same before and after the fix? Also with a font server that takes 3 seconds.
import sys; sys.argv=['x']; from upgrade_test import *; import time,hashlib
def shot(p,l,c):
    p.click('layout-'+l); p.click(c); p.g.wait_for_timeout(500); return hashlib.md5(p.js("document.getElementById('cv').toDataURL()").encode()).hexdigest()[:8]
with sync_playwright() as pw:
    b=pw.chromium.launch(); h0=h.HOME; A=NEW; F=(OUT/'fixed.html').read_text(); r={}
    for n,h_ in(('build',A),('fixed',F),('fixed slow fonts',F)):
        p=P(b,{**BASE,'settings':{'fade':False,'layout':'poster'}})
        if 'slow' in n:
            held=[]; o=p.route
            def rt(r):
                if 'fonts.googleapis' in r.request.url: held.append(r); return
                o(r)
            p.c.unroute_all(); p.c.route('**/*',rt)
        p.go(h_) if 'slow' not in n else (p.__setattr__('html',h_),p.g.goto(h0,wait_until='commit'),p.g.wait_for_timeout(3000),print('  before fonts:',p.st()['cap']),[o(x) for x in held]); p.g.wait_for_timeout(3500); first=hashlib.md5(p.js("document.getElementById('cv').toDataURL()").encode()).hexdigest()[:8]
        r[n]=[first]+[shot(p,l,c) for l in('poster','solo','ranked') for c in('homescreen','clock')]+[p.js("getComputedStyle(document.querySelector('h1')).fontFamily.slice(0,20)+[...document.fonts].filter(f=>f.status=='loaded').length"),p.err]; print(n,r[n])
    print('SAME' if r['build']==r['fixed']==r['fixed slow fonts'] else 'DIFFERENT')
