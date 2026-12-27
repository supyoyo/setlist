from lib import *
app=sys.argv[1] if len(sys.argv)>1 else hook(APP,D/'out/hr.html')
def ok(n,c,x=''): print('ok  ' if c else 'FAIL',n,x,flush=True)
O="[...document.querySelectorAll('dialog[open]')].map(d=>d.id).join()"
PIX="()=>{const s=Object.assign(document.createElement('canvas'),{width:60,height:130}),x=s.getContext('2d');x.drawImage(cv,0,0,60,130);return [...x.getImageData(0,0,60,130).data]}"
SKEY="JSON.stringify(S)"
with ph(app=app,init="Math.random=(s=>()=>(s=s*16807%2147483647)/2147483647)(7);") as g:
    t=Touch(g); e=g.evaluate; w=g.wait_for_timeout; n=f=0
    acts={'layout '+l:f"$('layout-{l}').click()" for l in g.E('LAYOUTS.map(l=>l[0])')}
    acts|={'size s':"($('layout-grid').click(),$('size-s').click())",'size x':"$('size-x').click()",'home':"$('homescreen').click()",'lock':"$('clock').click()",'fade':"$('fade').click()",'singles':"$('singles').click()",'by color':"$('arrange-colour').click()",'by plays':"$('arrange-played').click()"}
    acts|={'bg '+b:f"$('bg-{b}').click()" for b in('rich','light','paper','black','white','deep')}
    acts|={'album color':"$('bg-c0')?.click()",'range':"$('range-long_term').click()",'range2':"$('range-short_term').click()",'hide':"(choose(shown.use[1].id),$('edit').querySelectorAll('.acts button')[3].click())",'first':"(choose(shown.use[2].id),$('edit').querySelectorAll('.acts button')[2].click())",'replace':"(choose(shown.use[0].id,'replace'),$('edit').querySelector('.spare button').click())",'swap':"(choose(shown.use[0].id,'move'),$('edit').querySelectorAll('.spare button')[1].click())"}
    acts|={f'surprise {i}':"$('shuffle').click()" for i in range(12)}
    cust="(()=>{const i=$('tint');for(const v of ['#224466','#335577','#8a2be2']){i.value=v;i.dispatchEvent(new Event('input',{bubbles:true}))}i.dispatchEvent(new Event('change',{bubbles:true}))})()"
    acts|={'custom color':cust,'custom color again':cust.replace('8a2be2','e0d020')}
    trail=[(g.E(SKEY),e(PIX))]
    for name,a in acts.items():
        k=g.E(SKEY); p=e(PIX); g.E(a); w(1000 if 'range' in name else 450)
        if g.E(SKEY)==k: print('  no change:',name); continue
        c=[x for x in g.check() if 'NOTE' not in x]; t.on('#undo'); w(1000 if 'range' in name else 450)
        d=max(abs(a-b) for a,b in zip(p,e(PIX))); n+=1; c2=[x for x in g.check() if 'NOTE' not in x]
        if g.E(SKEY)!=k or d>12 or c or c2 or g.errors: f+=1; ok('undo '+name,False,(d,g.E(SKEY)==k,c,c2,g.errors)); g.errors.clear()
        g.E(a); w(1000 if 'range' in name else 450)
    print('undo: tried',n,'failed',f); g.E("$('tint').blur()")
    st=[g.E(SKEY)]; m=g.E('past.length')
    for i in range(m): t.on('#undo'); w(130)
    w(2000); ok(f'undo all the way back ({m} steps)',g.E(SKEY)==trail[0][0] and e('undo.disabled') and max(abs(a-b) for a,b in zip(trail[0][1],e(PIX)))<=12,(g.check()))
    # rotation in each view
    views={'layout':"$('t-layout').click()",'colour':"$('t-colour').click()",'time':"$('t-time').click()",'albums':"$('t-albums').click()",'edit':"choose(shown.use[0].id)",'move':"choose(shown.use[0].id,'move')",'full':"$('expand').click()",'account':"$('connect').click()",'setup':"openSetup()",'saved':"$('save').click()",'vinyl':"$('record').click()"}
    for scr in('clock','homescreen'):
        for v,a in views.items():
            g.E(f"$('{scr}').click()"); g.E(a); w(1500); o=e(O)
            for size in ((760,393),(393,760)):
                g.set_viewport_size({'width':size[0],'height':size[1]}); w(700); c=[x for x in g.check() if 'NOTE' not in x]
                b=e("""()=>{const d=document.querySelector('dialog[open]'),r=[];const vis=(d||document).querySelectorAll('button,.phone');for(const x of vis){const q=x.getBoundingClientRect();if(!q.width||x.closest('.scroll,.list')||x.closest('dialog')!==d&&!d)continue;if(q.left<-1||q.right>innerWidth+1||(!d&&(q.top<-1||q.bottom>innerHeight+1)))r.push([x.id||x.textContent,Math.round(q.left),Math.round(q.top),Math.round(q.right),Math.round(q.bottom)])}return r}""")
                if c or b or e(O)!=o or g.errors: ok(f'rotate {scr} {v} {size}',False,(c,b,e(O),g.errors)); g.screenshot(path=f'out/rot_{scr}_{v}_{size[0]}.png')
                elif size[0]==760 and scr=='homescreen': g.screenshot(path=f'out/rot_{scr}_{v}_{size[0]}.png')
            e("document.querySelectorAll('dialog[open]').forEach(d=>d.close())"); g.E("choose()"); w(600)
    print('rotation done, 44 checks')
    # background / foreground in every view and mid-load
    vis=lambda h:e("h=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>h});document.dispatchEvent(new Event('visibilitychange'))}",h)
    for v,a in views.items():
        g.E(a); w(700); s=g.E('sel&&JSON.stringify(sel)'); o=e(O); y=e('list.scrollTop'); vis(True); w(200); vis(False); w(900); c=[x for x in g.check() if 'NOTE' not in x]
        ok('background '+v,not c and e(O)==o and g.E('sel&&JSON.stringify(sel)')==s and not g.errors,(c,e(O),g.errors)); e("document.querySelectorAll('dialog[open]').forEach(d=>d.close())"); g.E("choose()"); w(600)
    g.E("delete cache.long_term,$('range-long_term').click()"); vis(True); vis(False); w(2000); ok('background mid-load',not g.check(),g.check())
    t.down(196,300); w(400); vis(True); t.ev('touchCancel',[]); vis(False); w(700); ok('background while holding',not g.check(),g.check())
    # memory
    c=g.context.new_cdp_session(g); c.send('Performance.enable'); g.E("$('t-layout').click()")
    def mem():
        for _ in range(3): c.send('HeapProfiler.collectGarbage'); w(150)
        m={x['name']:x['value'] for x in c.send('Performance.getMetrics')['metrics']}; pid=None
        return {k:round(m[k]/1e6,1) if 'Heap' in k else int(m[k]) for k in('JSHeapUsedSize','Nodes','JSEventListeners')}|e('({cv:__leak.cv,to:__leak.to.size,raf:__leak.raf.size,int:__leak.int.size})')
    import subprocess
    print('mem before',mem()); L=g.E('LAYOUTS.map(l=>l[0])')
    for i in range(200):
        g.E(f"$('layout-{L[(i*3+i//11)%11]}').click()"); w(60)
        if i%50==0: g.E(f"$('{'clock' if i%100 else 'homescreen'}').click()")
        if i in(49,99,149): w(1500); print(' after',i+1,mem())
    w(2500); print('mem after 200',mem(),g.check(),g.errors)
