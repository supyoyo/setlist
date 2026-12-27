from lib import *
P=print
with phone(linked=True,app=APP) as g:   # touch after idle with focus
    g.tap('#record'); g.wait_for_timeout(1200); g.tap('#rnext'); g.wait_for_timeout(1000); P('after tap',g.evaluate(FOC)); g.wait_for_timeout(6800)
    P('idle, focus kept',g.evaluate("[rec.className,getComputedStyle(document.querySelector('.about nav')).opacity,rname.textContent]")); 
    b=g.locator('#rnext').bounding_box(); g.touchscreen.tap(b['x']+20,b['y']+20); g.wait_for_timeout(1000); P('1 tap on VISIBLE next ->',g.evaluate("[rname.textContent,rcount.textContent]"))
    b=g.locator('#rclose').bounding_box(); g.touchscreen.tap(b['x']+20,b['y']+20); g.wait_for_timeout(300); P('open',g.evaluate('rec.open'))
for red in('reduce','no-preference'):
  with phone(linked=True,app=APP) as g:
    g.emulate_media(reduced_motion=red); g.evaluate("window.__a=[];{const o=Element.prototype.animate;Element.prototype.animate=function(...a){__a.push(this.id||this.tagName);return o.apply(this,a)}};0")
    anim=lambda:g.evaluate("[...new Set([...document.getAnimations().map(a=>(a.effect.target.id||a.effect.target.className||a.effect.target.tagName)+(a.transitionProperty||a.animationName||'waapi')),...__a.splice(0)])]")
    R=lambda n,js:(g.evaluate(js),g.wait_for_timeout(40),P(red,n,anim()),g.wait_for_timeout(500))
    R('layout',"document.querySelector('#layout-grid').click()");R('home','homescreen.click()');R('tab albums',"document.querySelector('#t-albums').click()");R('edit',"document.querySelector('.list .cover').click()");R('done',"document.querySelector('.round').click()");R('switch','fade.click()');R('vinyl','record.click()')
    P(g.evaluate("[disc.disabled,disc.getAttribute('aria-label'),disc.tabIndex,document.activeElement.id]"));R('next','rnext.click()');g.wait_for_timeout(6500);P('idle',g.evaluate("[rec.className,getComputedStyle(document.querySelector('.about nav')).opacity]"));R('close','rclose.click()');R('sheet',"document.querySelector('#connect').click()");R('range',"account.close();document.querySelector('#range-long_term').click()");R('refresh','refresh.click()');R('expand','expand.click()')
