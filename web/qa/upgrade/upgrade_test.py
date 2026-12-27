"""Upgrade: use an older version, load the new one at the same address in the same browser context, then go back.
usage: upgrade_test.py [new.html]"""
import sys,json,re,itertools,random,pathlib,urllib.parse
sys.path.insert(0,'/home/claude/sleeves/ut')
import harness as h
from playwright.sync_api import sync_playwright
R=h.R; NEW=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else R/'swarm/merge/dist/index.html').read_text()
PREV=(R/'swarm/qa/previous.html').read_text()
OLD=(R/'before-redesign.html').read_text().replace('<script src="covers.js"></script>','<script>\n'+(R/'covers.js').read_text().replace('</script','<\\/script')+'\n</script>')
OUT=pathlib.Path(__file__).parent/'out'; res=[]
def ck(n,ok,ev=''):
    res.append((n,bool(ok))); 
    if not ok: print('FAIL',n,'|',str(ev)[:500])
class P:
    def __init__(s,b,ls=None,html=PREV,tokstatus=200,scheme='light'):
        s.html=html; s.auth=[]; s.toks=[]; s.err=[]; s.hosts=set(); s.log=[]; s.tokstatus=tokstatus
        s.c=b.new_context(viewport={'width':393,'height':760},screen={'width':393,'height':852},is_mobile=True,has_touch=True,device_scale_factor=2,color_scheme=scheme)
        s.c.route('**/*',s.route); s.g=s.c.new_page(); s.hook(s.g)
        if ls is not None:
            s.g.goto(h.HOME+'icon.png'); s.g.evaluate("o=>{for(const k in o)localStorage.setItem('sleeves.'+k,o[k])}",{k:(v if isinstance(v,Raw) else json.dumps(v)) for k,v in ls.items()})
    def hook(s,g):
        g.set_default_timeout(5000); g.on('pageerror',lambda e:s.err.append(str(e))); g.on('console',lambda m:s.log.append(m.text))
    def route(s,r):
        u=r.request.url; s.hosts.add(urllib.parse.urlparse(u).netloc)
        if u.split('?')[0]==h.HOME: return r.fulfill(body=s.html,content_type='text/html')
        if 'authorize' in u: s.auth.append(u)
        if '/api/token' in u:
            s.toks.append(r.request.post_data)
            if s.tokstatus!=200: return r.fulfill(status=s.tokstatus,json={'error':'invalid_grant'},headers=h.CORS)
        if 'me/top/tracks' in u and r.request.method!='OPTIONS' and not re.search('time_range=(short|medium|long)_term',u): return r.fulfill(status=400,json={'error':{'status':400,'message':'Invalid time range'}},headers=h.CORS)
        try: return h.route(r,None)
        except Exception: pass     # the page was closed
    def go(s,html=None,w=900,q=''):
        if html: s.html=html
        s.g.goto(h.HOME+q)
        try: s.g.wait_for_function("()=>{const c=document.getElementById('cap').textContent,m=document.getElementById('msg');return (c&&!/Getting/.test(c)||!m.hidden)&&!document.querySelector('#phone.busy')}",timeout=8000)
        except Exception: pass
        s.g.wait_for_timeout(350); return s
    def js(s,x,*a): return s.g.evaluate(x,*a)
    def st(s): return s.js("""()=>{const $=i=>document.getElementById(i),c=$('cv'),d=c.getContext('2d').getImageData(0,c.height*.3|0,c.width,c.height*.6|0).data;const set=new Set();for(let i=0;i<d.length;i+=4*7919)set.add(d[i]+','+d[i+1]+','+d[i+2]);
      return {cap:$('cap').textContent,msg:$('msg').hidden?'':$('msgt').textContent,conn:$('connect').textContent,save:$('save').textContent,busy:$('phone').classList.contains('busy'),aria:c.getAttribute('aria-label'),colors:set.size,
      checked:[...document.querySelectorAll('input:checked')].map(e=>e.id),undo:$('undo')?.disabled,panes:[...document.querySelectorAll('.pane:not([hidden])')].map(e=>e.id),url:location.href}}""")
    def ls(s,k): return s.js("k=>{try{return JSON.parse(localStorage.getItem('sleeves.'+k))}catch(e){return 'BAD'}}",k)
    def rows(s): s.js("document.getElementById('t-albums').click()"); s.g.wait_for_timeout(300); return s.js("[...document.querySelectorAll('#list li')].filter(l=>l.querySelector('strong')).map(l=>[l.querySelector('strong').textContent,l.className])")
    def click(s,i): s.js("i=>document.getElementById(i).click()",i)
    def done(s): s.c.close()
