"""The upload files on a real local web server under /setlist/. usage: host_test.py [index.html]"""
import sys,http.server,threading,functools,pathlib,shutil,tempfile,json,time
from PIL import Image
from playwright.sync_api import sync_playwright
D=pathlib.Path('/home/claude/sleeves/swarm/merge/dist'); A=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else D/'index.html'
root=pathlib.Path(tempfile.mkdtemp()); d=root/'setlist'; d.mkdir(); [shutil.copy(D/x,d/x) for x in('icon.png','manifest.json')]; shutil.copy(A,d/'index.html'); seen=[]
class H(http.server.SimpleHTTPRequestHandler):
    def log_request(s,code='-',size='-'): seen.append((s.path,int(code)))
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(root))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/setlist'
def ck(n,ok,ev=''): print('PASS' if ok else 'FAIL',n,'|',str(ev)[:420])
im=Image.open(D/'icon.png'); ck('icon: 512 square, no see-through',im.size==(512,512) and (im.mode=='RGB' or im.convert('RGBA').getextrema()[3][0]==255),(im.size,im.mode)); ck('files are the only three',sorted(x.name for x in D.iterdir())==['icon.png','index.html','manifest.json'])
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-proxy-server'])
    def page(mode,**k):
        c=b.new_context(viewport={'width':393,'height':760},screen={'width':393,'height':852},is_mobile=True,has_touch=True,**k); g=c.new_page(); g.err=[]; g.ext=[]; g.on('pageerror',lambda e:g.err.append(str(e)))
        def r(x):
            u=x.request.url
            if u.startswith(U.rsplit('/',1)[0]): return x.continue_()
            g.ext.append(u)
            if mode=='hang' or mode=='files hang' and 'gstatic' in u: return
            if mode=='slow': g2=time.sleep(0); 
            if mode in('files hang','css empty') and 'googleapis' in u: return x.fulfill(content_type='text/css',body='' if mode=='css empty' else "@font-face{font-family:'Dela Gothic One';font-display:swap;src:url(https://fonts.gstatic.com/a.woff2)}@font-face{font-family:'Instrument Sans';font-weight:400 700;font-display:swap;src:url(https://fonts.gstatic.com/b.woff2)}")
            x.abort()
        c.route('**/*',r); return g
    for path in('/','/index.html','/?id='+'0123456789abcdef'*2,''):
        g=page('blocked'); g.goto(U+path); g.wait_for_timeout(1500); s=g.evaluate("({cap:document.getElementById('cap').textContent,icon:document.querySelector('link[rel=apple-touch-icon]').href,man:document.querySelector('link[rel=manifest]').href,url:location.href})"); ck('opens at /setlist'+path,'Samples' in s['cap'] and not g.err and s['icon']==U+'/icon.png' and s['man']==U+'/manifest.json',(s,g.err))
        cd=g.context.new_cdp_session(g); m=cd.send('Page.getAppManifest'); ck('  manifest valid',m['url']==U+'/manifest.json' and not m['errors'],(m['errors'],)); 
        r=g.evaluate("async()=>Promise.all(['icon.png','manifest.json'].map(async f=>{const r=await fetch(f);return [r.status,r.headers.get('content-type')]}))"); ck('  icon and manifest load',[x[0] for x in r]==[200,200],r)
        g.evaluate("document.getElementById('save').click()"); g.wait_for_timeout(300)
        if '?id=' not in path: ck('  setup shows this address',g.inner_text('#ruri').startswith(U+'/'),g.inner_text('#ruri'))
        g.context.close()
    ck('nothing asked outside /setlist/ or missing',all(q.startswith('/setlist') and c in(200,301,304) for q,c in seen),[x for x in seen if x[1]>=400 or not x[0].startswith('/setlist')])
    for mode in('blocked','css empty','files hang','hang'):
        g=page(mode); t=time.time()
        try: g.goto(U+'/',wait_until='commit')
        except Exception as e: print(e)
        up=None
        for _ in range(60):
            try:
                if g.evaluate("!!document.getElementById('cap')?.textContent"): up=time.time()-t; break
            except Exception: pass
            g.wait_for_timeout(200)
        ck(f'fonts {mode}: app appears',up is not None and up<4,up)
        if up is None: print('   screen after 12 s:',g.evaluate("[document.readyState,document.body?.innerText.slice(0,80)]")); 
        else:
            for l in('poster','solo','ranked'): g.evaluate("l=>document.getElementById('layout-'+l).click()",l)
            g.evaluate("document.getElementById('record').click()"); g.wait_for_timeout(400); of=g.evaluate("[document.documentElement.scrollWidth<=innerWidth,document.getElementById('rec').open]"); g.evaluate("document.getElementById('rclose').click();document.getElementById('layout-poster').click()"); g.wait_for_timeout(400); g.screenshot(path=f"out/fonts_{mode.replace(' ','_')}.png",timeout=5000) if mode in('blocked','css empty') else None; ck(f'  fonts {mode}: usable, no errors',all(of) and not g.err,(of,g.err))
        g.context.close()
