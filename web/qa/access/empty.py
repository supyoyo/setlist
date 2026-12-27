from lib import *
LAY='ranked spotlight grid wall steps scatter poster spiral shelf record solo'.split()
with phone(linked=True,app=APP) as g:
    for s in('#clock','#homescreen'):
        for l in LAY:
            g.errors.clear(); g.evaluate(f"document.querySelector({s!r}).click();document.querySelector('#layout-{l}').click();document.querySelector('#t-albums').click()"); g.wait_for_timeout(400)
            g.evaluate("for(let i=0;i<50;i++)document.querySelector('.list li:not(.off) [data-k^=h]')?.click()"); g.wait_for_timeout(400)
            print(s,l,g.evaluate("[msg.hidden?'NO MESSAGE':msgt.textContent,document.querySelectorAll('.list li:not(.off) [data-k^=h]').length+' still shown as visible']"),[e[:80] for e in g.errors[:1]])
            if l=='grid': g.wait_for_timeout(500); g.screenshot(path='empty_%s%s.png'%(s[1:],'_fixed' if 'fixed' in APP else ''))
            g.evaluate("(()=>{for(const b of document.querySelectorAll('.list li.off [data-k^=h]')){document.querySelector('.list li.off [data-k^=h]')?.click()}})()"); g.wait_for_timeout(200)
            if g.locator('.list li.off').count(): g.evaluate("for(let i=0;i<60;i++)document.querySelector('#undo').click()"); g.wait_for_timeout(300)
# Spotify has nothing yet, on the Home screen view
import harness
o=harness.tracks; harness.tracks=lambda r:[]
for clock in('true','false'):
  with phone(linked=True,app=APP,init="localStorage['sleeves.settings']='{\"clock\":%s}'"%clock) as g: print('no listening, lock =',clock,g.evaluate("[msg.hidden,msgt.textContent,msgb.textContent]"),g.errors[:2])
harness.tracks=o
