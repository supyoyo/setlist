from lib import *
def P(*a): print(*a,flush=True)
with phone(linked=False,app=APP,init=LIVE) as g:
    P('--- first run tree'); [P('  ',x) for x in tree(g)]
    P('order'); [P('  ',x) for x in walk(g,17)]; P(said(g))
    g.focus('#save'); g.keyboard.press('Enter'); g.wait_for_timeout(800); P('setup',g.evaluate(FOC)); [P('  ',x) for x in tree(g)]; [P('  ',x) for x in walk(g,5)]
    g.keyboard.press('Escape'); g.wait_for_timeout(200); P('return',g.evaluate(FOC))
    g.keyboard.press('Enter'); g.wait_for_timeout(800); g.keyboard.press('Tab');g.keyboard.press('Enter');g.wait_for_timeout(800);P('step2',g.evaluate(FOC)); [P('  ',x) for x in walk(g,6)]
    g.focus('#st2 .save');g.keyboard.press('Enter');g.wait_for_timeout(800);P('step3',g.evaluate(FOC));g.focus('#cid');g.keyboard.type('abc');g.keyboard.press('Enter');g.wait_for_timeout(100);P('err',g.evaluate(FOC),said(g)); 
    g.keyboard.press('Control+a');g.keyboard.type('0123456789abcdef'*2);g.keyboard.press('Enter');g.wait_for_timeout(1000);g.focus('#agree');g.keyboard.press('Enter');g.wait_for_timeout(2500);P('linked',g.evaluate(FOC),said(g),g.inner_text('#save'))
    # layouts
    g.focus('#layout-ranked')
    for i in range(11): 
        g.keyboard.press('ArrowRight');g.wait_for_timeout(350);f=g.evaluate(FOC);P(' lay',f,said(g)); 
        r=g.evaluate("(()=>{const r=document.activeElement.closest('label').getBoundingClientRect();return [r.left|0,r.right|0]})()"); 
        if r[0]<0 or r[1]>393: P('   OFFSCREEN',r)
        if g.is_visible('#sizerow'):
            n=g.locator('#size input').count(); lay=g.evaluate('document.activeElement.id'); g.focus('#size input:checked')
            for j in range(n):
                g.keyboard.press('ArrowRight');g.wait_for_timeout(120); f=g.evaluate(FOC)
                if 'size-' not in f: P('   SIZE FOCUS LOST',f)
            g.focus('#'+lay)
    said(g)
    g.focus('#clock');g.keyboard.press('ArrowDown');g.wait_for_timeout(500);P('home',g.evaluate(FOC),said(g),g.evaluate("cap.textContent"))
    g.wait_for_timeout(3600);P(said(g))
    g.focus('#t-layout');g.keyboard.press('ArrowRight');g.wait_for_timeout(300);P('color',g.evaluate(FOC)); [P('  ',x) for x in walk(g,6)]
    g.focus('#bg-deep')
    for i in range(8): g.keyboard.press('ArrowRight');g.wait_for_timeout(300);P('  sw',g.evaluate(FOC),said(g))
    g.focus('#arrange-played');g.keyboard.press('ArrowRight');g.wait_for_timeout(400);P(' arr',g.evaluate(FOC),said(g)); g.keyboard.press('ArrowLeft')
    g.focus('#t-colour');g.keyboard.press('ArrowRight');g.keyboard.press('ArrowRight');g.wait_for_timeout(700);P('albums',g.evaluate(FOC)); [P('  ',x) for x in walk(g,7)]
    hid=g.evaluate("document.querySelectorAll('.list [data-k^=f]')[3].focus()");P(g.evaluate(FOC));g.keyboard.press('Enter');g.wait_for_timeout(500);P(' first->',g.evaluate(FOC),said(g))
    g.keyboard.press('Enter');g.wait_for_timeout(500);P(' hide->',g.evaluate(FOC),said(g))
    g.focus('.list .cover >> nth=2');g.keyboard.press('Enter');g.wait_for_timeout(700);P('edit',g.evaluate(FOC)); [P('  ',x) for x in walk(g,6)]
    g.focus('.acts button:enabled');P(' BACK FROM EDIT'); [P('  ',x) for x in walk(g,6,True)]
    g.focus('.acts button:enabled');g.keyboard.press('Enter');g.wait_for_timeout(600);P(' move',g.evaluate(FOC)); [P('  ',x) for x in walk(g,2)];g.keyboard.press('Enter');g.wait_for_timeout(500);P(' swapped',g.evaluate(FOC),said(g))
    g.focus('#undo')
    for i in range(3):g.keyboard.press('Enter');g.wait_for_timeout(400);P(' undo',g.evaluate(FOC),said(g))
    g.focus('#expand');g.keyboard.press('Enter');g.wait_for_timeout(500);P('full',g.evaluate(FOC),[x for x in tree(g)]);g.keyboard.press('Enter');g.wait_for_timeout(300);P(' ret',g.evaluate(FOC))
    g.focus('#record');g.keyboard.press('Enter');g.wait_for_timeout(1200);P('vinyl',g.evaluate(FOC),said(g)); [P('  ',x) for x in tree(g)]; [P('  ',x) for x in walk(g,6)]
    g.focus('#disc');g.wait_for_timeout(7000);P(' idle',g.evaluate("[rec.className,getComputedStyle(document.querySelector('.about nav')).opacity]"));P('  ',[x for x in tree(g) if x[0] in('link','button')]); 
    g.keyboard.press('Tab');g.wait_for_timeout(600);P('  tab in',g.evaluate(FOC),g.evaluate("rec.className"));g.wait_for_timeout(6500);P('  stays',g.evaluate(FOC),g.evaluate("[rec.className,getComputedStyle(document.querySelector('.about nav')).pointerEvents]"))
    g.focus('#rnext');g.keyboard.press('Enter');g.wait_for_timeout(1000);P(' next',g.evaluate(FOC),said(g));g.keyboard.press('ArrowLeft');g.wait_for_timeout(1000);P(' left',said(g))
    g.focus('#disc');g.keyboard.press('Space');g.wait_for_timeout(1000);P(' pause',g.evaluate(FOC),g.evaluate("vinyl.getAnimations().map(a=>a.playState)"))
    g.focus('#rclose');g.keyboard.press('Enter');g.wait_for_timeout(300);P(' closed',g.evaluate(FOC))
    g.evaluate("navigator.canShare=undefined");g.focus('#save');g.keyboard.press('Enter');g.wait_for_timeout(2500);P('save',g.evaluate(FOC)); [P('  ',x) for x in tree(g)]; g.keyboard.press('Escape');g.wait_for_timeout(200);P(' ret',g.evaluate(FOC))
    P(g.errors)
