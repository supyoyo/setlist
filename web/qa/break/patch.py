"""Usage: python3 patch.py FILE   (index.src.html or a built index.html). Each replacement must match exactly once."""
import sys,pathlib
P=[
# 1 Home + Grid, Wall, Scatter, Record or Solo with no albums to show threw an error
("function tiles(W,H,n,o){\n  if (o.clock)","function tiles(W,H,n,o){\n  if (!n) return [];\n  if (o.clock)"),
# 2 covers all downloaded at once with 6 s each, so a slow phone signal got none of them
("    await Promise.all(pool.map(loadArt));\n",
 "    const queue = [...pool];           // eight at a time, best first; a line that stops after two misses is not waited on\n"
 "    await Promise.all(Array.from({length:8}, async()=>{ for (let a, miss=0; miss<2 && me===run && (a=queue.shift());) { await loadArt(a); if (!art.has(a.id)) miss++ } }));\n"),
("no('slow'); im.src='' }, 6000);","no('slow'); im.src='' }, 15000);"),
# 3 leaving the app while the share sheet is open redraws and drops the picture being saved
("  blob ??= await new Promise(r=>cv.toBlob(r,'image/png'));\n  if (!blob) return say(","  const pic = showSaved.pic = blob ?? await new Promise(r=>cv.toBlob(r,'image/png'));\n  if (!pic) return say("),
("new File([blob],'setlist","new File([pic],'setlist"),
("data:blob})","data:pic})"),
("a.href=URL.createObjectURL(blob)","a.href=URL.createObjectURL(pic)"),
("savedUrl = URL.createObjectURL(blob)","savedUrl = URL.createObjectURL(showSaved.pic)"),
# 4 double taps
("$('full').prepend($('phone')); $('full').showModal() };","$('full').prepend($('phone')); $('full').showModal(); settle($('full')) };"),
("document.querySelectorAll('[data-step]').forEach(","document.querySelectorAll('dialog').forEach(d=>d.addEventListener('close',()=>settle(document.querySelector('.app'))));\ndocument.querySelectorAll('[data-step]').forEach("),
("if (id && !sel) settle($('edit'));","if (id || sel) settle($('edit').parentElement);"),
("() => { fn(); sel = null; sync();","() => { fn(); settle($('edit').parentElement); sel = null; sync();"),
("if (Date.now()-opened < 500) return e.preventDefault()","if (Date.now()-opened-(performance.now()-e.timeStamp) < 500) return e.preventDefault()"),
# 5 placeholders stay until the first albums arrive
("function draw(fade){\n","function draw(fade){\n  if (!source.length && $('phone').classList.contains('wait')) return skeleton();\n"),
# 6 wake lock
("if (view.open) lamp = l; else l?.release()","if (view.open && (!lamp || lamp.released)) lamp = l; else l?.release()"),
# 7 show the new picture first, then the eleven small ones, one per frame
("""  drawThumbs.f = requestAnimationFrame(()=>{ const h = 300, w = Math.round(h*W/H);
    document.querySelectorAll('#lay canvas').forEach(c=>{ if (c.width!==w) { c.width=w; c.height=h }
""","""  const h = 300, w = Math.round(h*W/H), todo = [...document.querySelectorAll('#lay canvas')];
  const next = ()=>{ const c = todo.shift(); if (!c) return; drawThumbs.f = requestAnimationFrame(next); if (c.width!==w) { c.width=w; c.height=h }
"""),
("else { x.fillStyle=css([.3,.02,35]); x.fillRect(0,0,w,h) } }) });\n","else { x.fillStyle=css([.3,.02,35]); x.fillRect(0,0,w,h) } };\n  drawThumbs.f = requestAnimationFrame(()=>drawThumbs.f = requestAnimationFrame(next));\n"),
]
f=pathlib.Path(sys.argv[1]); t=f.read_text()
for a,b in P:
    assert t.count(a)==1,(t.count(a),a[:70]); t=t.replace(a,b)
f.write_text(t); print(len(P),'replacements in',f)
