import sys,re,contextlib,pathlib,json,time,random
sys.path.insert(0,'/home/claude/sleeves/ut')
import harness as h
D=pathlib.Path(__file__).parent
APP='/home/claude/sleeves/swarm/merge/dist/index.html'
def hook(src,dst):
    t=pathlib.Path(src).read_text(); k="loadOwn().then(finishSignIn)"; assert t.count(k)==1
    pathlib.Path(dst).write_text(t.replace(k,"window.__e=__s=>eval(__s);\n"+k)); return str(dst)
INIT=r"""
(()=>{ window.__leak={int:new Set(),to:new Set(),raf:new Set(),lis:0,wake:new Set(),wakeReq:0,cv:0};
const L=window.__leak,si=setInterval,ci=clearInterval,st=setTimeout,ct=clearTimeout,ra=requestAnimationFrame,ca=cancelAnimationFrame;
window.setInterval=(...a)=>{const i=si(...a);L.int.add(i);return i};window.clearInterval=i=>{L.int.delete(i);ci(i)};
window.setTimeout=(f,ms,...a)=>{const i=st((...b)=>{L.to.delete(i);f(...b)},ms,...a);L.to.add(i);return i};window.clearTimeout=i=>{L.to.delete(i);ct(i)};
window.requestAnimationFrame=f=>{const i=ra(t=>{L.raf.delete(i);f(t)});L.raf.add(i);return i};window.cancelAnimationFrame=i=>{L.raf.delete(i);ca(i)};
const ael=EventTarget.prototype.addEventListener,rel=EventTarget.prototype.removeEventListener;
EventTarget.prototype.addEventListener=function(...a){L.lis++;return ael.apply(this,a)};EventTarget.prototype.removeEventListener=function(...a){L.lis--;return rel.apply(this,a)};
const ce=document.createElement.bind(document);document.createElement=(...a)=>{if(a[0]=='canvas')L.cv++;return ce(...a)};
window.__wakeDelay=0;
Object.defineProperty(navigator,'wakeLock',{configurable:true,value:{request:async()=>{L.wakeReq++;if(window.__wakeDelay)await new Promise(r=>st(r,window.__wakeDelay));const l={release:async()=>{L.wake.delete(l)}};L.wake.add(l);return l}}});
window.__share={mode:'ok',calls:0,files:[]};
navigator.canShare=()=>true;
navigator.share=async d=>{const s=window.__share;s.calls++;s.files.push(d.files[0]);if(s.wait)await new Promise(r=>st(r,s.wait));if(s.during)s.during();if(s.mode=='cancel')throw new DOMException('x','AbortError');if(s.mode=='fail')throw new DOMException('x','NotAllowedError')};
window.addEventListener('unhandledrejection',e=>{(window.__rej??=[]).push(String(e.reason?.stack||e.reason))});
})();
"""
STATE=r"""()=>{ const $=i=>document.getElementById(i), E=window.__e, out=[];
 const S=E('S'), p=$('phone');
 if(p.classList.contains('busy')) out.push('busy stuck'); if(p.classList.contains('wait')) out.push('wait stuck'); if(p.classList.contains('peek')) out.push('peek stuck');
 if(+getComputedStyle($('cv')).opacity<.99) out.push('dim '+getComputedStyle($('cv')).opacity); if(+getComputedStyle($('ghost')).opacity>.01) out.push('ghost visible');
 const W=E('W'),H=E('H'), n=E('usable().length');
 // stale: paint again from settings, compare
 const c=E("(()=>{const c=document.createElement('canvas');c.width=W;c.height=H;paint(c.getContext('2d'),W,H,compose(W,H,S),S);return c})()");
 const g=c=>{const s=Object.assign(document.createElement('canvas'),{width:60,height:130}),x=s.getContext('2d',{willReadFrequently:true});x.drawImage(c,0,0,60,130);return x.getImageData(0,0,60,130).data};
 const a=g(c),b=g($('cv'));let m=0,lo=255,hi=0;for(let i=0;i<a.length;i++){if(i%4==3)continue;m=Math.max(m,Math.abs(a[i]-b[i]));lo=Math.min(lo,b[i]);hi=Math.max(hi,b[i])} if(m>12) out.push('stale preview diff '+m);
 if(n&&hi-lo<8) out.push('blank '+lo+'-'+hi);
 const ck=n=>document.querySelector(`input[name=${n}]:checked`)?.value;
 for(const k of ['layout','range','arrange']) if(ck(k)!==S[k]) out.push(k+' radio '+ck(k)+' vs '+S[k]);
 if(ck('screen')!==(S.clock?'lock':'home')) out.push('screen radio'); if(p.classList.contains('ishome')===!!S.clock) out.push('ishome wrong');
 for(const k of ['singles','fade']) if($(k).checked!==!!S[k]) out.push(k+' switch');
 if(S.bg!=='own'&&ck('bg')!==S.bg) out.push('bg '+ck('bg')+' vs '+S.bg); if(S.bg==='own'&&ck('bg')!==S.tint.toLowerCase()&&!document.querySelector('.any.on')) out.push('tint unselected '+S.tint);
 if(!$('sizerow').hidden){const s=ck('size'),now=E('sizeFor(S.layout,S.size)');if(s!==now&&!(s&&0))out.push('size '+s+' vs '+now)}
 const o=[...document.querySelectorAll('dialog[open]')].map(d=>d.id); if(o.length>1) out.push('stacked '+o);
 const par=p.parentElement.id; if(par!==(o.includes('full')?'full':'phonebox')) out.push('phone in '+par);
 if($('undo').disabled!==!E('past').length) out.push('undo state');
 if(document.documentElement.scrollLeft||document.body.scrollLeft||scrollX||scrollY) out.push('page scrolled');
 for(const d of document.querySelectorAll('dialog')) if(d.style.transform) out.push('sheet offset '+d.id);
 const tk=!!E("store.get('token')"); if(tk&&$('save').disabled!==(E('shown').use.length===0)) out.push('save disabled '+$('save').disabled+' n='+E('shown').use.length);
 if(/Saving/.test($('save').textContent+$('connect').textContent)) out.push('Saving label stuck');
 const ed=$('edit'); if(ed.hidden!==!E('sel')) out.push('edit/sel mismatch');
 if(E('sel')){const u=E('shown.use.findIndex(x=>x.id===sel.id)');if($('ring').hidden!==(u<0))out.push('ring mismatch')} else if(!$('ring').hidden) out.push('ring stuck');
 if(!n&&$('msg').hidden) out.push('no albums, no message');
 if(n&&!$('msg').hidden) out.push('NOTE msg: '+$('msgt').textContent);
 if(ed.style.pointerEvents||$('list').style.pointerEvents) out.push('NOTE pointer-events');
 const cap=$('cap').textContent; if(!cap) out.push('empty cap'); if(/Hold the phone|Getting|Adding/.test(cap)) out.push('NOTE cap '+cap);
 if(window.__rej?.length) out.push('rejection '+window.__rej.splice(0).join('|').slice(0,300));
 return out}"""
