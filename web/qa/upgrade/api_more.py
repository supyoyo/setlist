"""Cases api_test_v2.py misses. usage: api_more.py [page.html] [test names]"""
import sys,importlib.util,json,re
A=sys.argv[1] if len(sys.argv)>1 else '/home/claude/sleeves/swarm/merge/dist/index.html'; only=sys.argv[2:]
sys.argv=['x',A,'__none__']; sp=importlib.util.spec_from_file_location('v2','/home/claude/sleeves/swarm/merge/api_test_v2.py'); v=importlib.util.module_from_spec(sp); sp.loader.exec_module(v)
from playwright.sync_api import sync_playwright
alb,tr,ck,CID,APP=v.alb,v.tr,v.ck,v.CID,v.APP; v.res.clear()
OK={'sleeves.test','accounts.spotify.com','api.spotify.com','i.scdn.co','fonts.googleapis.com','fonts.gstatic.com'}
SECRET=('AT1','RT1','SECRETACC','SECRETREF')
class T(v.T):
    def __init__(s,b,**k):
        super().__init__(b,**k); s.reqs=[]; s.log=[]; s.hdr={}; s.c.on('request',lambda r:s.reqs.append((r.url,r.headers.get('authorization')))); s.g.on('console',lambda m:s.log.append(m.text)); s.g.on('dialog',lambda d:(s.log.append('dialog'),d.dismiss()))
    def go(s,q='',w=1200): return super().go(q,w)
    def hosts(s): return {v.urlparse(u).netloc for u,_ in s.reqs if u.startswith('http')}
    def leaks(s,words):
        page=s.js("()=>[document.documentElement.outerHTML.replace(/<script[\\s\\S]*?<\\/script>/g,''),document.body.innerText,document.title,location.href,...[...document.querySelectorAll('input')].map(i=>i.value)].join('\\n')"); return [w for w in words if w in page or any(w in l for l in s.log)]
TOK=dict(access='SECRETACC',refresh='SECRETREF',until=9e15)
def big(b):
    t=T(b); t.tracks['medium_term']=tr(*[alb(i,album_type='single' if i%4==3 else 'album',name=f'Album {i} '+'long name '*(i%9)) for i in range(5000)]); t.go(w=2500); s=t.st(); ck('5000 tracks: four pages only',len(t.calls)==4 and 'Your top' in s['cap'] and not t.err,(len(t.calls),s['cap'],t.err)); ck('5000 tracks: at most 45 covers a kind',len(set(u for u,_ in t.reqs if 'scdn' in u))==90,len([1 for u,_ in t.reqs if 'scdn' in u])); ck('5000 tracks: list',len(t.names())==45,len(t.names()))
    for l in t.js("[...document.querySelectorAll('#lay input')].map(e=>e.id)"):
        for h in('homescreen','clock'): t.js("([a,b])=>{document.getElementById(a).click();document.getElementById(b).click()}",) if 0 else t.g.evaluate("([a,b])=>{document.getElementById(a).click();document.getElementById(b).click()}",[l,h])
    ck('5000 tracks: every layout draws',not t.err,t.err)
def heavy_same(b):
    t=T(b); t.tracks['medium_term']=tr(*[alb(1)]*200); t.go(); ck('200 tracks of one album',t.names()==['Alb 1'] and not t.err,t.st())
def same_name(b):
    t=T(b); t.tracks['medium_term']=tr(*[alb(i,name='Greatest Hits') for i in range(6)]); t.go(); n=t.names(); ck('six artists, one title: all six',n==['Greatest Hits']*6,n)
    t.js("document.querySelectorAll('#list [data-k^=h]')[2].click()"); ck('hiding one hides only that one',t.js("document.querySelectorAll('#list .off').length")==1); t.js("document.querySelectorAll('#list [data-k^=f]')[4].click()"); ck('make first moves the right one',t.ls('settings')['order']['medium_term'][0]=='greatest hits|r4',t.ls('settings')); t.g.reload(); t.g.wait_for_timeout(900); ck('kept after reload',t.js("document.querySelectorAll('#list .off').length")==1 and not t.err)
    t=T(b); X=[dict(id='z',name='Z')]; t.tracks['medium_term']=tr(alb(1,name='Weezer',artists=X),alb(2,name='Weezer',artists=X),alb(3)); t.go(); n=t.names(); print('INFO same title and artist, two albums ->',n); 
    t=T(b); t.tracks['medium_term']=tr(alb(1,name='Hits',artists=[dict(id=None,name='A')]),alb(2,name='Hits',artists=[dict(id=None,name='B')]),alb(3,name='Hits | A',artists=[]),alb(4,name="It's \"q\"|r4\\",artists=[dict(id='q"]',name='x')])); t.go(); t.names(); [t.js("document.querySelectorAll('#list [data-k^=h]')[%d].click()"%i) for i in range(3)]; t.js("document.querySelectorAll('#list [data-k^=f]')[3].click()"); ck('odd characters in ids',not t.err and t.js("document.querySelectorAll('#list .off').length")==3,t.err)
