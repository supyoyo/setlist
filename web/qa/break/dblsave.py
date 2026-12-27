from lib import *
app=sys.argv[1] if len(sys.argv)>1 else hook(APP,D/'out/hds.html')
with ph(app=app,scale=3,init="addEventListener('click',e=>(window.__c??=[]).push([e.target.id||e.target.tagName,Math.round(performance.now()),Math.round(e.timeStamp),document.querySelector('dialog[open]')?.id]),true);") as g:
    t=Touch(g); c=g.context.new_cdp_session(g); res={}
    for rate in (1,4):
        c.send('Emulation.setCPUThrottlingRate',{'rate':rate}); bad=0;n=0
        for l in ('ranked','grid','poster','solo','wall'):
            for gap in (90,180):
                g.E(f"$('layout-{l}').click()"); g.wait_for_timeout(2500); g.evaluate("window.__c=[]"); x,y=t.mid('#save'); dbl2(g,x,y,gap); g.wait_for_timeout(2500)
                o=g.evaluate("document.querySelector('dialog[open]')?.id"); n+=1
                if o!='saved': bad+=1; print(rate,l,gap,o,g.evaluate('[__c,__share.calls]'))
                g.evaluate("saved.open&&saved.close()"); g.wait_for_timeout(700)
        print('rate',rate,'sheet lost',bad,'of',n)
