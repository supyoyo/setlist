# main-thread CPU time (not affected by other programs on this machine), times 4
from lib import *
JS="""async([l,clk,arr,phase])=>{const E=__e;if(phase==0){E(`(S.layout='${l==='ranked'?'grid':'ranked'}',S.clock=${clk},S.arrange='${arr}',S.size='m',sync(),draw())`);await new Promise(r=>setTimeout(r,1100));E("byColour.saved?.clear()");return}
 const raf=window.requestAnimationFrame; document.querySelector('#layout-'+l).click(); if(phase==2) await new Promise(r=>raf(()=>{const c=new MessageChannel();c.port1.onmessage=r;c.port2.postMessage(0)}))}"""
for name,src in (('NOW',APP),('FIXED','out/fixed.html')):
    with ph(app=hook(src,D/f'out/hp_{name}.html'),scale=3) as g:
        c=g.context.new_cdp_session(g); c.send('Performance.enable',{'timeDomain':'threadTicks'})
        T=lambda:{m['name']:m['value'] for m in c.send('Performance.getMetrics')['metrics']}['TaskDuration']
        for arr in('played','colour'):
            for clk in('true','false'):
                row=[]
                for l in g.E('LAYOUTS.map(l=>l[0])'):
                    best=1e9
                    for _ in range(3):
                        g.evaluate(JS,[l,clk,arr,0]); a=T(); g.evaluate(JS,[l,clk,arr,2]); best=min(best,(T()-a)*4000)
                    row.append((l,round(best)))
                print(name,arr,'lock' if clk=='true' else 'home',' '.join(f'{l} {v}' for l,v in row),'| over 300:',[l for l,v in row if v>300],flush=True)
