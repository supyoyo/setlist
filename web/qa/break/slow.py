# covers arrive over one shared line of a given speed (like a weak phone signal)
from lib import *
import heapq
app=sys.argv[1] if len(sys.argv)>1 else hook(APP,D/'out/hsl.html')
SZ=[f.stat().st_size for f in pathlib.Path('/home/claude/sleeves/ut/art').glob('*.jpg')]; print('mean cover KB',sum(SZ)/len(SZ)/1024)
for kb in (100,250,500):   # KB per second
    with ph(app=app,init="""
      const D=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');const act=new Set();const RATE=%d,KB=100;window.__log=[];let lastT=performance.now();
      setInterval(()=>{const n=performance.now(),dt=(n-lastT)/1000;lastT=n;if(!act.size)return;const share=RATE*dt/act.size;for(const a of [...act]){a.left-=share;if(a.left<=0){act.delete(a);__log.push(Math.round(n));D.set.call(a.im,a.u)}}},50);
      Object.defineProperty(HTMLImageElement.prototype,'src',{configurable:true,get(){return D.get.call(this)},set(u){for(const a of act)if(a.im===this)act.delete(a);if(/scdn/.test(u))act.add({im:this,u,left:KB});else D.set.call(this,u)}});
    """%kb) as g:
        t0=time.time(); done=None
        while time.time()-t0<60:
            g.wait_for_timeout(500)
            if not g.evaluate("phone.classList.contains('busy')"): done=time.time()-t0+1.8; break
        print(kb,'KB/s: finished after',done and round(done,1),'s; covers shown',g.E('usable().length'),'of',g.E('source.length'),'| message:',g.evaluate("msg.hidden?'':msgt.textContent"),flush=True)
        if kb==100: g.screenshot(path='out/slow.png')
