# Friend's crates by link, themed and earlier crates, the lifted record, and the "new" badge
import sys,pathlib,json,base64; sys.path.insert(0,'/home/claude/sleeves/ut')
import harness; from harness import phone
from PIL import Image
A='/home/claude/setlist-work/web/dist/index.html'; bad=0; f=[]
def ok(n,c,x=''):
    global bad; bad+=not c; print('ok  ' if c else 'FAIL',n,x if not c else '')
h=pathlib.Path(A).read_text(); i=h.rindex('\n}\n</script>'); T='/tmp/cs.html'
pathlib.Path(T).write_text(h[:i]+'\nObject.assign(window,{crate,inCrate,usable,S_:S,art,draw,packCrate,takeCrate,lent,store,noteMonth,thisMonth,digging,got_:()=>got});\n'+h[i:])
SH="window.S=[];window.U=[];navigator.canShare=()=>true;navigator.share=async d=>{if(d.url)U.push(d.url);else S.push(d.files.length)}"
HOME=harness.HOME; pathlib.Path('/tmp/pic').mkdir(exist_ok=True)
def snap(g,n): p=f'/tmp/pic/cs_{n}.png'; g.screenshot(path=p); f.append(p)
def go(g,s,w=700): g.evaluate("s=>document.querySelector(s).click()",s); g.wait_for_timeout(w)
def pick(g,v): g.locator('#from').select_option(v); g.wait_for_timeout(900)
def made(g): g.wait_for_function("!document.querySelector('#crategive').disabled",timeout=60000); g.wait_for_timeout(500)
link=''
for sz,sch in(((393,852),'light'),((375,667),'dark')):
    with phone(linked=True,app=T,size=sz,scheme=sch,init=SH) as g:
        go(g,'#layout-crate',2500); snap(g,f'{sz[0]}_top')
        ids=lambda:g.evaluate('inCrate(S_).map(a=>a.id)'); top=ids()
        for t,label in(('dark','Dark covers'),('warm','Warm covers'),('cool','Cool covers')):
            pick(g,t); r=ids(); ok(f'{sz} {t}: twelve different albums, not the usual ones',len(set(r))==12 and set(r)!=set(top) and g.inner_text('#fromname')==label,r)
            if t!='warm': snap(g,f'{sz[0]}_{t}')
        l=g.evaluate("(()=>{const l=k=>{S_.from=k;const a=inCrate(S_).map(a=>art.get(a.id).light);return a.reduce((x,y)=>x+y)/a.length};return [l('dark'),l('top')]})()"); ok(f'{sz} dark is darker',l[0]<l[1]-.08,l)
        pick(g,'top')
        # lifted record: on screen while it moves, gone after, right album, taps never lost
        g.evaluate("document.querySelector('#cv').click()"); g.wait_for_timeout(330); on=g.locator('#digs').count(); snap(g,f'{sz[0]}_lift'); g.wait_for_timeout(900); ok(f'{sz} record lifts, then clears away',on==1 and g.locator('#digs').count()==0)
        a=g.evaluate('crate.at')
        for k in range(5): g.evaluate("()=>{const c=document.querySelector('#cv');c.tapped=undefined;c.dispatchEvent(new MouseEvent('click',{bubbles:true}))}"); g.wait_for_timeout(120)
        g.wait_for_timeout(900); n=g.evaluate('crate.at'); ok(f'{sz} fast taps leave nothing behind',g.locator('#digs').count()==0 and n>a,(a,n))
        # badge
        ok(f'{sz} no badge before the first save',not g.evaluate("document.querySelector('#saveboth').dataset.new"))
        go(g,'#saveboth'); made(g); snap(g,f'{sz[0]}_sheet'); g.locator('#crategive').tap(); g.wait_for_timeout(700); ok(f'{sz} no badge right after saving',not g.evaluate("document.querySelector('#saveboth').dataset.new") and g.evaluate("store.get('saved')[12].length")==12)
        g.locator('#cratesend').tap(); g.wait_for_timeout(300); link=g.evaluate('U.at(-1)'); ok(f'{sz} link holds no Client ID or sign-in',link.startswith(HOME+'#crate=') and harness.CID not in link and '?' not in link,link[:80]); ok(f'{sz} link length',len(link)<4000,len(link))
        g.evaluate("navigator.clipboard.writeText=async t=>{window.CLIP=t}"); g.locator('#luck summary').tap(); g.wait_for_timeout(300); g.locator('#luckcopy').tap(); g.wait_for_timeout(200); r=g.evaluate('CLIP').split('\n'); ok(f'{sz} copies twelve album links',len(set(r))==12 and all(x.startswith('https://open.spotify.com/album/') for x in r) and 'Copied 12' in g.inner_text('#luckcopy'),r[:2]); g.evaluate("document.querySelector('#luck').scrollIntoView()"); g.wait_for_timeout(200); snap(g,f'{sz[0]}_luck')
        go(g,'#crate [data-close]'); g.evaluate("()=>{const s=store.get('saved');s[12]=[...s[12].slice(0,9),'a','b','c'];store.set('saved',s);draw()}"); ok(f'{sz} badge counts what is new',g.evaluate("document.querySelector('#saveboth').dataset.new")=='3 new'); snap(g,f'{sz[0]}_badge')
        # months
        m=g.evaluate("store.get('months')"); ok(f'{sz} this month is noted',list(m)==[g.evaluate('thisMonth()')] and len(list(m.values())[0])==12,m and list(m)); ok(f'{sz} but not offered yet','m:' not in str(g.evaluate("[...document.querySelectorAll('#from option')].map(o=>o.value)")))
        g.evaluate("()=>{const m=store.get('months');m['2026-10']=Object.values(m)[0].slice(0,8);store.set('months',m);draw()}"); pick(g,'m:2026-10'); g.wait_for_timeout(900); ok(f'{sz} an earlier month can be opened',g.inner_text('#fromname')=='October 2026' and g.evaluate('inCrate(S_).length')==8,g.inner_text('#fromname')); snap(g,f'{sz[0]}_month')
        go(g,'#homescreen'); snap(g,f'{sz[0]}_home'); go(g,'#clock'); ok(f'{sz} no errors',not g.errors,g.errors)
