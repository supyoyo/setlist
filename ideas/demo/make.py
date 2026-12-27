# Wraps the real app in a phone you can use: same code, same pictures, with a Lock Screen, Home Screen and the app itself
import pathlib
s=pathlib.Path('/home/claude/setlist-work/web/dist/index.html').read_text()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:60]); s=s.replace(a,b)
R("const KEY = 'sleeves.';","const KEY = 'demo.';")
R('<title>Setlist</title>','<title>Setlist on your phone</title>')
i=s.index('<meta name="claude:search"'); j=s.index('>',i)
s=s[:i]+'<meta name="claude:search" content="An interactive phone running the real Setlist app with made-up albums. Tap the Lock Screen to switch albums, swipe up to unlock, see the matching Home Screen, open the app and change the layout, then lock the phone again."'+s[j:]
css='''
#demo{position:fixed;inset:0;z-index:5;background:var(--bg0,#14171f);display:grid;grid-template-rows:minmax(0,1fr) auto;gap:10px;padding:calc(10px + env(safe-area-inset-top)) 12px calc(12px + env(safe-area-inset-bottom));color:#fff;background:oklch(.2 .02 var(--h,260))}
#demo[hidden]{display:none}#dbox{container-type:size;display:grid;place-items:center;min-height:0;touch-action:none}
#demo .phone{overflow:hidden}#demo #ring{display:none}
#dbar{display:flex;gap:8px;justify-content:center;max-width:560px;width:100%;margin:auto}#dbar button,#dbar label{position:relative;flex:1 1 auto;min-height:46px;border-radius:16px;background:rgb(255 255 255/.13);color:#fff;font:600 14px/1.15 "Instrument Sans",system-ui,sans-serif;display:grid;place-items:center;padding:0 10px;text-align:center}
#dbar [aria-pressed=true]{background:#fff;color:#14171f}#dbar select{position:absolute;inset:0;width:100%;height:100%;opacity:0;font-size:16px;color:#000}#dbar button[hidden]{display:none}#dbar :focus-visible,#dbar label:focus-within{outline:3px solid #fff;outline-offset:2px}
#dtip{text-align:center;font:500 14px/20px "Instrument Sans",system-ui,sans-serif;min-height:20px;margin:0}
#curtain,#dark{position:absolute;inset:0;pointer-events:none;border-radius:inherit;overflow:hidden}#curtain canvas{position:absolute;inset:0;width:100%;height:100%}#dark{background:#000;opacity:0;transition:opacity .22s}#dark.on{opacity:1}
.alert{position:absolute;left:3.6%;right:3.6%;height:8.2%;border-radius:5.6cqw;background:rgb(235 238 244/.74);-webkit-backdrop-filter:blur(6cqw) saturate(1.4);backdrop-filter:blur(6cqw) saturate(1.4);color:#15171d;display:grid;grid-template-columns:10.2cqw 1fr;gap:0 2.8cqw;align-content:center;padding:0 3.6cqw;font:500 3.6cqw/1.3 -apple-system,system-ui,sans-serif;text-align:left}.alert u{grid-row:1/3;width:10.2cqw;height:10.2cqw;border-radius:2.5cqw;align-self:center}
.lock:not(.alerts) .alert{display:none}.ishome .alert{opacity:0}
#dapp{position:absolute;display:grid;place-items:center;aspect-ratio:1;border-radius:24%;translate:-50% 0;background:#f3efe6;color:#14171f;z-index:1}#dapp svg{width:72%;height:72%}#phone:not(.ishome) #dapp{display:none}
#dhome{position:fixed;z-index:4;top:calc(14px + env(safe-area-inset-top));right:16px;min-height:44px;padding:0 16px;border-radius:22px;background:var(--ink);color:var(--panel);font-weight:600;font-size:14px}#demo:not([hidden])~#dhome,#phonebox #dapp{display:none!important}#connect{visibility:hidden}
@media(max-width:359px){#dbar button,#dbar label{font-size:13px;padding:0 6px}}
</style>'''
k=s.index('</style>'); s=s[:k]+css+s[k+8:]
R('<div class="app">','''<div id="demo"><div id="dbox"></div><p id="dtip" role="status"></p><div id="dbar">
 <label><span><span id="dname">Crate</span> <svg viewBox="0 0 10 6" width="10" height="6" aria-hidden="true" style="vertical-align:middle;margin-left:3px"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span><select id="dlay" aria-label="Layout"></select></label>
 <button id="dlook" aria-pressed="false">Shelves</button><button id="dnote" aria-pressed="false">Alerts</button><button id="dlock">Unlock</button></div></div>
<button id="dhome">Back to phone</button>
<div class="app">''')
js='''
/* ---------- Demo: the phone ---------- */
{ const phone = $('phone'), lock = phone.querySelector('.lock'), dark = make('div',null,{id:'dark'}); phone.append(dark); let moving = false, told = {};
  for (const [n,t,c,b] of [['Messages','Are we still on for tonight?','#3f7a58','23.2%'],['Calendar','Dinner at 7:30','#c8452f','14%']]) { const a = make('div',null,{className:'alert'}); const u = make('u'); u.style.background = c; a.append(u,make('b',n),make('span',t)); a.style.bottom = b; lock.append(a) }
  const app = make('button',null,{id:'dapp',innerHTML:'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10.5" fill="#14171f"/><circle cx="12" cy="12" r="7.4" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width=".6"/><circle cx="12" cy="12" r="4" fill="#ee4b2b"/><circle cx="12" cy="12" r=".8" fill="#14171f"/></svg>'}); app.setAttribute('aria-label','Open Setlist'); phone.append(app);
  const place = () => { const tray = [...$('home').querySelectorAll('i')].slice(-4)[0]; if (tray) for (const k of ['left','top','bottom','width']) app.style[k] = tray.style[k] };
  const tip = () => { const l = LAYOUTS.find(l=>l[0]===S.layout)[1];
    $('dtip').textContent = S.clock ? isCrate(S.layout) ? 'Tap to switch albums. Swipe up to unlock.' : 'Swipe up to unlock.' : 'Tap the record in the dock to open Setlist.';
    $('dname').textContent = l; $('dlay').value = S.layout; $('dlook').hidden = S.clock ? S.layout!=='crate' : !isCrate(S.layout); $('dlook').textContent = S.clock ? 'Color' : 'Shelves'; $('dlook').setAttribute('aria-pressed',!!(S.clock ? S.follow : S.shelves)); $('dlook').setAttribute('aria-label',S.clock ? 'Background color changes with each album' : 'Shelves'); $('dnote').hidden = !S.clock; $('dnote').setAttribute('aria-pressed',lock.classList.contains('alerts')); $('dlock').textContent = S.clock ? 'Unlock' : 'Lock' };
  const show = isLock => { S.clock = isLock; sel = null; sync(); keep(); draw(); place(); tip() };
  const unlock = () => { if (moving || !S.clock) return; moving = true;
    const c = make('div',null,{id:'curtain'}), k = make('canvas'), l = lock.cloneNode(true); k.width = cv.width>>1; k.height = cv.height>>1; k.getContext('2d').drawImage(cv,0,0,k.width,k.height); l.querySelectorAll('[id]').forEach(e=>e.removeAttribute('id')); l.style.transition = 'none'; l.style.color = getComputedStyle(lock).color; c.append(k,l); phone.insertBefore(c,dark);
    lock.style.transition = $('home').style.transition = 'none'; show(false);
    const done = () => { c.remove(); lock.style.transition = $('home').style.transition = ''; moving = false };
    if (still.matches) return done(); $('home').animate([{scale:.86,opacity:.2},{scale:1,opacity:1}],{duration:460,easing:'cubic-bezier(.2,.8,.2,1)'});
    c.animate([{translate:'0 0'},{translate:'0 -102%'}],{duration:430,easing:'cubic-bezier(.35,.1,.2,1)',fill:'forwards'}).onfinish = done };
  const relock = () => { if (moving || S.clock) return; moving = true; dark.classList.add('on'); setTimeout(()=>{ show(true); setTimeout(()=>{ dark.classList.remove('on'); moving = false },260) },260) };
  crate.plain = true;      /* the phone's own Lock Screen has no lift animation; the app does */
  const open = on => { crate.plain = !on; $('demo').hidden = on; (on ? $('phonebox') : $('dbox')).append(phone); if (!on) { show(S.clock) } else { draw(); tab('layout'); reveal('layout-'+S.layout) } };
  let y0, x0, t0; const box = $('dbox');
  box.addEventListener('pointerdown',e=>{ x0 = e.clientX; y0 = e.clientY; t0 = 1 });
  addEventListener('pointerup',e=>{ if (!t0 || $('demo').hidden) return; t0 = 0; const dx = e.clientX-x0, dy = e.clientY-y0; if (dy<-45 && Math.abs(dy)>Math.abs(dx)) { box.swiped = Date.now(); unlock() } else if (dy>70 && dy>Math.abs(dx) && !S.clock) { box.swiped = Date.now(); relock() } else if (Math.hypot(dx,dy)>14) box.swiped = Date.now() });
  box.addEventListener('click',e=>{ e.stopPropagation(); if (moving || Date.now()-(box.swiped||0)<300) return; if (e.target.closest('#dapp')) return open(true); if (S.clock && isCrate(S.layout) && phone.contains(e.target)) flip() },true);
  $('dlay').innerHTML = LAYOUTS.map(([v,l])=>`<option value="${v}">${l}</option>`).join(''); $('dlay').onchange = e => { S.layout = e.target.value; show(S.clock) };
  $('dlook').onclick = () => { if (S.clock) S.follow = !S.follow; else S.shelves = !S.shelves; show(S.clock) }; $('dnote').onclick = () => { lock.classList.toggle('alerts'); tip() }; $('dlock').onclick = () => S.clock ? unlock() : relock(); $('dhome').onclick = () => { document.querySelectorAll('dialog[open]').forEach(d=>d.close()); open(false) };
  if (!store.get('begun')) { store.set('begun',1); S.layout = 'crate'; S.clock = true }
  $('dbox').append(phone); sync(); tip(); const ready = setInterval(()=>{ if (source.length) { clearInterval(ready); show(S.clock) } },80);
}
'''
i=s.rindex('\n}\n</script>'); s=s[:i]+js+s[i:]
pathlib.Path('/home/claude/sleeves/demo/index.html').write_text(s)
