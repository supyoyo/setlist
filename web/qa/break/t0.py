from lib import *
with ph() as g:
    print(g.errors,g.check(),g.E('[W,H,usable().length,source.length]'),g.evaluate('({i:__leak.int.size,l:__leak.lis})'))
    g.screenshot(path='out/a.png')
    for r in ('short_term','long_term'):
        g.E(f"S.range='{r}',load()"); g.wait_for_timeout(1500); print(r,g.E('usable().length'),g.check())
with ph(linked=False) as g:
    print(g.errors,g.check(),g.E('[W,H,usable().length,source.length]'))