# a friend with nothing set up opens the link
HOME0=harness.HOME
def visit(url,init=SH,**k):
    import contextlib
    return phone(app=T,init=init+f";if(!sessionStorage.v){{sessionStorage.v=1;history.replaceState(null,'',{json.dumps(url)})}}",**k)
for sz,sch in(((393,852),'light'),((375,667),'dark')):
    with visit(link,size=sz,scheme=sch) as g:
        g.wait_for_timeout(1500); snap(g,f'{sz[0]}_friend'); ok(f'{sz} friend sees the crate',g.evaluate('inCrate(S_).length')==12 and g.evaluate("S_.from").startswith('f:') and 'of 12' in g.inner_text('#cap') and 'Samples' not in g.inner_text('#cap'),g.inner_text('#cap'))
        ok(f'{sz} link is cleared from the address',g.evaluate('location.hash')==''); ok(f'{sz} can save without signing in',g.inner_text('#save')=='Save wallpaper' and g.locator('#saveboth').is_visible() and g.inner_text('#saveboth').startswith('Save crate'))
        go(g,'#saveboth'); made(g); ok(f'{sz} sheet says whose it is',g.inner_text('#crateh')=='Your friend’s crate'); g.locator('#crategive').tap(); g.wait_for_timeout(700); ok(f'{sz} friend saves twelve',g.evaluate('S.at(-1)')==12); go(g,'#crate [data-close]')
        go(g,'#save',1500); ok(f'{sz} and one picture',g.evaluate('S.at(-1)')==1); go(g,'#saved [data-close]'); go(g,'#layout-grid'); ok(f'{sz} other layouts still ask to connect',g.inner_text('#save')=='Connect Spotify'); go(g,'#layout-crate'); pick(g,'top'); ok(f'{sz} samples are back','Samples' in g.inner_text('#cap')); ok(f'{sz} friend no errors',not g.errors,g.errors)
# pasted by hand, and links that are broken or hostile
E=lambda o:base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
with phone(linked=True,app=T,init=SH) as g:
    go(g,'#layout-crate',2000); pick(g,'add'); g.locator('#cratelink').fill('https://example.com/nope'); g.wait_for_timeout(600); g.locator('#addgo').tap(); g.wait_for_timeout(300); ok('a wrong link is explained','isn’t a crate link' in g.inner_text('#addnote')); snap(g,'add'); g.locator('#cratelink').fill('look at this '+link); g.locator('#addgo').tap(); g.wait_for_timeout(1500); ok('a pasted link opens',g.evaluate("S_.from").startswith('f:') and not g.locator('#addcrate').is_visible()); ok('still signed in',g.inner_text('#connect')=='Spotify settings' and g.locator('#connect').is_visible())
    g.reload(); g.wait_for_timeout(2500); ok('the friend’s crate is still there after closing the app',g.evaluate("S_.from").startswith('f:') and 'of 12' in g.inner_text('#cap'),g.inner_text('#cap')); ok('paste no errors',not g.errors,g.errors)
real=harness.route
harness.route=lambda r,app: r.fulfill(status=404,headers=harness.CORS) if 'abcd1234' in r.request.url else real(r,app)
evil=[['x"onerror=1','a'*8,'n','a'],['good1','../../evil','n','a'],['good2','abcd1234','<img src=x onerror=window.pwn=1>','<b>x</b>'],[1,2,3,4],None,'str',{'a':1}]
for n,t in(('hostile rows',E(evil)),('not json','A'*60),('empty list',E([])+'A'*30),('a number',E(12345678901234567890123)),('huge name',E([['good3','abcd1234','z'*4000,'y'*2000]]))):
    with visit(HOME0+'#crate='+t) as g:
        g.wait_for_timeout(900); r=g.evaluate("(store.get('friends')||[]).flatMap(f=>f.rows)"); ok(n+': safe',not g.errors and not g.evaluate('window.pwn') and all(len(x[2])<=90 and '/' not in x[1] and '"' not in x[0] for x in r) and g.locator('#cv').is_visible(),(g.errors,r))
        if n=='hostile rows': ok('only the well formed row is kept',[x[0] for x in r]==['good2'],r)
w,hh=236,512; o=Image.new('RGB',(9*(w+6),((len(f)+8)//9)*(hh+6)),'#777')
for i,p in enumerate(f): m=Image.open(p).convert('RGB'); m.thumbnail((w,hh)); o.paste(m,(i%9*(w+6),i//9*(hh+6)))
o.save('/tmp/pic/crates.png'); print('problems',bad)
