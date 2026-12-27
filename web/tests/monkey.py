import random,time,sys
from harness import phone
for linked in (True,False):
    with phone(linked=linked,scale=1,init="addEventListener('click',e=>{if(e.target.closest('a'))e.preventDefault()},true)") as g:
        g.set_default_timeout(8000); r=random.Random(5); bad=0; t0=time.time(); slow=[]
        g.context.on('page',lambda p:p.close() if p!=g else None)
        for i in range(260):
            t=time.time()
            try: g.touchscreen.tap(r.randint(2,390),r.randint(2,756))
            except Exception as e: print(i,str(e)[:80])
            if time.time()-t>1.5: slow.append((i,round(time.time()-t,1)))
            if 'me.github' not in g.url: g.goto('https://me.github.io/setlist/'); g.wait_for_timeout(300)
            if i%52==51 and g.locator('#phone').count(): g.wait_for_timeout(1500); bad+=g.evaluate("document.querySelector('#phone').classList.contains('busy')")
            if time.time()-t0>200: print('time cap at',i); break
        print('linked',linked,'errors',g.errors,'stuck',bad,'slow',slow[:8],round(time.time()-t0),'s',flush=True)
