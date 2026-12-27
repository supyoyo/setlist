"""Setlist user-test harness. Usage:
from harness import phone
with phone(linked=False, scheme='light', size=(393,760), app='/home/claude/sleeves/dist/index.html') as g:   # g is a Playwright page (touch, mobile)
    g.screenshot(path='x.png'); g.tap('text=Grid')
linked=True starts already signed in to a simulated Spotify. linked=False: tapping Connect and entering any 32-hex Client ID walks through the simulated sign-in.
"""
import glob,json,urllib.parse,contextlib,pathlib
from playwright.sync_api import sync_playwright
R=pathlib.Path('/home/claude/sleeves'); CID='0123456789abcdef0123456789abcdef'; HOME='https://me.github.io/setlist/'
CORS={'access-control-allow-origin':'*','access-control-allow-headers':'*'}
META=json.loads((R/'ut/art/meta.json').read_text()) if (R/'ut/art/meta.json').exists() else []
def tracks(rng):
    n=len(META); k={'short_term':7,'medium_term':0,'long_term':19}[rng]; out=[]
    for i in range(150):
        j=(k+int((i*7%29)*(i/150)+i/5))%n; a=META[j]
        out.append({'name':f'Track {i}','album':{'id':a['id'],'name':a['name'],'album_type':a['type'],'artists':[{'id':'r'+a['id'],'name':a['artist']}],'images':[{'url':f"https://i.scdn.co/image/{a['id']}"}],'external_urls':{'spotify':'https://open.spotify.com/album/'+a['id']}}})
    return out
def route(r,app):
    u=r.request.url; q=dict(urllib.parse.parse_qsl(urllib.parse.urlparse(u).query))
    if u.startswith(HOME):
        f=u.split('?')[0][len(HOME):]
        return r.fulfill(path=app,content_type='text/html') if not f else r.fulfill(path=str(R/'dist'/f))
    if r.request.method=='OPTIONS': return r.fulfill(status=200,headers=CORS)
    if 'fonts.googleapis' in u:
        css=''
        for n,k,ws in(('Dela Gothic One','dela-gothic-one',[400]),('Instrument Sans','instrument-sans',[400,500,600,700])):
            for w in ws: css+=f"@font-face{{font-family:'{n}';font-weight:{w};src:url(https://fonts.gstatic.com/{k}-latin-{w}-normal.woff2)}}"
        return r.fulfill(body=css,content_type='text/css')
    if 'fonts.gstatic' in u:
        f=glob.glob(str(R)+'/**/files/'+u.split('/')[-1],recursive=True); return r.fulfill(path=f[0],headers=CORS) if f else r.abort()
    if 'accounts.spotify.com/authorize' in u: return r.fulfill(body='<meta name=viewport content="width=device-width"><body style="background:#121212;color:#fff;font:18px sans-serif;padding:40px"><h2>Simulated Spotify</h2><p>This app wants to view your top artists and tracks.</p><a id="agree" style="display:block;background:#fff;color:#000;padding:16px;text-align:center" href="'+q['redirect_uri']+'?code=abc&state='+urllib.parse.quote(q['state'])+'">Agree</a>',content_type='text/html')
    if 'accounts.spotify.com/api/token' in u: return r.fulfill(json={'access_token':'t','refresh_token':'r','expires_in':3600,'token_type':'Bearer'},headers=CORS)
    if 'api.spotify.com/v1/me/top/tracks' in u:
        o=int(q.get('offset',0)); t=tracks(q['time_range']); nx=u.split('?')[0]+f"?limit=50&time_range={q['time_range']}&offset={o+50}" if o+50<len(t) else None
        return r.fulfill(json={'items':t[o:o+50],'next':nx},headers=CORS)
    if 'i.scdn.co' in u: return r.fulfill(path=str(R/f"ut/art/{u.split('/')[-1]}.jpg"),content_type='image/jpeg',headers=CORS)
    if 'developer.spotify.com' in u: return r.fulfill(body='<h1>Simulated Spotify dashboard</h1>',content_type='text/html')
    return r.abort()
@contextlib.contextmanager
def phone(linked=False,scheme='light',size=(393,760),app=str(R/'dist/index.html'),scale=2,init=''):
    with sync_playwright() as p:
        b=p.chromium.launch(); c=b.new_context(viewport={'width':size[0],'height':size[1]},screen={'width':size[0],'height':852 if size[0]>=390 else 667},is_mobile=size[0]<900,has_touch=True,device_scale_factor=scale,color_scheme=scheme)
        c.route('**/*',lambda r:route(r,app)); g=c.new_page(); g.errors=[]; g.on('pageerror',lambda e:g.errors.append(str(e)))
        if linked: g.add_init_script(f"if(!localStorage['ut']){{localStorage['ut']=1;localStorage['sleeves.client']='\"{CID}\"';localStorage['sleeves.token']=JSON.stringify({{access:'t',refresh:'r',until:Date.now()+3e6}})}}")
        if init: g.add_init_script(init)
        g.goto(HOME); g.wait_for_timeout(1800); yield g; b.close()