class Raw(str): pass
TOK={'access':'SECRETACC','refresh':'SECRETREF','until':9e15}; EXP={**TOK,'until':1}
BASE={'client':h.CID,'token':TOK}
def healthy(n,p,own=False,linked=True):
    s=p.st(); ck(n+': no errors',not p.err,p.err); ck(n+': not blank',s['colors']>5,s); ck(n+': idle, no message',not s['busy'] and not s['msg'],s)
    ck(n+': signed in' if linked else n+': signed out',(s['conn']=='Spotify settings')==linked,s['conn']); ck(n+': no new sign-in',not p.auth,p.auth); return s
def scenario(b,seed):
    r=random.Random(seed); p=P(b,BASE,scheme=r.choice(['light','dark'])).go(PREV); n=f'use {seed}'
    lay=['ranked','spotlight','grid','wall','steps','scatter','poster','spiral','shelf','solo'][seed%10]
    p.click('layout-'+lay); p.g.wait_for_timeout(60)
    sizes=p.js("[...document.querySelectorAll('#size input')].map(e=>e.id)")
    if sizes: p.click(sizes[(seed//10)%len(sizes)])
    bg=['deep','light','black','white','own'][seed%7%5]
    if bg=='own': p.js("()=>{const t=document.getElementById('tint');t.value='#3a7d5c';t.dispatchEvent(new Event('input',{bubbles:true}));t.dispatchEvent(new Event('change',{bubbles:true}))}")
    else: p.click('bg-'+bg)
    if seed%2: p.click('homescreen')
    if seed%3==0: p.click('arrange-colour')
    if seed%4==0: p.click('fade')
    if seed%5==0: p.click('singles')
    if seed%3!=1:
        for rng in r.sample(['short_term','medium_term','long_term'],r.choice([1,2,3])):
            p.click('range-'+rng); p.g.wait_for_timeout(250); p.click('t-albums'); p.g.wait_for_timeout(60)
            for _ in range(2): p.js("i=>[...document.querySelectorAll('#list [data-k^=f]')].filter(e=>e.style.visibility!='hidden').at(i)?.click()",r.randrange(1,6))
            p.js("i=>[...document.querySelectorAll('#list [data-k^=h]')][i]?.click()",r.randrange(0,5))
    p.click(['t-layout','t-colour','t-time','t-albums'][seed%4]); p.g.wait_for_timeout(450)
    a=p.st(); sa=p.ls('settings'); tab=p.ls('tab'); 
    p.go(NEW); s=healthy(n+' new',p); sb=p.ls('settings'); ck(n+': settings same',sa==sb,(sa,sb)); ck(n+': tab kept',s['panes']==a['panes'] and p.ls('tab')==tab,(a['panes'],s['panes']))
    skip=lambda l:sorted(x for x in l if not x.startswith('size-')); ck(n+': same choices',skip(s['checked'])==skip(a['checked']),(a['checked'],s['checked'])); ck(n+': token kept',p.ls('token')==TOK and not p.toks)
    ra=p.rows(); p.go(PREV); rb=p.rows(); healthy(n+' back',p); ck(n+': list same in both',ra==rb,(ra[:6],rb[:6])); ck(n+': list has hidden',sum(x[1]=='off' for x in ra)>0 or not sa['hidden'] ,(sa['hidden'],ra[:5]))
    p.go(NEW); ck(n+': home/lock layers',p.js("document.getElementById('phone').classList.contains('ishome')")==(not sa['clock'])); healthy(n+' again',p); p.done()
def photos(b,html,n):
    p=P(b).go(html); from PIL import Image; import io; fs=[]
    for i in range(7): q=io.BytesIO(); Image.effect_noise((300+40*i,500-30*i),80).convert('RGB').point(lambda v,i=i:(v*(i+3)//9)).save(q,'JPEG'); fs.append({'name':f'{i}.jpg','mimeType':'image/jpeg','buffer':q.getvalue()})
    p.g.set_input_files('#pick',fs); p.g.wait_for_timeout(1500); p.click('t-albums'); p.g.wait_for_timeout(600); p.js("[...document.querySelectorAll('#list [data-k^=f]')].at(3).click()"); p.js("document.querySelectorAll('#list [data-k^=h]')[2].click()"); a=p.rows()
    p.go(NEW); healthy(n+' photos',p,linked=False); rb=p.rows(); ck(n+' photos: kept with order and hidden',len(a)==7 and a==rb,(a,rb))
    ck(n+' photos: in database',p.js("new Promise(r=>{const o=indexedDB.open('setlist',1);o.onsuccess=()=>{const q=o.result.transaction('own').objectStore('own').getAll();q.onsuccess=()=>{r(q.result.length);o.result.close()}}})")==7)
    p.click('record'); p.g.wait_for_timeout(400); ck(n+' photos: vinyl',p.js("document.getElementById('rec').open && document.getElementById('ropen').hidden && !document.getElementById('rcount').hidden")); p.click('rclose')
    # connect with photos in place, then go on
    p.go(PREV if html==PREV else html); ck(n+' photos: back',p.rows()==a and not p.err,(p.rows(),p.err)); p.done()
def signin_states(b):
    p=P(b,{**BASE,'token':EXP,'settings':{'hidden':[],'layout':'grid'}}).go(NEW); healthy('expired token',p); ck('expired token renewed once',len(p.toks)==1 and p.ls('token')['refresh']=='r',p.toks); p.done()
    p=P(b,{**BASE,'token':EXP},tokstatus=400).go(PREV); p.done()
    X={'layout':'wall','hidden':['x|y'],'order':{'long_term':['q|z']},'range':'long_term'}
    p=P(b,{**BASE,'token':EXP,'settings':X},tokstatus=400).go(NEW); s=p.st(); k=p.ls('settings'); ck('revoked: asks to connect, keeps choices','expired' in s['msg'] and k['hidden']==['x|y'] and k['order']==X['order'] and not p.err and s['colors']>5,(s,k))
    p.tokstatus=200; p.click('msgb'); p.g.wait_for_timeout(500); p.g.click('#agree'); p.g.wait_for_timeout(900); healthy_url=p.st(); k=p.ls('settings'); ck('revoked: reconnect keeps choices',healthy_url['conn']=='Spotify settings' and k['hidden']==['x|y'] and k['order']==X['order'],(healthy_url,k)); p.done()
    # sign-in started in the previous version, comes back to the new one
    p=P(b,{'client':h.CID}).go(PREV); p.click('save'); p.g.wait_for_timeout(500); p.html=NEW; p.g.click('#agree'); p.g.wait_for_timeout(1000); s=p.st(); ck('sign-in begun in previous finishes in new',s['conn']=='Spotify settings' and not s['msg'] and not p.err and 'code=' not in s['url'],s); p.done()
    p=P(b,{'client':h.CID}).go(PREV); p.click('save'); p.g.wait_for_timeout(500); p.go(NEW); s=p.st(); ck('unfinished sign-in explained',"isn't connected yet" in s['msg'] and s['colors']>5 and not p.err,s); p.click('msgb'); p.g.wait_for_timeout(200); ck('unfinished: setup opens',p.js("document.getElementById('setup').open")); p.go(NEW); ck('unfinished: told once',not p.st()['msg'],p.st()); p.done()
    p=P(b,{'step':2}).go(PREV,q=''); p.go(NEW); p.click('save'); p.g.wait_for_timeout(100); ck('setup resumes at step 2',p.js("!document.getElementById('st2').hidden")); p.done()
def two_tabs(b):
    p=P(b,BASE).go(PREV); g2=p.c.new_page(); p.hook(g2); p.html=NEW; g2.goto(h.HOME); g2.wait_for_timeout(900)
    g2.evaluate("document.getElementById('layout-record').click()"); p.g.wait_for_timeout(100); p.click('layout-grid'); p.g.wait_for_timeout(200); g2.reload(); g2.wait_for_timeout(900); ck('two tabs open',not p.err and g2.evaluate("document.getElementById('layout-grid').checked"),p.err); p.done()
def old_photo_debug(b): pass
def back_from_new(b):
    for lay in ('record','solo','steps'):
        p=P(b,BASE).go(NEW); p.click('layout-'+lay); p.click('homescreen'); p.click('record'); p.g.wait_for_timeout(500); p.click('rclose'); p.g.wait_for_timeout(300); a=p.rows(); p.go(PREV); s=healthy('back with '+lay,p); ck('back with '+lay+' list',a==p.rows()); ck('back layout',('layout-'+('ranked' if lay=='record' else lay)) in s['checked'],s['checked']); p.go(NEW); healthy('forward with '+lay,p); p.done()
def much_older(b):
    for i,(lay,size,bg,clock,rng) in enumerate(itertools.product(['ranked','wall','grid','spotlight'],['l','m','s'],['deep','light','black','white'],[True,False],['medium_term'])):
        if i%5: continue
        p=P(b,BASE,html=OLD).go(OLD,w=700); p.click('layout-'+lay); p.click('size-'+size); p.click('bg-'+bg)
        if not clock: p.click('clock')
        p.click('t-albums') if p.js("!!document.getElementById('t-albums')") else None
        p.g.wait_for_timeout(100); fs=p.js("document.querySelectorAll('#list button').length"); 
        p.js("()=>{const l=[...document.querySelectorAll('#list li')];l[4].querySelectorAll('button')[0].click()}"); p.g.wait_for_timeout(80); p.js("()=>{const l=[...document.querySelectorAll('#list li')];l[2].querySelectorAll('button')[1].click()}"); p.g.wait_for_timeout(80)
        o=p.ls('settings'); errs=list(p.err); p.err.clear(); p.go(NEW); n=f'older {lay} {size} {bg} {clock}'; s=healthy(n,p); k=p.ls('settings'); 
        ck(n+': order moved over',o['pins'] and k['pins']==[] and k['order'].get('medium_term')==o['pins'],(o,k)); ck(n+': hidden kept',o['hidden'] and k['hidden']==o['hidden'],(o,k)); ck(n+': look kept',all(k[x]==o[x] for x in('layout','size','bg','clock','arrange','range')),(o,k)); ck(n+': old itself ran',not errs,errs)
        row=p.rows(); ck(n+': pinned first',o['pins'][0].split('|')[0]==re.sub(r'\s*\(.*','',row[0][0].lower()) or row[0][0].lower().startswith(o['pins'][0].split('|')[0]),(o['pins'],row[0])); p.done()
BAD={ 'null':None,'string':'hello','number':42,'array':[1,2,3],'empty':{},'true':True,
 'hidden null':{'hidden':None},'hidden string':{'hidden':'abc'},'hidden object':{'hidden':{'a':1}},'hidden mixed':{'hidden':[None,1,{},'x|y']},'pins null':{'pins':None},'pins string':{'pins':'abc'},'pins object':{'pins':{}},
 'order null':{'order':None},'order array':{'order':[1]},'order string':{'order':'x'},'order entry string':{'order':{'medium_term':'abc','sample':'abc'}},'order entry object':{'order':{'medium_term':{'a':1},'sample':{'a':1}}},'order entry number':{'order':{'medium_term':5,'sample':5}},
 'unknown layout':{'layout':'hologram'},'layout number':{'layout':7},'layout null':{'layout':None},'layout proto':{'layout':'constructor'},'unknown size':{'size':'xxl'},'size null':{'size':None,'layout':'grid'},'size number':{'size':3,'layout':'grid'},'size empty':{'size':'','layout':'grid'},
 'unknown range':{'range':'decade'},'range null':{'range':None},'range object':{'range':{}},'unknown bg':{'bg':'plaid'},'bg null':{'bg':None},'bg object':{'bg':{}},'bg proto':{'bg':'constructor'},'own no tint':{'bg':'own'},'tint bad':{'bg':'own','tint':'red'},'tint number':{'bg':'own','tint':123},'tint null':{'bg':'own','tint':None},'tint object':{'bg':'own','tint':{}},'tint html':{'bg':'own','tint':'"><img src=x onerror=window.pwn=1>'},
 'clock string':{'clock':'yes'},'clock null':{'clock':None},'arrange unknown':{'arrange':'mood'},'arrange null':{'arrange':None},'singles string':{'singles':'no'},'fade null':{'fade':None},
 'future':{'v':9,'layout':'ranked','widgets':[{'id':1}],'theme':{'a':1},'bg':'aurora','size':'xxl'},'huge':{'hidden':[f'h{i}|a' for i in range(60000)],'order':{'medium_term':[f'o{i}|b' for i in range(60000)],'sample':[f'o{i}|b' for i in range(20000)]},'pins':[]},'huge pins':{'pins':[f'o{i}|b' for i in range(50000)]},'raw':Raw('{"layout":"grid","hid'),'raw empty':Raw('')}
def damaged(b,html,tag,quiet=False):
    bad=[]
    for linked in (True,False):
        for n,v in BAD.items():
            p=P(b,{**(BASE if linked else {}),'settings':v}); p.g.wait_for_timeout(0); 
            import time; t=time.time(); p.go(html,w=1300 if 'huge' in n else 800); s=p.st(); bugs=[]
            if p.err: bugs.append('errors '+str(p.err[:2]))
            if s['colors']<=5: bugs.append('blank')
            if s['busy']: bugs.append('stuck busy')
            if s['msg']: bugs.append('message: '+s['msg'])
            if not any(x.startswith('layout-') for x in s['checked']) or not any(x.startswith('range-') for x in s['checked']): bugs.append('no choice shown')
            # still usable: change things, open vinyl, hide, order
            try:
                p.js("()=>{for(const i of ['layout-wall','bg-light','homescreen','clock','arrange-colour','arrange-played','t-albums'])document.getElementById(i).click()}"); p.g.wait_for_timeout(60)
                p.js("()=>{[...document.querySelectorAll('#list [data-k^=f]')].at(3).click();document.querySelectorAll('#list [data-k^=h]')[1].click()}"); p.click('range-long_term'); p.g.wait_for_timeout(200)
                if html==NEW: p.click('record'); p.g.wait_for_timeout(60); p.click('rclose')
                p.go(html,w=700); s2=p.st()
                if s2['msg'] or s2['colors']<=5: bugs.append('broken after use and reload: '+s2['msg'])
            except Exception as e: bugs.append('use failed: '+str(e).split('\n')[0][:120])
            if p.js("!!window.pwn"): bugs.append('SCRIPT RAN')
            if p.err and not bugs: bugs.append('errors in use '+str(p.err[:2]))
            if bugs: bad.append((n,linked)); print(' ',tag,'damaged',n,'linked' if linked else 'signed out',bugs) if not quiet else 0
            if html==NEW: ck(f'{tag} damaged {n} linked={linked}',not bugs,bugs)
            p.done()
    print(tag,'damaged settings that break:',len(bad),'of',2*len(BAD))
def damaged_other(b):
    for n,ls in {'token string':{'token':'abc'},'token empty':{'token':{}},'token array':{'token':[]},'token no refresh':{'token':{'access':'t','until':9e15}},'token until text':{'token':{**TOK,'until':'soon'}},'client number':{'client':123,'token':TOK},'client object':{'client':{'a':1}},'pkce string':{'pkce':'x'},'tab number':{'tab':5},'tab null':{'tab':None},'tab unknown':{'tab':'widgets'},'step 9':{'step':9},'step text':{'step':'x'},'peeked':{'peeked':{}}}.items():
        for status in (200,400):
            p=P(b,ls,tokstatus=status).go(NEW); s=p.st(); ck(f'damaged {n} ({status}): page alive',not p.err and s['colors']>5 and not s['busy'],(s,p.err)); 
            if s['conn']!='Spotify settings':
                p.js("()=>{if(!document.getElementById('msg').hidden)document.getElementById('msgb').click();else document.getElementById('save').click()}"); p.g.wait_for_timeout(500)
                ok=('authorize' in p.g.url) or p.js("document.getElementById('setup')?.open && [1,2,3].some(i=>!document.getElementById('st'+i).hidden)"); ck(f'damaged {n} ({status}): can connect',ok,p.g.url)
            p.done()
if __name__=='__main__':
    only=sys.argv[2:]
    with sync_playwright() as pw:
        b=pw.chromium.launch(); on=lambda x:not only or x in only
        if on('use'):
            for i in range(70):
                try: scenario(b,i)
                except Exception as e: ck(f'use {i} EXC',False,e)
        for nm,f in dict(photos=lambda:(photos(b,PREV,'previous'),photos(b,OLD,'older')),signin=lambda:signin_states(b),tabs=lambda:two_tabs(b),back=lambda:back_from_new(b),older=lambda:much_older(b),other=lambda:damaged_other(b),damaged=lambda:damaged(b,NEW,'new'),damagedprev=lambda:damaged(b,PREV,'previous',True)).items():
            if on(nm):
                try: f()
                except Exception as e: ck(nm+' EXC',False,repr(e))
                for c in b.contexts: c.close()
                print('--',nm)
    print(sum(o for _,o in res),'/',len(res))
