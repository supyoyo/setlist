import sys,contextlib,pathlib
sys.path.insert(0,'/home/claude/sleeves/ut')
import harness
from playwright.sync_api import sync_playwright
V=pathlib.Path('/home/claude/sleeves/swarm/qa/visual'); APP='/home/claude/sleeves/swarm/merge/dist/index.html'
HOOK='''
window.T={S,art,get source(){return source},tiles,lockTiles,homeTiles,compose,paint,draw,sync,ground,toneOf,SIZES,LAYOUTS,sizeFor,usable,cv,W,H,get shown(){return shown},drawThumbs,drawSizes,grain,tab,get blob(){return blob},accents,toHex,
 async use(list){ clearTimeout(draw.t); for(const a of list) await loadArt(a); ++run; source=list; isSample=false; isOwn=false; got='medium_term'; S.hidden=[]; S.order={}; $('phone').classList.remove('busy','wait'); }};
'''
def hooked(src=APP,name='hook.html'):
    h=pathlib.Path(src).read_text(); k="loadOwn().then(finishSignIn)"; assert h.count(k)==1
    p=V/'app'/name; p.write_text(h.replace(k,HOOK+k)); return str(p)
DEV={'1170':(390,844,3),'1179':(393,852,3),'1320':(440,956,3),'1125':(375,667,3),'1536':(768,1024,2)}
@contextlib.contextmanager
def dev(w,h,scale,scheme='light',app=None,screen=None,linked=True):
    app=app or hooked()
    with sync_playwright() as p:
        b=p.chromium.launch(); c=b.new_context(viewport={'width':w,'height':h},screen=screen or {'width':w,'height':h},is_mobile=w<900,has_touch=True,device_scale_factor=scale,color_scheme=scheme)
        c.route('**/*',lambda r:harness.route(r,app)); g=c.new_page(); g.errors=[]; g.on('pageerror',lambda e:g.errors.append(str(e)))
        if linked: g.add_init_script(f"if(!localStorage['ut']){{localStorage['ut']=1;localStorage['sleeves.client']='\"{harness.CID}\"';localStorage['sleeves.token']=JSON.stringify({{access:'t',refresh:'r',until:Date.now()+3e6}})}}")
        g.goto(harness.HOME); g.wait_for_timeout(2000); g.add_script_tag(content=(V/'covers_test.js').read_text()); yield g; b.close()
