from lib import *
from ruth import SCALE,AUDIT
import os
pre=sys.argv[2] if len(sys.argv)>2 else 's'
OVER='''()=>{const top=document.querySelector('dialog[open]')||document.querySelector('.app'),o=[],L=[];for(const e of top.querySelectorAll('*')){if(e.closest('.phone,.sr,svg'))continue;if(![...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim()))continue;let op=1;for(let p=e;p;p=p.parentElement){const s=getComputedStyle(p);op*=+s.opacity;if(s.visibility=='hidden'||s.display=='none')op=0}if(!op)continue;const g=document.createRange();g.selectNodeContents(e);const r=g.getBoundingClientRect();const h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);if(!r.width||!h||!(e.contains(h)||h.contains(e)||e.closest('label,button')?.contains(h)))continue;L.push([e.textContent.trim().slice(0,25),r,e])}
for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i][1],b=L[j][1];if(L[i][2].contains(L[j][2])||L[j][2].contains(L[i][2]))continue;const w=Math.min(a.right,b.right)-Math.max(a.left,b.left),h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(w>2&&h>3)o.push('OVERLAP '+L[i][0]+' / '+L[j][0]+' '+(w|0)+'x'+(h|0))}return o}'''
seen={}
for k in (1,1.3,1.6):
  for size in ((375,667),(393,760)):
    for scheme in('light',):
      with phone(linked=True,scheme=scheme,size=size,app=APP,scale=1) as g:
        g.evaluate(SCALE,k); g.evaluate("dispatchEvent(new Event('resize'))")
        def snap(n,w=700):
            g.wait_for_timeout(w); t=f"{int(k*100)}_{size[0]}_{n}"; g.screenshot(path=f'{pre}_{t}.png')
            for x in g.evaluate(AUDIT)+g.evaluate(OVER):
                if x.startswith('doc') and '%dx'%size[0] in x.split(' vp')[0]: continue
                print(t,x)
        D=lambda j:g.evaluate(j)
        snap('lock');D('homescreen.click()');snap('hometip',400);D("document.querySelector('#layout-grid').click()");snap('grid',4000)
        D("document.querySelector('#t-colour').click()");snap('color');D("document.querySelector('#t-time').click()");snap('time');D("document.querySelector('#t-albums').click()");snap('albums')
        D("document.querySelector('.list .cover').click()");snap('edit');D("document.querySelector('.acts button').click()");snap('move');D("document.querySelector('.round').click()")
        D("document.querySelector('#list').scrollTop=1e5");snap('albumsend')
        D('record.click()');snap('vinyl',1500);D("rec.close();document.querySelector('#connect').click()");snap('account')
        D("account.close();expand.click()");snap('full');D('unfull.click()');D('navigator.canShare=undefined;save.click()');snap('saved',2500);D('saved.close()')
        D("S=0") if 0 else None
        D("document.querySelectorAll('.list [data-k^=h]').forEach((_,i)=>document.querySelectorAll('.list li:not(.off) [data-k^=h]')[0]?.click())");snap('msg')
      with phone(linked=False,scheme=scheme,size=size,app=APP,scale=1) as g:
        g.evaluate(SCALE,k); g.evaluate("dispatchEvent(new Event('resize'))");D=lambda j:g.evaluate(j);snap('sample')
        D('save.click()');snap('setup1');D("document.querySelector('#st1 [data-step=\"2\"]').click()");snap('setup2');D("setup.scrollTop=9999");snap('setup2end');D("document.querySelector('#st2 [data-step=\"3\"]').click()");g.wait_for_timeout(300);D("go.click()");snap('setup3')
        D("setup.close();preview.showModal()");snap('preview')
