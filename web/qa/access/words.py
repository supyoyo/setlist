from lib import *
import base64,pathlib
P=lambda *a:print(*a,flush=True)
ST=lambda g:g.evaluate("(()=>({cap:cap.textContent,hint:hint.hidden?null:hint.textContent,sizel:sizerow.hidden?null:sizel.textContent,order:document.querySelector('#arrange-played').nextSibling.textContent,msg:msg.hidden?null:msgt.textContent+' ['+msgb.textContent+']',save:document.querySelector('#save').textContent+'/'+document.querySelector('#connect').textContent,note:document.querySelector('.note')?.textContent,adds:[...document.querySelectorAll('.add')].map(e=>e.textContent)}))()")
C=lambda g,s,w=500:(g.evaluate(f"document.querySelector({s!r}).click()"),g.wait_for_timeout(w))
LAY='ranked spotlight grid wall steps scatter poster spiral shelf record solo'.split()
def lays(g,t):
    for s in('#clock','#homescreen'):
        C(g,s,4200)
        for l in LAY: C(g,'#layout-'+l,250);x=ST(g);P(t,s,l,'|',x['cap'],'|',x['hint'],'|',x['sizel'])
    C(g,'#layout-ranked')
with phone(linked=False,app=APP) as g:
    P('SAMPLES',ST(g)); lays(g,'samples'); C(g,'#clock'); C(g,'#range-long_term');P('range',ST(g)['cap']);g.screenshot(path='w_range.png');C(g,'#arrange-colour');P('colour',ST(g));C(g,'#t-albums',700);C(g,'.list [data-k^=f]:not([style])');P('edit',ST(g)); C(g,'#connect',2500);P('saved',g.evaluate("saved.innerText"))
    P('all sample text',g.evaluate("list.innerText").replace('\n','|')[:300])
meta=__import__('json').load(open('/home/claude/sleeves/ut/art/meta.json'))
for n in(3,1,8):
  with phone(linked=False,app=APP) as g:
    f=[str(p) for p in sorted(pathlib.Path('/home/claude/sleeves/ut/art').glob('alb*.jpg'))[:n]]; g.set_input_files('#pick',f);g.wait_for_timeout(2500)
    C(g,'#t-albums',700);P('OWN',n,ST(g));lays(g,f'own{n}');C(g,'#clock');C(g,'#range-long_term');P('own range',ST(g)['cap']);C(g,'#singles');P('own singles',ST(g)['cap'])
    for _ in range(n): C(g,".list li:not(.off) [data-k^=h]",300)
    P('own all hidden',ST(g)); g.screenshot(path=f'w_ownhid{n}.png')
with phone(linked=True,app=APP) as g:
    P('LINKED',ST(g));lays(g,'linked');C(g,'#clock');C(g,'#range-short_term',1500);P(ST(g)['cap']);C(g,'#range-long_term',1500);P(ST(g)['cap']);C(g,'#singles');P('singles',ST(g)['cap'])
    P('ntitles',g.evaluate("getComputedStyle(cap).height")); C(g,'#arrange-colour');P('colour',ST(g))
    C(g,'#t-albums',700)
    for i in range(45):
        if not g.locator(".list li:not(.off) [data-k^=h]").count(): break
        C(g,".list li:not(.off) [data-k^=h]",120); x=ST(g); n=g.locator(".list li:not(.off) [data-k^=h]").count()
        if n<4: P('left',n,x['cap'],x['hint'],x['msg'],x['sizel']); g.screenshot(path=f'w_left{n}.png')
    C(g,'#msgb');P('after show all',ST(g)['cap'],g.evaluate("document.activeElement.id"))
    for l in LAY: C(g,'#layout-'+l,150);P('all hidden?',l,ST(g)['msg'])
