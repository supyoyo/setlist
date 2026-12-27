"""Fixes from the visual inspection. python patch.py <index.src.html or index.html>. Every replacement must match exactly once."""
import sys,pathlib
F=[
# 1 no albums left on a home screen: draw() threw, so the message never showed
("  return homeTiles(W,H,n,o);\n}","  return n ? homeTiles(W,H,n,o) : [];\n}"),
# 2, 3 slivers of ground at the edge of rows that almost fill the screen
("    else if (spare < 0) { m = (1-R/t)/2; y = 0 }                                        // too tall: narrower, still top to bottom",
 "    else if (spare < .004) { m = (1-R/t)/2; y = 0; if (m>.001 && m<.03) y = m = (t-R)/(2*(t-1)) }      // too tall: narrower, and framed on all sides if the strips would be thin"),
("    else { const snap = v => Math.round(v), x=snap(p.x), y=snap(p.y); c.drawImage(pic,x,y,snap(p.x+p.s)-x,snap(p.y+p.s)-y) }",
 "    else { const snap = (v,end) => { v = Math.round(v+1e-4); return v<2 ? 0 : end-v<2 ? end : v }, x=snap(p.x,W), y=snap(p.y,H); c.drawImage(pic,x,y,snap(p.x+p.s,W)-x,snap(p.y+p.s,H)-y) }      // no hairline of ground at the edge"),
# 4 thumbnails: lay out at full size, then scale, so the same covers show
("/* The layout buttons are small versions of the real wallpaper, drawn from your own covers */",
 "const shrink = (look,k) => { const fit = (b,keys) => { if (!b) return b; b = {...b}; for (const i of keys) if (b[i]!=null) b[i] *= k; return b };\n"
 "  return {...look, t:look.t.map(p=>({...fit(p,['x','y','s']), text:fit(p.text,['x','y','w']), disc:fit(p.disc,['x','y','r']), ledge:fit(p.ledge,['x','y','w'])}))} };\n"
 "/* The layout buttons are small versions of the real wallpaper, drawn from your own covers. They are laid out at full size, so the same covers show. */"),
("paint(x,w,h,compose(w,h,o),o,true)","paint(x,w,h,shrink(compose(W,H,o),w/W),o,true)"),
# 5 the square dock stuck out of the rounded phone on phones with a home button
(".lock,.home{position:absolute;inset:0;",".home{border-radius:inherit;overflow:hidden}\n.lock,.home{position:absolute;inset:0;"),
# 6 the shadow under a shelf ended in a hard vertical cut
("  c.fillStyle = g; c.fillRect(p.x+W*.004,y+t,p.w-W*.008,W*.045);",
 "  const q = Math.max(1,Math.round(W*.003)), x0 = Math.round(p.x), x1 = Math.round(p.x+p.w); c.fillStyle = g; c.fillRect(x0+q*12,y+t,x1-x0-q*24,W*.045);\n"
 "  for (let i=0;i<12;i++) { c.globalAlpha = (i+.5)/12; c.fillRect(x0+q*i,y+t,q,W*.045); c.fillRect(x1-q*(i+1),y+t,q,W*.045) } c.globalAlpha = 1;          // fades out at both ends"),
# 7 a dark smear squeezed into the last few pixels below the covers
("if (b<.99) for (let i=20","if (b<.95) for (let i=20"),
# 8 clock and names in one picture: same limit for dark text
("L/n > .59 ? '#111' : '#fff'","L/n > PALE ? '#111' : '#fff'"),
]
p=pathlib.Path(sys.argv[1]); s=p.read_text()
for a,b in F:
    assert s.count(a)==1,(s.count(a),a[:90])
    s=s.replace(a,b)
p.write_text(s); print(len(F),'replacements')
