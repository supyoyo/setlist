import sys,io,json,re,time,hashlib,base64,pathlib
from urllib.parse import urlparse,parse_qs
from PIL import Image
from playwright.sync_api import sync_playwright
SRC=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else pathlib.Path(__file__).resolve().parent.parent/'index.src.html').read_text()
COV=pathlib.Path('/home/claude/sleeves/covers.js').read_text()
APP='https://sleeves.test/app/'; CID='0123456789abcdef'*2; CORS={'access-control-allow-origin':'*','access-control-allow-headers':'*'}
def png(i):
  b=io.BytesIO(); Image.new('RGB',(64,64),((i*47)%256,(i*91)%256,(i*151)%256)).save(b,'PNG'); return b.getvalue()
def alb(i,**k):
  d=dict(id=f'a{i}',name=f'Alb {i}',album_type='album',artists=[dict(id=f'r{i}',name=f'Art {i}')],images=[dict(url=f'https://i.scdn.co/image/{i}')],external_urls=dict(spotify=f'https://open.spotify.com/album/a{i}')); d.update(k); return d
def tr(*albs): return [dict(name='t',album=a) for a in albs]
res=[]
def ck(name,ok,ev=''): res.append(ok); print('PASS' if ok else 'FAIL',name,'|',str(ev)[:260])
class T:
  def __init__(s,br,token=True,settings=None,init='',id=True,vp=(393,852)):
    s.c=br.new_context(viewport={'width':vp[0],'height':vp[1]-90},screen={'width':vp[0],'height':vp[1]},device_scale_factor=3,has_touch=True,is_mobile=True)
    s.g=s.c.new_page(); s.g.set_default_timeout(6000); s.err=[]; s.g.on('pageerror',lambda e:s.err.append(str(e)))
    s.tracks={r:tr(*[alb(i) for i in range(25)]) for r in('short_term','medium_term','long_term')}
    s.api=lambda n,q,r:None; s.tok=lambda n,p:(200,dict(access_token=f'AT{n}',refresh_token=f'RT{n}',expires_in=3600)); s.img=lambda i:None
    s.calls=[];s.toks=[];s.auth=[];s.reply=lambda q:dict(code='CODE',state=q['state'])
    s.c.route('**/*',s.h)
    if init: s.c.add_init_script(init)
    ls={}
    if token: ls['sleeves.token']=json.dumps(token if isinstance(token,dict) else dict(access='AT',refresh='RT',until=9e15))
    if id: ls['sleeves.client']=json.dumps(CID)
    if settings: ls['sleeves.settings']=json.dumps(settings)
    if ls: s.c.add_init_script("if(location.host=='sleeves.test'&&!sessionStorage.seeded){sessionStorage.seeded=1;const o=%s;for(const k in o)localStorage.setItem(k,o[k])}"%json.dumps(ls))
  def h(s,r):
    u=urlparse(r.request.url); q={k:v[0] for k,v in parse_qs(u.query).items()}
    try:
      if u.netloc=='sleeves.test':
        if u.path=='/app/': return r.fulfill(body=SRC,content_type='text/html')
        if u.path.endswith('covers.js'): return r.fulfill(body=COV,content_type='text/javascript')
        return r.fulfill(status=404)
      if u.netloc=='accounts.spotify.com':
        if u.path=='/authorize':
          s.auth.append(q); a=s.reply(q)
          if a is None: return r.fulfill(body='INVALID_CLIENT: Invalid client',content_type='text/html')
          from urllib.parse import urlencode
          return r.fulfill(body='<script>location.replace(%s)</script>'%json.dumps(q['redirect_uri']+'?'+urlencode(a)),content_type='text/html')
        p={k:v[0] for k,v in parse_qs(r.request.post_data).items()}; s.toks.append(p); a=s.tok(len(s.toks),p)
        if a=='net': return r.abort()
        return r.fulfill(status=a[0],headers=CORS,body=json.dumps(a[1]),content_type='application/json')
      if u.netloc=='api.spotify.com':
        if r.request.method=='OPTIONS': return r.fulfill(status=204,headers=CORS)
        s.calls.append((q,r.request.headers.get('authorization'))); a=s.api(len(s.calls),q,r)
        if a=='net': return r.abort()
        if a=='held': return
        if a: return r.fulfill(status=a[0],headers=CORS,body=json.dumps(a[1]),content_type='application/json')
        return s.ok(r,q)
      if u.netloc=='i.scdn.co':
        i=u.path.split('/')[-1]; a=s.img(i)
        if a=='net': return r.abort()
        if a=='held': return
        return r.fulfill(body=png(int(i)),content_type='image/png',headers=CORS)
      return r.abort()
    except Exception as e: print('H',e)
  def ok(s,r,q):
    t=s.tracks[q['time_range']]; o=int(q.get('offset',0)); nx=f"https://api.spotify.com/v1/me/top/tracks?limit=50&offset={o+50}&time_range={q['time_range']}" if o+50<len(t) else None
    r.fulfill(headers=CORS,body=json.dumps(dict(items=t[o:o+50],next=nx)),content_type='application/json')
  def go(s,q='',w=900): s.g.goto(APP+q); s.g.wait_for_timeout(w); return s
  def st(s): return s.g.evaluate("""()=>{const $=i=>document.getElementById(i);return({cap:$("cap").textContent,msg:$("msg").hidden?'':$("msgt").textContent,btn:$("msgb").textContent,conn:$("connect").textContent,url:location.href,busy:$('phone').classList.contains('busy'),aria:$('cv').getAttribute('aria-label'),save:!$('save').disabled,dlg:[...document.querySelectorAll('dialog[open]')].map(d=>d.id).join()})}""")
  def ls(s,k): return s.g.evaluate("k=>JSON.parse(localStorage.getItem('sleeves.'+k))",k)
  def range(s,v): s.g.evaluate("v=>document.getElementById('range-'+v).click()",v)
  def names(s):
    s.g.evaluate("document.getElementById('t-albums').click()"); return s.g.evaluate("[...document.querySelectorAll('#list strong')].map(e=>e.textContent)")
  def js(s,x): return s.g.evaluate(x)
