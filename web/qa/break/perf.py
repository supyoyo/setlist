from lib import *
app=sys.argv[1] if len(sys.argv)>1 else hook(APP,D/'out/hp.html')
JS="""async([l,clk,arr,reps])=>{const E=__e,out=[];for(let i=0;i<reps;i++){E(`(S.layout='${l==='ranked'?'grid':'ranked'}',S.clock=${clk},S.arrange='${arr}',byColour.saved?.clear(),sync(),draw())`);await new Promise(r=>setTimeout(r,900));
 E("byColour.saved?.clear()"); if(document.querySelector('#layout-'+l).checked) E(`S.layout='x'`);
 const t0=performance.now();document.querySelector('#layout-'+l).click();const t1=performance.now();await new Promise(r=>requestAnimationFrame(()=>{const c=new MessageChannel();c.port1.onmessage=r;c.port2.postMessage(0)}));const t2=performance.now();out.push([t1-t0,t2-t0])}
 return out}"""
with ph(app=app,scale=3) as g:
    c=g.context.new_cdp_session(g); c.send('Emulation.setCPUThrottlingRate',{'rate':4})
    print(g.E('[W,H]'),'load',open('/proc/loadavg').read().split()[:2])
    for arr in ('played','colour'):
        for clk in ('true','false'):
            row=[]
            for l in g.E('LAYOUTS.map(l=>l[0])'):
                r=g.evaluate(JS,[l,clk,arr,3]); row.append(f"{l} {min(x[0] for x in r):.0f}/{min(x[1] for x in r):.0f}")
            print(arr,'lock' if clk=='true' else 'home','(handler/with next frame, best of 3, ms):',', '.join(row),flush=True)
    # breakdown
    print(g.E("""(()=>{const o={},T=(n,f)=>{const t=performance.now();f();o[n]=Math.round(performance.now()-t)};S.layout='wall';S.size='s';S.clock=true;S.arrange='colour';
     draw();byColour.saved.clear();let look;T('compose colour',()=>look=compose(W,H,S));T('crossfade',crossfade);T('paint',()=>paint(cx,W,H,look,S));T('getImageData',()=>cx.getImageData(W*.2|0,H*.1|0,W*.6|0,H*.12|0));T('labels',labels);T('accents',()=>accents(usable()));T('swatches',()=>drawSwatches(grounds(toneOf(look.lead))));T('sizes',drawSizes);
     T('thumbs warm',()=>document.querySelectorAll('#lay canvas').forEach(c=>{const o={...S,layout:c.dataset.v};paint(c.getContext('2d'),c.width,c.height,compose(c.width,c.height,o),o,true)}));byColour.saved.clear();
     T('thumbs cold',()=>document.querySelectorAll('#lay canvas').forEach(c=>{const o={...S,layout:c.dataset.v};paint(c.getContext('2d'),c.width,c.height,compose(c.width,c.height,o),o,true)}));
     T('fill only',()=>paintGround(cx,W,H,ground(S,toneOf(look.lead)),S,look));return o})()"""))
