from lib import *
import collections
kind=sys.argv[1]; seed=int(sys.argv[2]); N=int(sys.argv[3])
rng=random.Random(f'{kind}{seed}')
VIS="""()=>[...document.querySelectorAll('button,input:not([type=file]),a,[role=tab]')].filter(e=>{const b=e.getBoundingClientRect();if(!b.width||e.disabled)return 0;const x=b.x+b.width/2,y=b.y+b.height/2;if(x<0||y<0||x>innerWidth||y>innerHeight)return 0;const t=document.elementFromPoint(x,y);return t&&(e===t||e.contains(t)||t.contains(e))}).map(e=>{const b=e.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2,e.id||e.getAttribute('aria-label')||e.textContent.slice(0,20)]})"""
found=collections.Counter(); taps=0; seen=collections.Counter(); batches=0
size=rng.choice([(393,760),(375,667),(430,860)])
with ph(linked=kind in('in','inhome'),app=hook(APP,D/f'out/h_{kind}{seed}.html'),size=size) as g:
    t=Touch(g)
    if kind=='own': g.set_input_files('#pick',photos(rng.choice([1,3,12,30]))); g.wait_for_timeout(2500)
    if kind in('inhome','outhome'): t.on('#homescreen'); g.wait_for_timeout(500)
    while taps<N:
        log=[]
        for _ in range(rng.randint(8,20)):
            r=rng.random()
            if r<.68:
                v=g.evaluate(VIS)
                if not v: log.append('none'); continue
                x,y,name=rng.choice(v)
                if name in('logout','Remove my covers','tint') and rng.random()<.8: continue
                seen[name[:20]]+=1
                if rng.random()<.25: t.dbl(x,y,rng.choice([30,90,160,260])); taps+=2; log.append('dbl '+name)
                else: t.tap(x,y); taps+=1; log.append(name)
            elif r<.86: x,y=rng.uniform(5,size[0]-5),rng.uniform(5,size[1]-5); t.tap(x,y); taps+=1; log.append(f'pt {x:.0f},{y:.0f}')
            elif r<.95: x=rng.uniform(80,300); y=rng.uniform(120,380); dx=rng.choice([-90,90,20]); t.swipe(x,y,x+dx,y+rng.uniform(-15,15)); taps+=1; log.append('swipe')
            else: x,y=rng.uniform(120,270),rng.uniform(120,380); t.tap(x,y,ms=rng.choice([200,320,500])); taps+=1; log.append('hold')
            g.wait_for_timeout(rng.choice([0,0,40,120,300]))
        g.wait_for_timeout(1300); batches+=1
        c=g.check()
        if any(re.search('busy|Getting|pointer|dim|ghost|stale|Hold|Saving',x) for x in c): g.wait_for_timeout(4000); c=g.check()
        if g.errors: c+=['PAGEERR '+e for e in g.errors]; g.errors.clear()
        for x in c:
            k=re.sub(r'\d+','#',x); found[k]+=1
            if found[k]<=2 and not x.startswith('NOTE'): print(kind,seed,taps,x,'<-',log[-20:],flush=True); g.screenshot(path=f'out/m_{kind}{seed}_{taps}.png')
        if '/setlist/' not in g.url: print('LEFT',g.url); break
        # do not stay in an unconnected or all-hidden state for ever
        if rng.random()<.12: g.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())"); g.E("S.hidden=[],change()")
print('DONE',kind,seed,'taps',taps,'batches',batches,dict(found)); print(' controls',len(seen),seen.most_common(60))