tests=[]
def test(f): tests.append(f); return f
@test
def signin(b):
  t=T(b,token=False,id=False).go(); t.g.click('#save'); ck('setup opens',t.st()['dlg']=='setup' and t.g.inner_text('#ruri')==APP)
  t.g.wait_for_timeout(600); t.g.click('#st1 [data-step="3"]'); t.g.fill('#cid','xyz'); t.g.click('#go'); ck('bad id rejected','32' in t.g.inner_text('#ciderr'))
  t.g.fill('#cid',CID); t.g.click('#go'); t.g.wait_for_timeout(1500); s=t.st(); a=t.auth[0]; p=t.toks[0]
  ck('S256',a['code_challenge']==base64.urlsafe_b64encode(hashlib.sha256(p['code_verifier'].encode()).digest()).rstrip(b'=').decode() and a['code_challenge_method']=='S256' and 43<=len(p['code_verifier'])<=128)
  ck('redirect equal',a['redirect_uri']==p['redirect_uri']==APP,p['redirect_uri']); ck('params',p['grant_type']=='authorization_code' and p['client_id']==CID and a['scope']=='user-top-read')
  ck('url clean',s['url']==APP+'?id='+CID,s['url']); ck('connected',s['conn']=='Spotify settings' and 'Your top 24' in s['cap'],s); ck('pkce gone',t.ls('pkce') is None)
  t.g.reload(); t.g.wait_for_timeout(900); ck('reopen',len(t.toks)==1 and t.st()['conn']=='Spotify settings'); ck('no errors',not t.err,t.err)
@test
def installed_copy(b):
  t=T(b,token=False,id=False).go('?id='+CID); t.g.click('#save'); t.g.wait_for_timeout(1200); ck('?id= only context connects',t.auth and t.auth[0]['client_id']==CID and t.st()['conn']=='Spotify settings')
@test
def bad_state(b):
  t=T(b,token=False); t.reply=lambda q:dict(code='C',state='evil'); t.go(); t.g.click('#save'); t.g.wait_for_timeout(1200); s=t.st(); ck('state mismatch',not t.toks and "didn't finish" in s['msg'] and 'code=' not in s['url'],s)
@test
def denied(b):
  t=T(b,token=False); t.reply=lambda q:dict(error='access_denied',state=q['state']); t.go(); t.g.click('#save'); t.g.wait_for_timeout(1200); s=t.st(); ck('denied',"wasn't connected" in s['msg'] and 'error=' not in s['url'],s)
  t.reply=lambda q:dict(code='C',state=q['state']); t.js("document.getElementById(\"msgb\").click()"); t.g.wait_for_timeout(1200); ck('retry after deny',t.st()['conn']=='Spotify settings',t.st())
@test
def no_verifier(b):
  t=T(b,token=False).go('?code=X&state=Y'); s=t.st(); ck('no verifier',not t.toks and "didn't finish" in s['msg'],s)