def no_images(b):
    t=T(b); t.tracks['medium_term']=tr(*[alb(i,images=[]) for i in range(5)]); t.go(); s=t.st(); ck('no album has a picture',s['msg'] and not s['busy'] and not t.err,s)
    t=T(b); t.tracks['medium_term']=tr(alb(1,images=[dict(url=None)]),alb(2,images=[{}]),alb(3,images=[dict(url='')]),alb(4)); t.go(w=2500); ck('empty picture addresses',t.names()==['Alb 4'] and not t.err,(t.names(),t.err))
def singles_only(b):
    t=T(b); t.tracks={r:tr(*[alb(i,album_type='single') for i in range(9)]) for r in t.tracks}; t.go(); t.js("document.getElementById('record').click()"); s=t.st(); ck('singles only: Vinyl does nothing, no crash',s['dlg']=='' and not t.err,s); t.js("document.getElementById('msgb').click()"); t.g.wait_for_timeout(400); t.js("document.getElementById('record').click()"); t.g.wait_for_timeout(300); ck('singles on: Vinyl opens',t.st()['dlg']=='rec' and not t.err); 
    ck('switch shows on',t.js("document.getElementById('singles').checked"))
EVIL=['<img src=x onerror=window.pwn=1>','"><svg onload=window.pwn=1>',"' onmouseover='window.pwn=1",'</script><script>window.pwn=1</script>','&lt;b&gt; &amp; "quotes" \'single\'','${window.pwn=1}','`x`','\u202eabc','emoji 👩‍👩‍👧 \ud83d\ude00','a'*400,'   ','\n\t']
def html(b):
    for k in range(2):
        t=T(b); t.tracks['medium_term']=tr(*[alb(i,name=n,artists=[dict(id=f'r{i}',name=EVIL[(i+3)%len(EVIL)])]) for i,n in enumerate(EVIL)]); t.go(); t.names(); n=len(EVIL)
        for i in('p-colour','t-colour','bg-c0','bg-c1','layout-poster','layout-solo','homescreen','t-albums'): t.js("document.getElementById('%s')?.click()"%i)
        for i in range(n): t.js("document.querySelectorAll('#list .cover')[%d]?.click()"%i); t.js("document.querySelectorAll('#edit .acts button')[%d]?.click()"%k)
        t.js("document.getElementById('record').click()"); t.g.wait_for_timeout(300)
        for i in range(n): t.js("document.getElementById('rnext').click()"); t.g.wait_for_timeout(650)
        ck(f'HTML and quotes in names {k}',not t.js('window.pwn') and not t.err and not t.js("document.querySelectorAll('#list img,#bg img,#bg svg,#edit img,#rec img,#list script').length"),(t.js('window.pwn'),t.err))
