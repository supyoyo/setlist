import sys; sys.path.insert(0,'/home/claude/sleeves/ut'); sys.path.insert(0,'/home/claude/sleeves/ut/access')
from harness import phone
APP=sys.argv[1] if len(sys.argv)>1 else '/home/claude/sleeves/swarm/merge/dist/index.html'
FOC='''()=>{let e=document.activeElement;if(!e||e==document.body)return 'BODY';let o=1;for(let p=e;p;p=p.parentElement)o*=+getComputedStyle(p).opacity;const t=e.closest('label')||e,r=t.getBoundingClientRect(),x=Math.max(0,Math.min(innerWidth-1,r.x+r.width/2)),y=Math.max(0,Math.min(innerHeight-1,r.y+r.height/2)),h=document.elementFromPoint(x,y);
return (e.id||e.dataset.k||e.tagName)+' | '+(e.getAttribute('aria-label')||e.textContent.trim()||e.closest('label')?.textContent||'').slice(0,60)+' | op='+o.toFixed(2)+' '+(r.width|0)+'x'+(r.height|0)+(h&&(t.contains(h)||h.contains(t)&&h.contains(e)&&!(h.closest('dialog')&&!h.closest('button')))?'':' COVERED by '+(h?.id||h?.className||h?.tagName))}'''
def tree(g):
    c=g.context.new_cdp_session(g); out=[]
    for n in c.send('Accessibility.getFullAXTree')['nodes']:
        r=n.get('role',{}).get('value')
        if n.get('ignored') or r in('InlineTextBox','StaticText','generic','none','RootWebArea','ListMarker','paragraph'): continue
        st={p['name']:p['value'].get('value') for p in n.get('properties',[]) if p['name'] in('checked','selected','disabled','modal','expanded','focused','invalid')}
        out.append((r,n.get('name',{}).get('value','')[:150],st))
    return out
def walk(g,n,back=False):
    o=[]
    for _ in range(n):
        g.keyboard.press('Shift+Tab' if back else 'Tab'); g.wait_for_timeout(40); f=g.evaluate(FOC); o.append(f)
    return o
LIVE='''window.__say=[];addEventListener('DOMContentLoaded',()=>new MutationObserver(m=>{for(const x of m){const e=(x.target.nodeType==3?x.target.parentElement:x.target).closest('[aria-live],[role=status],[role=alert]');if(e&&!e.hidden&&e.textContent.trim())__say.push((e.id||e.className)+': '+e.textContent.trim())}}).observe(document.documentElement,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['hidden']}))'''
def said(g):
    s=g.evaluate('__say.splice(0)'); return [x for i,x in enumerate(s) if i==0 or x!=s[i-1]]