@test
def wrong_client(b):
  t=T(b,token=False); t.reply=lambda q:None; t.go(); t.g.click('#save'); t.g.wait_for_timeout(600); t.g.goto(APP); t.g.wait_for_timeout(800); n=len(t.auth); t.g.click('#save'); t.g.wait_for_timeout(700)
  ck('wrong client id is recoverable (setup reachable)',len(t.auth)==n, f'authorize calls {len(t.auth)}, now at {t.g.url[:60]}')
@test
def exchange_net(b):
  for k,a in(('net','net'),('500',(500,{}))):
    t=T(b,token=False); t.tok=lambda n,p:a; t.go(); t.g.click('#save'); t.g.wait_for_timeout(1200); s=t.st(); t.tok=lambda n,p:(200,dict(access_token='A',refresh_token='R',expires_in=3600)); t.js("document.getElementById(\"msgb\").click()"); t.g.wait_for_timeout(1300); s2=t.st(); ck(f'exchange {k} then button connects',s2['conn']=='Spotify settings',(s['msg'],s['btn'],'->',s2['msg'],s2['conn']))
  t=T(b,token=False); t.tok=lambda n,p:(400,dict(error='invalid_client')); t.go(); t.g.click('#save'); t.g.wait_for_timeout(1200); s=t.st(); t.js("document.getElementById(\"msgb\").click()"); ck('exchange invalid_client',t.st()['dlg']=='setup',s)
OLD=dict(access='OLD',refresh='RT0',until=1)
@test
def refresh(b):
  t=T(b,token=OLD).go(); k=t.ls('token'); ck('refresh rotated',k['refresh']=='RT1' and t.calls[0][1]=='Bearer AT1' and t.toks[0]['refresh_token']=='RT0',k)
  t=T(b,token=OLD); t.tok=lambda n,p:(200,dict(access_token='N',expires_in=3600)); t.go(); ck('refresh non-rotated',t.ls('token')['refresh']=='RT0' and 'Your top' in t.st()['cap'])
  for e,keep in(((400,dict(error='invalid_grant')),0),((400,dict(error='invalid_client')),1),((500,{}),1),((429,{}),1),('net',1)):
    t=T(b,token=OLD); t.tok=lambda n,p:e; t.go(); s=t.st(); ck(f'refresh {e}',bool(t.ls('token'))==bool(keep) and s['msg'] and not s['busy'],s)
@test
def api_errors(b):
  t=T(b); t.api=lambda n,q,r:(401,{}) if n==1 else None; t.go(); ck('401 once',len(t.toks)==1 and 'Your top' in t.st()['cap'])
  for e,n,keep in((401,'401x2',0),(403,'403',1),(429,'429',1),(500,'500',1),('net','offline',1)):
    t=T(b); t.api=lambda i,q,r:'net' if e=='net' else (e,{}); t.go(); s=t.st(); ck(n,bool(t.ls('token'))==bool(keep) and s['msg'] and not s['busy'] and len(t.calls)<=2,s); ck(n+' caption not stuck','Getting' not in s['cap'],s['cap'])
    t.api=lambda i,q,r:None
    if keep: t.js("document.getElementById(\"msgb\").click()"); t.g.wait_for_timeout(800); ck(n+' retry','Your top' in t.st()['cap'],t.st())
@test
def range_fail(b):
  t=T(b).go(); t.api=lambda n,q,r:(500,{}); t.range('long_term'); t.g.wait_for_timeout(500); s=t.st(); ck('range failure caption','Getting' not in s['cap'] and s['msg'],s)
  t.js("document.getElementById('bg-black').click()"); t.g.wait_for_timeout(200); s=t.st(); ck('old range not mislabelled after failure','last year' not in s['cap'],s)
@test
def stale(b):
  t=T(b); held=[]; t.tracks['short_term']=tr(alb(50),alb(51),alb(52)); t.tracks['long_term']=tr(alb(60)); t.go()
  def a(n,q,r):
    if q['time_range']=='long_term': held.append((r,q)); return 'held'
  t.api=a; t.range('long_term'); t.g.wait_for_timeout(200); t.range('short_term'); t.g.wait_for_timeout(500); s1=t.st()
  t.ok(*held[0]); t.g.wait_for_timeout(500); s2=t.st(); ck('stale ignored','3 albums' in s2['cap'] and '4 weeks' in s2['cap'] and t.names()==['Alb 50','Alb 51','Alb 52'],(s1['cap'],s2['cap']))