@contextlib.contextmanager
def ph(app=None,linked=True,init='',nav=True,route=None,size=(393,760),scale=2,**k):
    app=app or hook(APP,D/'out/hooked.html')
    with h.phone(linked=linked,app=app,init=INIT+init,size=size,scale=scale,**k) as g:
        c=g.context
        if nav:
            def r(ro):
                q=ro.request
                if q.is_navigation_request() and not q.url.startswith(h.HOME): return ro.fulfill(status=204)
                return ro.fallback()
            c.route('**/*',r)
        if route: c.route('**/*',route)
        c.on('page',lambda p:p.close() if p!=g else None)
        g.E=lambda s:g.evaluate('s=>window.__e(s)',s)
        g.check=lambda:g.evaluate(STATE)
        yield g
class Touch:
    def __init__(s,g): s.g=g; s.c=g.context.new_cdp_session(g)
    def ev(s,t,pts): s.c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
    def down(s,x,y): s.ev('touchStart',[(x,y)])
    def move(s,x,y): s.ev('touchMove',[(x,y)])
    def up(s): s.ev('touchEnd',[])
    def tap(s,x,y,ms=0):
        s.down(x,y); ms and s.g.wait_for_timeout(ms); s.up()
    def dbl(s,x,y,gap=80): s.tap(x,y); s.g.wait_for_timeout(gap); s.tap(x,y)
    def swipe(s,x,y,x2,y2,n=5,ms=10):
        s.down(x,y)
        for i in range(1,n+1): s.move(x+(x2-x)*i/n,y+(y2-y)*i/n); s.g.wait_for_timeout(ms)
        s.up()
    def mid(s,sel):
        return s.g.evaluate("""q=>{const e=typeof q==='string'?document.querySelector(q):q;if(!e)return null;const b=e.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]}""",sel)
    def on(s,sel,**k): s.tap(*s.mid(sel),**k)
SQUARES=None
def photos(n):
    from PIL import Image
    fs=[]
    for i in range(n):
        f=D/f'out/ph{i}.jpg'
        if not f.exists(): Image.new('RGB',(400+i*7,500),((i*53)%256,(i*97)%256,(i*151)%256)).save(f)
        fs.append(str(f))
    return fs
def dbl2(g,x,y,gap=90):
    """two real-time taps, not waiting for the page to handle the first"""
    if not hasattr(g,'_c'): g._c=g.context.new_cdp_session(g)
    def f(t,p): return g._loop.create_task(g._c._impl_obj.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':p}))
    T=[]
    for i in range(2):
        T.append(f('touchStart',[{'x':x,'y':y}])); g.wait_for_timeout(15); T.append(f('touchEnd',[]))
        if not i: g.wait_for_timeout(gap)