def links(b):
    bad=['http://open.spotify.com/album/1','https://open.spotify.com.evil.com/a','https://open.spotify.com@evil.com/','javascript:alert(1)','https://evil.com/https://open.spotify.com/','//open.spotify.com/x','https://open.spotify.com','spotify:album:1',None,'',' https://open.spotify.com/a','https://open.spotify.com:8080/a','https://open.spotify.com\\@evil.com/','data:text/html,x',{'a':1},7,'HTTPS://OPEN.SPOTIFY.COM/album/9']
    good=['https://open.spotify.com/album/abc','https://open.spotify.com/intl-de/album/x?si=1#t','https://open.spotify.com/../..//evil.com"><b>']
    t=T(b); t.tracks['medium_term']=tr(*[alb(i,external_urls=dict(spotify=u)) for i,u in enumerate(bad+good)]); t.go(); t.names()
    H="[...document.querySelectorAll('a[href]')].filter(a=>!a.closest('#setup')).filter(a=>a.id!='ropen'||!a.hidden).map(a=>[a.protocol,a.host,a.rel,a.target])"; seen=set(map(tuple,t.js(H)))
    ck('list links: only open.spotify.com over https',seen=={('https:','open.spotify.com','noopener','_blank')} and t.js("document.querySelectorAll('#list a').length")==len(good),(seen,t.js("[...document.querySelectorAll('#list a')].map(a=>a.href)")))
    t.js("document.getElementById('record').click()"); t.g.wait_for_timeout(300); shown=[]
    for i in range(len(bad+good)): shown.append(t.js("[document.getElementById('rname').textContent,document.getElementById('ropen').checkVisibility()&&document.getElementById('ropen').href]")); t.js("document.getElementById('rnext').click()"); t.g.wait_for_timeout(640)
    ck('Vinyl links: same rule for every album',len(set(x[0] for x in shown))==len(bad+good) and sum(bool(x[1]) for x in shown)==len(good) and all(not x[1] or x[1].startswith('https://open.spotify.com/') for x in shown),shown); ck('links: no errors',not t.err,t.err)
def r429(b):
    t=T(b); n=[]
    def h(r):
        n.append(1); return r.fulfill(status=429,headers={**v.CORS,'retry-after':'3','access-control-expose-headers':'Retry-After'},body='Too many requests')
    t.api=lambda i,q,r:(h(r),'held')[1]; t.go(w=5000); s=t.st(); ck('429 with Retry-After: says so, never hammers',len(n)==1 and 'short break' in s['msg'] and not s['busy'] and not t.err,(len(n),s)); t.api=lambda *a:None; t.js("document.getElementById('msgb').click()"); t.g.wait_for_timeout(700); ck('429 then retry works','Your top' in t.st()['cap'])
    t=T(b); t.tracks['medium_term']=tr(*[alb(i) for i in range(60)]); t.api=lambda i,q,r:(429,{}) if q.get('offset') else None; t.go(); s=t.st(); ck('429 on a later page keeps the first page','Your top' in s['cap'] and not s['msg'],s)
def vinyl_refresh(b):
    t=T(b,token=TOK).go(); t.js("document.getElementById('record').click()"); t.g.wait_for_timeout(300); t.js("(()=>{const k=JSON.parse(localStorage['sleeves.token']);k.until=1;localStorage['sleeves.token']=JSON.stringify(k)})()"); a=t.js("document.getElementById('rname').textContent")
    t.js("(()=>{document.getElementById('range-long_term').click()})()"); t.g.wait_for_timeout(900); ck('token renewed while Vinyl is open',len(t.toks)==1 and t.st()['dlg']=='rec' and t.ls('token')['refresh']=='RT1' and not t.err,(t.toks,t.st(),t.err))
    t.js("document.getElementById('rnext').click()"); t.g.wait_for_timeout(700); ck('Vinyl still turns pages',t.js("document.getElementById('rname').textContent")!=a and not t.err); t.g.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); t.js("window.dispatchEvent(new Event('online'))"); t.g.wait_for_timeout(300); t.js("document.getElementById('rclose').click()"); t.g.wait_for_timeout(200); ck('Vinyl closes clean',t.st()['dlg']=='' and not t.err)
    t=T(b,token=TOK).go(); t.tok=lambda n,p:(400,dict(error='invalid_grant')); t.js("document.getElementById('record').click()"); t.js("(()=>{const k=JSON.parse(localStorage['sleeves.token']);k.until=1;localStorage['sleeves.token']=JSON.stringify(k)})()"); t.js("document.getElementById('range-long_term').click()"); t.g.wait_for_timeout(900); t.js("document.getElementById('rnext').click()"); t.g.wait_for_timeout(700); s=t.st(); t.js("document.getElementById('rclose').click()"); ck('sign-in revoked while Vinyl is open',s['dlg']=='rec' and 'expired' in s['msg'] and not t.err,(s,t.err))