@test
def paging(b):
  t=T(b); t.tracks['medium_term']=tr(*[alb(i%30) for i in range(260)]); t.go(); ck('4 pages',len(t.calls)==4,[c[0].get('offset') for c in t.calls])
  t=T(b); t.tracks['medium_term']=tr(*[alb(i) for i in range(100)]); t.api=lambda n,q,r:(500,{}) if n==2 else None; t.go(); ck('page 2 fails','Your top' in t.st()['cap'] and not t.st()['msg'] and len(t.names())==50,t.st())
@test
def counts(b):
  for n in(0,1,3,7):
    t=T(b); t.tracks={r:tr(*[alb(i) for i in range(n)]*3) for r in t.tracks}; t.go(); s=t.st(); ck(f'{n} albums',(len(t.names())==n) and (s['save']==(n>0)) and bool(s['msg'])==(n==0) and not t.err,s)
    if n==0:
      t.js("document.getElementById(\"msgb\").click()"); t.g.wait_for_timeout(500); s=t.st(); t.tracks['long_term']=tr(alb(1)); c=len(t.calls); t.js("document.getElementById(\"msgb\").click()"); t.g.wait_for_timeout(500); ck('empty year: Try again refetches',len(t.calls)>c,(s['btn'],len(t.calls)-c))
@test
def singles(b):
  t=T(b); t.tracks['medium_term']=tr(*[alb(i,album_type='single') for i in range(5)]); t.go(); s=t.st(); t.js("document.getElementById(\"msgb\").click()"); t.g.wait_for_timeout(300); ck('singles only','Only singles' in s['msg'] and len(t.names())==5,s)
  A=[dict(id='z',name='Z')]
  t=T(b); t.tracks['medium_term']=tr(alb(1,name='Thriller',artists=A,album_type='single'),*[alb(2,name='Thriller',artists=A)]*5,alb(3)); t.go(); n=t.names(); ck('album sharing a name with its title single stays','Thriller' in n,n)
  t=T(b); t.tracks['medium_term']=tr(*[alb(i,album_type='single') for i in range(60)],*[alb(i) for i in range(60,80)]); t.go(); ck('albums behind 60 singles still used',len(t.names())==20,t.st())
@test
def dupes(b):
  A=[dict(id='z',name='Z')]
  t=T(b); t.tracks['medium_term']=tr(alb(1,name='Foo',artists=A),alb(2,name='Foo (Deluxe Edition)',artists=A),alb(3,name='Foo - Remastered 2011',artists=A),alb(4,name='Foo [Expanded]',artists=A),alb(5,name='Foo')); t.go(); n=t.names(); ck('deluxe merged',n==['Foo','Foo'],n)
  t=T(b); t.tracks['medium_term']=tr(alb(1,name='1989',artists=A),alb(2,name="1989 (Taylor's Version)",artists=A)); t.go(); n=t.names(); ck("Taylor's Version kept separate",len(n)==2,n)
@test
def images(b):
  t=T(b); t.tracks['medium_term']=tr(alb(1,images=[]),alb(2,images=None),alb(3),alb(4)); t.go(); ck('missing images',t.names()==['Alb 3','Alb 4'])
  t=T(b); t.img=lambda i:'net' if i=='0' else None; t.go(); ck('one cover fails','Alb 0' not in t.names() and 'Your top' in t.st()['cap'])
  t=T(b); t.img=lambda i:'net'; t.go(w=1500); s=t.st(); t.js("document.getElementById('bg-black').click()"); s2=t.st(); ck('all covers fail',"covers didn't load" in s['msg'],s); ck('all fail then change: message right','singles' not in s2['msg'],s2['msg'])
  t=T(b); t.img=lambda i:'net'; t.go(w=1500); t.img=lambda i:None; t.js("document.getElementById(\"msgb\").click()"); t.g.wait_for_timeout(700); ck('covers retry','Your top' in t.st()['cap'],t.st())
  t=T(b); t.img=lambda i:'held' if i=='3' else None; t.go(w=8000); s=t.st(); ck('one hanging cover does not block 8s',not s['busy'],s)
@test
def nulls(b):
  t=T(b); t.tracks['medium_term']=[None,dict(album=None),{},dict(album=alb(1,name=None))]+tr(alb(2,artists=None),alb(3,artists=[]),alb(4,external_urls=None),alb(5,name='ＡＢＣ 音楽 (限定版)'),alb(6,name='<img src=x onerror=window.pwn=1><b>x</b>',artists=[dict(id='h',name='<script>window.pwn=1</script>')]),alb(7,artists=[dict(id=None,name=None)])); t.go(); n=t.names(); ck('nulls+html',len(n)==6 and n[4].startswith('<img') and not t.js('window.pwn') and not t.js("document.querySelectorAll('#list img,#list b').length") and not t.err,(n,t.err))
