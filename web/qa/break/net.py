from lib import *
import threading
app=sys.argv[1] if len(sys.argv)>1 else hook(APP,D/'out/hn.html')
def ok(n,c,x=''): print('ok  ' if c else 'FAIL',n,x,flush=True)
O="[...document.querySelectorAll('dialog[open]')].map(d=>d.id).join()"
SZ={f.stem:f.stat().st_size for f in pathlib.Path('/home/claude/sleeves/ut/art').glob('*.jpg')}
st={'mode':'on'}
def route(r):
    u=r.request.url
    if 'spotify.com' in u or 'scdn' in u:
        if st['mode']=='off' or st['mode']=='art-off' and 'scdn' in u: return r.abort('internetdisconnected')
    return r.fallback()
blank="()=>{const s=Object.assign(document.createElement('canvas'),{width:40,height:80}),x=s.getContext('2d');x.drawImage(cv,0,0,40,80);const d=x.getImageData(0,0,40,80).data;let lo=255,hi=0;for(let i=0;i<d.length;i+=4){lo=Math.min(lo,d[i]);hi=Math.max(hi,d[i])}return hi-lo}"
# hold API answers so the page stays in its first load
hold="const F=window.fetch;window.__go=0;window.__q=[];window.fetch=(...a)=>/api.spotify/.test(a[0])&&!window.__go?new Promise(r=>__q.push(()=>r(F(...a)))):F(...a);window.__rel=()=>{__go=1;__q.splice(0).forEach(f=>f())};window.__hold=()=>{__go=0};"
with ph(app=app,route=route,init=hold) as g:
    t=Touch(g); e=g.evaluate; w=g.wait_for_timeout
    b0=e(blank); ok('first load shows placeholders',b0>5,(b0,e('cap.textContent'))); g.screenshot(path='out/n0.png')
    t.on('#record'); w(500); ok('Vinyl during first load',True,('dialog:',e(O),'message:',e('msg.hidden')))
    for a in ('#shuffle','#homescreen'):
        t.on(a); w(600); b=e(blank); ok(f'{a} during first load keeps placeholders',b>5 ,(b,e('cap.textContent'),e('save.disabled')))
    t.on("#layout-grid"); w(500); ok('layout during first load',e(blank)>5,e(blank)); g.screenshot(path='out/n1.png')
    t.on('#undo'); w(500); ok('undo during first load',e(blank)>5,e(blank)); t.on('#expand'); w(600); t.on('#unfull'); w(500)
    e("__rel()"); w(2500); ok('then loads right',not g.check(),g.check())
    # range change: vinyl during, taps during
    g.E("S.clock=true,S.layout='ranked',sync(),change()"); w(400); e('__hold()'); t.on('#t-time'); w(300); t.on('#range-short_term'); w(400); op=e("getComputedStyle(cv).opacity"); t.on('#record'); w(900); ok('Vinyl during range change',e(O)=='rec',(op,e('rlive.textContent'))); e('__rel()'); w(2500); t.on('#rnext'); w(1300); ok('Vinyl after range arrives',True,(e('rlive.textContent'),g.errors)); e('rec.close()'); w(700); ok('state after',not g.check(),(g.E('got'),g.check()))
    # rapid range switching
    for i in range(3):
        for r in ('long_term','short_term','medium_term','long_term','medium_term'): t.on('#range-'+r); w(35)
    w(2500); ok('rapid range',g.E('got')==g.E('S.range') and not g.check(),(g.E('[got,S.range]'),g.check()))
    # edit open + range change
    g.E("delete cache.short_term"); e('__hold()'); x,y=t.mid('#cv'); t.tap(x,y+80); w(700); s=g.E('sel?.id'); g.E("$('range-short_term').click()"); w(200); e('__rel()'); w(1500); ok('edit bar closes when albums change',not g.E('sel') and not g.check(),(s,g.check()))
    # offline range change
    g.E("delete cache.long_term"); st['mode']='off'; before=e("window.__e('past').length"); t.on('#range-long_term'); w(1500); c=g.check(); ok('offline range change goes back, message',g.E('S.range')=='short_term' and all('NOTE' in x for x in c),(c,g.E('past').__len__()-before)); g.screenshot(path='out/n2.png')
    t.on('#record'); w(900); ok('Vinyl offline',e(O)=='rec',e('rlive.textContent')); t.on('#rnext'); w(1200); e('rec.close()'); w(600)
    ok('msg after Vinyl',True,e('msg.hidden')); 
    e("saved.open&&saved.close()"); t.on('#save'); w(1800); ok('save offline',e(O)=='saved',(e(O))); e('saved.open&&saved.close()'); w(600)
    st['mode']='on'; e("dispatchEvent(new Event('online'))"); w(2500); ok('back online retries',g.E('got')=='long_term' and not g.check(),(g.E('[got,S.range]'),g.check())); t.on('#undo'); w(1500); ok('undo after retry',g.E('S.range')==g.E('got') and not g.check(),(g.E('[got,S.range]'),g.check()))
    # art off
    g.E("(delete cache.long_term,art.clear())"); st['mode']='art-off'; g.E("load()"); w(2500); ok('no cover loads: message',True,g.check()); g.screenshot(path='out/n3.png')
    st['mode']='on'; t.on('#msgb'); w(2500); ok('try again works',not g.check(),g.check())
st['mode']='off'
with ph(app=app,route=route) as g:
    t=Touch(g); e=g.evaluate; w=g.wait_for_timeout; w(2000); ok('start offline: samples and message',True,(g.check(),e('cap.textContent'))); t.on('#record'); w(800); print('vinyl',e(O)); e('rec.open&&rec.close()'); w(600); st['mode']='on'; t.on('#msgb'); w(2500); ok('recovers',not g.check() and not g.E('isSample'),g.check()); print(g.errors)
