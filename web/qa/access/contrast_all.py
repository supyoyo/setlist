from lib import *
import io,json
from PIL import Image
import numpy as np
COL='''()=>{const top=document.querySelector('dialog[open]')||document.querySelector('.app'),o=[];const cv=document.createElement('canvas').getContext('2d',{willReadFrequently:true});const rgb=v=>{cv.clearRect(0,0,1,1);cv.fillStyle=v;cv.fillRect(0,0,1,1);return [...cv.getImageData(0,0,1,1).data]};
for(const e of top.querySelectorAll('*')){const svg=e.tagName=='svg'&&!e.closest('.home');const txt=[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim());if(!svg&&!txt||e.closest('.sr,canvas')||svg&&e.closest('#arm'))continue;let op=1;for(let p=e;p;p=p.parentElement){const s=getComputedStyle(p);op*=+s.opacity;if(s.visibility=='hidden'||s.display=='none')op=0}if(op<.05)continue;
let r;if(svg)r=e.getBoundingClientRect();else{const g=document.createRange();g.selectNode([...e.childNodes].find(n=>n.nodeType==3&&n.textContent.trim()));r=g.getBoundingClientRect()}
if(!r.width)continue;const cx=r.x+r.width/2,cy=r.y+r.height/2;if(cx<0||cy<0||cx>innerWidth||cy>innerHeight)continue;
const h=document.elementFromPoint(cx,cy);const deco=e.closest('.phone');if(!deco&&h&&!(h.contains(e)||e.contains(h)||e.closest('label,button')?.contains(h)))continue;
const s=getComputedStyle(e),c=rgb(s.color);o.push({n:(e.id||e.closest('[id]')?.id||'')+':'+(svg?'icon ':'')+(e.textContent.trim().slice(0,24)||e.closest('button,label')?.id||''),c,op:op*c[3]/255,r:[r.x,r.y,r.right,r.bottom],size:+s.fontSize.slice(0,-2),svg,dis:!!e.closest(':disabled,.off')||!!e.closest('label')?.querySelector(':disabled')})}return o}'''
HIDE='*{-webkit-text-fill-color:transparent!important;transition:none!important;text-decoration:none!important}svg:not(.home svg){visibility:hidden!important}'
def lum(a):
    a=np.asarray(a,float)/255; f=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); return f@np.array([.2126,.7152,.0722])
def audit(g,tag,res):
    items=g.evaluate(COL); s=g.add_style_tag(content=HIDE); im=np.asarray(Image.open(io.BytesIO(g.screenshot(animations='allow'))).convert('RGB')); s.evaluate('e=>e.remove()')
    for i in items:
        x0,y0,x1,y1=[max(0,int(v)) for v in i['r']]; p=im[y0:y1+1,x0:x1+1].reshape(-1,3)
        if not len(p): continue
        bg=p.astype(float); fg=np.array(i['c'][:3])*i['op']+bg*(1-i['op']); a,b=lum(fg),lum(bg); c=np.percentile((np.maximum(a,b)+.05)/(np.minimum(a,b)+.05),5)
        k=tag+' '+i['n']; need=3 if i['svg'] or i['size']>=24 else 4.5
        res.append((c/need,round(float(c),2),need,k,i['dis']))
if __name__=='__main__':
    meta=json.load(open('/home/claude/sleeves/ut/art/meta.json')); res=[]
    for scheme in('light','dark'):
        with phone(linked=True,scheme=scheme,app=APP,scale=1) as g:
            hues=g.evaluate("0"); 
            for k in range(0,36,3):
                a=meta[k]; 
                g.evaluate("a=>{const s=JSON.parse(localStorage['sleeves.settings']||'{}');s.range='medium_term';s.singles=true;s.clock=true;s.layout='ranked';s.order={medium_term:[a]};s.hidden=[];localStorage['sleeves.settings']=JSON.stringify(s);localStorage['sleeves.tab']='\"layout\"'}",(a['name'].lower()+'|r'+a['id']))
                g.reload(); g.wait_for_timeout(1300); hc=g.evaluate("document.documentElement.style.cssText"); print(scheme,k,a['name'],hc)
                t=f'{scheme}/{k}'
                g.wait_for_timeout(900);audit(g,t+' lock',res); g.click('#t-colour'); audit(g,t+' color',res); g.click('#t-time');audit(g,t+' time',res); g.click('#t-albums');g.wait_for_timeout(600);g.evaluate("document.querySelector('.list [data-k^=h]').click()");g.wait_for_timeout(300);audit(g,t+' albums',res);g.evaluate("document.querySelector('.list .cover:enabled').click()");g.wait_for_timeout(600);audit(g,t+' edit',res);g.evaluate("document.querySelector('.round[aria-label=Done]').click()")
                g.evaluate("homescreen.click()");g.wait_for_timeout(500);audit(g,t+' home',res);g.evaluate("clock.click()")
                g.evaluate("record.click()");g.wait_for_timeout(700);audit(g,t+' vinyl',res); g.evaluate("rec.close();document.querySelector('#connect').click()");g.wait_for_timeout(700);audit(g,t+' account',res);g.evaluate("account.close();document.querySelector('#undo').click()")
            print(g.errors)
        with phone(linked=False,scheme=scheme,app=APP,scale=1) as g:
            g.emulate_media(reduced_motion='reduce'); 
            for st in(1,2,3):
                g.evaluate("localStorage['sleeves.step']=%d;setup.close();save.click()"%st);g.wait_for_timeout(700);audit(g,scheme+f' setup{st}',res)
            g.evaluate("setup.close();record.click()")
            for i in range(36): g.wait_for_timeout(120); audit(g,f'{scheme} VR{i}',res); g.keyboard.press('ArrowRight')
    print(len(res),'checks')
    bad={}
    for s,c,n,k,d in sorted(res):
        if s<1:
            key=(k.split('/')[0]+' '+k.split(' ',1)[1] if '/' in k.split(' ')[0] else k)+(' DIS' if d else ''); b=bad.setdefault(key,[c,n,0]); b[2]+=1
    for k,v in bad.items(): print(v,k)
    print('lowest ok',[(x[1],x[3]) for x in sorted(res) if x[0]>=1 ][:15])
