"""Every tab, sheet, edit state and the Vinyl view. python tour.py w h light|dark [app]"""
import sys; from common import *
from PIL import Image
w,h,sch=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; src=sys.argv[4] if len(sys.argv)>4 else APP; tag=f'{w}_{sch}'+('_x' if len(sys.argv)>4 else '')
app=hooked(src,f'tour_{tag}.html'); shots=[]
with dev(w,h,2,scheme=sch,app=app) as g:
    def snap(n,t=700): g.wait_for_timeout(t); p=V/f'out/app_{tag}_{n}.png'; g.screenshot(path=str(p)); shots.append((n,p))
    def over():
        r=g.evaluate('''()=>[...document.querySelectorAll('button,label,h1,h2,p,strong,small,a')].filter(e=>e.checkVisibility()&&e.getClientRects().length&&!e.closest('.scroll,.list,.sr,.home,.lock,ol')).filter(e=>{const r=e.getBoundingClientRect();return r.width>1&&(r.right>innerWidth+1||r.left<-1||e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).textOverflow!='ellipsis'&&getComputedStyle(e).display!='inline')}).map(e=>(e.id||e.className)+':'+e.textContent.slice(0,40))''')
        if r: print(tag,shots[-1][0],r)
    ck=lambda s:g.locator(s).dispatch_event('click')
    snap('layout_lock',500); over()
    ck('#homescreen'); snap('layout_home',4200); over()
    g.click('#t-colour'); snap('color'); over()
    g.click('#t-time'); snap('time'); over()
    ck('#clock'); g.click('#t-albums'); snap('albums'); over()
    g.click('#list .cover >> nth=0',delay=20) if g.wait_for_timeout(600) is None else 0; snap('edit'); over()
    g.click('.acts button >> nth=0'); snap('edit_move'); over(); g.click('.who .round')
    g.click('#t-layout'); ck('#layout-spotlight'); g.wait_for_timeout(500); g.click('#t-albums'); g.wait_for_timeout(700); g.click('#list .cover >> nth=1'); g.wait_for_timeout(600); g.click('.acts button >> nth=1'); snap('edit_replace'); over(); g.click('.who .round')
    g.click('#t-layout'); g.wait_for_timeout(300)
    g.click('#connect'); snap('account'); over(); g.click('#account .save') 
    for i in (1,2,3): g.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())"); g.evaluate(f"localStorage['sleeves.step']='{i}'"); g.evaluate("i=>{document.getElementById('setup').showModal();[1,2,3].forEach(k=>document.getElementById('st'+k).hidden=k!==i);document.getElementById('setuph').textContent=['','Connect your Spotify','Step 1 of 2: tell Spotify about Setlist','Step 2 of 2: paste your Client ID'][i];if(!document.getElementById('ruri').textContent)document.getElementById('ruri').textContent='https://me.github.io/setlist/'}",i); snap(f'setup{i}'); over()
    g.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close());document.getElementById('preview').showModal()"); snap('preview'); over()
    g.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
    g.evaluate("Object.defineProperty(navigator,'canShare',{value:()=>false})"); g.click('#save'); snap('saved',1500); over(); g.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
    g.click('#expand'); snap('full'); g.evaluate("document.getElementById('full').close()")
    ck('#homescreen'); g.wait_for_timeout(300); g.click('#expand'); snap('full_home'); g.evaluate("document.getElementById('full').close()"); ck('#clock')
    g.click('#record'); snap('vinyl',2200); over(); g.click('#rnext'); snap('vinyl_change',430); snap('vinyl_next',1800); over(); g.click('#rclose')
    print(tag,'errors',g.errors)
k=max(1,min(7,2400//(w//2+8))) if w<900 else 3; z=min(1,2350/(k*(w+8)))
W,H=round(w*z),round(h*z); import math
for part in range(0,len(shots),2*k):
    s=shots[part:part+2*k]; o=Image.new('RGB',(k*(W+8),2*(H+8)),'#c33')
    for i,(n,p) in enumerate(s): o.paste(Image.open(p).convert('RGB').resize((W,H),1),(i%k*(W+8)+4,i//k*(H+8)+4))
    o.save(V/f'out/tour_{tag}_{part//(2*k)}.png'); print(o.size)
print([n for n,_ in shots])
