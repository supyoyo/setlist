from lib import *
app=sys.argv[1] if len(sys.argv)>1 else hook(APP,D/'out/hz.html')
with ph(app=app) as g:
    bad=[]
    for n in (0,1,2,3,4,5,6,7,9):
        for clk in ('true','false'):
            for l in g.E('LAYOUTS.map(l=>l[0])'):
                for a in ('played','colour'):
                    try: g.E(f"(S.layout='{l}',S.clock={clk},S.arrange='{a}',S.hidden=source.slice({n}).map(a=>a.id),sync(),change(),[...'smlx'].map(s=>{{const t=tiles(W,H,{n},{{...S,size:s}});if(t.some(p=>![p.x,p.y,p.s].every(Number.isFinite)||p.s<=0))throw 'NaN '+s}}))")
                    except Exception as x: bad.append((n,clk,l,a,str(x).split('\n')[0][:120]))
    print(len(bad),bad)
    # real-user path
    g.E("S.hidden=source.slice(1).map(a=>a.id),S.layout='scatter',S.clock=false,sync(),change()"); g.wait_for_timeout(500); t=Touch(g); t.on('#t-albums'); g.wait_for_timeout(800); g.errors.clear(); b=g.locator('[data-k^=h]').first; b.tap(); g.wait_for_timeout(1000); print('hide last album on Home+Scatter:',g.errors,g.check()); g.screenshot(path='out/zero.png'); t.on('#t-layout'); g.wait_for_timeout(600); print(g.errors)
