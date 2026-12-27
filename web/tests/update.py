# A new version appears by itself: a reload right after opening, a message later, and never a loop.
import sys,re,pathlib; sys.path.insert(0,'/home/claude/sleeves/ut')
from harness import phone,HOME
A=pathlib.Path(__file__).resolve().parent.parent/'dist/index.html'; old=A.read_text(); mark=re.search(r'<meta name="version" content="(\w{12})">',old)[1]
new=old.replace(mark,'aaaaaaaaaaaa'); bad=0
def ok(name,v):
    global bad; bad+=not v; print('ok  ' if v else 'BAD ',name)
def serve(g,state):
    def r(x):
        state['n']+=1; k=state['page'](x,state['n']); return x.abort() if k is None else x.fulfill(body=k,content_type='text/html',status=state.get('status',200))
    g.context.route(re.compile(re.escape(HOME)+r'(\?.*)?$'),r)
ver="document.querySelector('meta[name=version]').content"; nav=lambda x:x.request.is_navigation_request()
def msg(g): return g.evaluate("document.getElementById('msg').hidden ? '' : document.getElementById('msgt').textContent")
def run(page,status=200,touch=False,init='',slow=0):
    with phone(linked=True,app=str(A),init=init) as g:
        g.wait_for_timeout(300); quiet=msg(g); s=dict(n=0,page=page,status=status); serve(g,s); g.goto(HOME)
        if touch: g.wait_for_timeout(150); g.touchscreen.tap(200,20)
        g.wait_for_timeout(4500); out=dict(quiet=quiet,ver=g.evaluate(ver),msg=msg(g),n=s['n'],signed=g.evaluate("!!localStorage['sleeves.token']"),errors=g.errors)
        if out['msg'] and page is stale: g.screenshot(path='/tmp/update.png')
        if out['msg'] and page is not loop: g.click('#msgb'); g.wait_for_timeout(2500); out['after']=g.evaluate(ver)
        return out
def stale(x,n): return old if n==1 else new                     # the phone still holds the old page, the server has the new one
def loop(x,n): return old if nav(x) else new                     # the old page keeps coming back
r=run(stale); ok('same version: no message',r['quiet']==''); ok('opening: new version by itself',r['ver']=='aaaaaaaaaaaa' and not r['msg'] and r['signed'] and not r['errors']); print(r)
r=run(stale,touch=True); ok('already touched: asks, then updates',r['msg']=='There is a new version of Setlist.' and r['ver']==mark and r.get('after')=='aaaaaaaaaaaa' and r['signed']); print(r)
r=run(loop); ok('old page keeps coming back: one reload, then a message',r['ver']==mark and r['n']<=4 and 'new version' in r['msg']); print(r)
r=run(lambda x,n: old if nav(x) else None); ok('offline: silent',not r['msg'] and r['ver']==mark and not r['errors'])
r=run(lambda x,n: old if nav(x) else '<h1>Not found</h1>',200); ok('odd answer: silent',not r['msg'] and r['ver']==mark)
print(bad,'problems'); sys.exit(bad>0)