@test
def ls_throw(b):
  i="if(location.host=='sleeves.test')Object.defineProperty(window,'localStorage',{get(){throw new DOMException('x','SecurityError')}})"
  t=T(b,token=False,id=False,init=i).go(); ck('storage blocked: app runs',not t.err and 'ample' in t.st()['cap'],t.err); t.g.click('#save'); t.g.wait_for_timeout(600); t.g.click('#st1 [data-step="3"]'); t.g.fill('#cid',CID); t.g.click('#go'); t.g.wait_for_timeout(1200); s=t.st(); ck('storage blocked: sign-in',s['conn']=='Spotify settings',s)
@test
def settings(b):
  t=T(b).go(); t.names(); t.g.locator('[data-k^=h]').first.click(); t.g.locator('[data-k^=f]').nth(4).click(); t.range('long_term'); t.g.wait_for_timeout(500); n=t.names(); t.g.reload(); t.g.wait_for_timeout(900); n2=t.names(); st=t.ls('settings'); ck('settings survive',n==n2 and st['order']['medium_term']==['alb 4|r4'] and t.js("document.getElementById('range-long_term').checked") and len(st['hidden'])==1 and t.js("document.querySelectorAll('#list .off').length")==1,(n[:3],st))
  t.g.click('#connect'); t.g.click('#logout'); t.g.wait_for_timeout(500); s=t.st(); ck('disconnect',t.ls('token') is None and 'ample' in s['cap'] and t.ls('settings')['hidden']==[],s); t.g.click('#save'); t.g.wait_for_timeout(1300); ck('reconnect',t.st()['conn']=='Spotify settings',t.st())
  t=T(b); A=[dict(id='z',name='Z')]; t.tracks['medium_term']=tr(alb(1,name='Foo',artists=A),alb(3)); t.tracks['long_term']=tr(alb(2,name='Foo (Deluxe)',artists=A),alb(3)); t.go(); t.names(); t.g.locator('[data-k^=h]').first.click(); t.range('long_term'); t.g.wait_for_timeout(500); ck('hidden album stays hidden when other edition leads',t.js("document.querySelectorAll('#list .off').length")==1,t.ls('settings')['hidden'])
  t=T(b,settings=dict(hidden=[x for i in range(25) for x in (f'a{i}',f'alb {i}|r{i}')])).go(); s=t.st(); t.js("document.getElementById(\"msgb\").click()"); ck('all hidden','hidden' in s['msg'] and 'Your top' in t.st()['cap'],s)
@test
def logout_race(b):
  t=T(b); held=[]
  t.go(); t.js("(()=>{const f=fetch;window.fetch=async(...a)=>{const r=await f(...a);if(String(a[0]).includes('api/token'))await new Promise(r=>setTimeout(r,1500));return r}})()")
  c=len(t.calls); t.api=lambda n,q,r:(401,{}) if n==c+1 else None; t.range('long_term'); t.g.wait_for_timeout(400); t.g.click('#connect'); t.g.click('#logout'); t.g.wait_for_timeout(2500); ck('  (refresh really was in flight)',len(t.toks)==1); ck('disconnect during refresh stays disconnected',t.ls('token') is None,t.ls('token'))
@test
def save(b):
  for vp in((393,852),(375,667),(440,956)):
    t=T(b,vp=vp,init="navigator.canShare=()=>true;navigator.share=async d=>{const b=await d.files[0].arrayBuffer();window.sz=[...new Uint8Array(b).slice(0,24)];window.ty=d.files[0].type}").go(); t.g.click('#save'); t.g.wait_for_timeout(1500); z=t.js('window.sz'); w=int.from_bytes(bytes(z[16:20]),'big') if z else 0; h=int.from_bytes(bytes(z[20:24]),'big') if z else 0; ck(f'png {vp}',(w,h)==(vp[0]*3,vp[1]*3) and t.st()['dlg']=='saved' and not t.err,(w,h,t.js('window.ty')))
with sync_playwright() as p:
  b=p.chromium.launch(); only=sys.argv[2:] 
  for f in tests:
    if only and f.__name__ not in only: continue
    print('--',f.__name__)
    try: f(b)
    except Exception as e: ck(f.__name__+' EXC',False,repr(e)[:400])
    for c in b.contexts: c.close()
  print(sum(map(bool,res)),'/',len(res))