def return_errors(b):
    for q in({'error':'access_denied'},{'error':'server_error'},{'error':'<img src=x onerror=window.pwn=1>'},{'error':'invalid_scope','code':'X'},{'code':''},{'code':'X'},{}):
        t=T(b,token=False); t.reply=lambda a,q=q:{**q,'state':a['state']}; t.go(); t.js("document.getElementById('save').click()"); t.g.wait_for_timeout(1300); s=t.st(); ok=(s['conn']=='Spotify settings') if q=={'code':'X'} else bool(s['msg']) and not t.toks; ck(f'sign-in returns {q}',ok and not t.err and not t.js('window.pwn') and 'error=' not in s['url'] and 'code=' not in s['url'],(s['msg'],s['url'],t.err))
    t=T(b,token=TOK).go('?error=access_denied&state=x'); s=t.st(); print('INFO forged ?error on a signed-in app ->',s['msg'],'|',s['conn'],'|',s['cap'])
def privacy(b):
    t=T(b,token=False); t.go(); t.js("document.getElementById('save').click()"); t.g.wait_for_timeout(1500)
    for i in('range-long_term','range-short_term','layout-wall','homescreen','record','rclose','t-albums','t-colour','connect'): t.js("document.getElementById('%s').click()"%i); t.g.wait_for_timeout(300)
    ck('hosts',t.hosts()<=OK,t.hosts()-OK); ck('sign-in key goes only to Spotify API',all(v.urlparse(u).netloc=='api.spotify.com' for u,a in t.reqs if a)); ck('no key in any address',not any(x in u for u,_ in t.reqs for x in SECRET)); w=[x for x in SECRET+(t.toks[0]['code_verifier'],'CODE') if x!='AT1' or 1]; ck('no key on page or console',not t.leaks(w),t.leaks(w)); ck('console silent',not [l for l in t.log if 'ERR_' not in l and 'Canvas2D:' not in l],t.log[:4])
    ck('ID is not in the visible page',CID not in t.js("document.body.innerText")); print('INFO Client ID in the address on purpose:',t.st()['url'])
    for e in((401,{}),(403,{}),(500,dict(error='SECRETACC'))):
        t=T(b,token=TOK); t.api=lambda i,q,r:e; t.go(); ck(f'no key shown after {e[0]}',not t.leaks(('SECRETACC','SECRETREF')),t.leaks(('SECRETACC',)))
def next_link(b):
    t=T(b,token=TOK); L=[]
    def a(i,q,r):
        if i==1: r.fulfill(headers=v.CORS,body=json.dumps(dict(items=t.tracks['medium_term'],next='https://evil.example/steal?offset=50')),content_type='application/json'); return 'held'
    t.api=a; t.go(); s=[x for x in t.reqs if 'evil' in x[0]]; ck('a next link to another host never gets the key',not any(k for _,k in s),s); ck('and the albums still show','Your top' in t.st()['cap'],t.st())
def odd_reply(b):
    for nm,body in dict(null='null',empty='{}',noitems='{"items":null,"next":null}',html='<html>',array='[]').items():
        t=T(b); t.api=lambda i,q,r:(r.fulfill(headers=v.CORS,status=200,body=body),'held')[1]; t.go(); s=t.st(); ck('odd reply '+nm,bool(s['msg']) and not s['busy'] and not t.err,(s['msg'],t.err))
def idb_hang(b):
    t=T(b,init="indexedDB.open=function(){return {}}"); t.go(w=5500); s=t.st(); ck('photo database never answers: app still starts','Your top' in s['cap'],s)
    t=T(b,init="indexedDB.open=function(){throw new Error('x')}"); t.go(); ck('photo database throws: app starts','Your top' in t.st()['cap'])
with sync_playwright() as p:
    b=p.chromium.launch()
    for f in(big,heavy_same,same_name,no_images,singles_only,html,links,r429,vinyl_refresh,return_errors,privacy,next_link,odd_reply,idb_hang):
        if only and f.__name__ not in only: continue
        print('--',f.__name__)
        try: f(b)
        except Exception as e: ck(f.__name__+' EXC',False,repr(e)[:500])
        for c in b.contexts: c.close()
    print(sum(map(bool,v.res)),'/',len(v.res))
