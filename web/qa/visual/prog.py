"""Pass 1. python prog.py <device> [app]"""
import sys,json,time; from common import *
d=sys.argv[1]; w,h,s=DEV[d]; app=hooked(sys.argv[2],f'hook_{d}_x.html') if len(sys.argv)>2 else hooked(APP,f'hook_{d}.html'); tag=d+('_fixed' if len(sys.argv)>2 else '')
JS=r'''
async ({n,grounds,fixed})=>{ const rd=(v,end)=>{ if(!fixed) return Math.round(v); v=Math.round(v+1e-4); return v<2?0:end-v<2?end:v };
 const {S,W,H,cv,SIZES,LAYOUTS}=T, bad=[], cx=cv.getContext('2d'); let done=0; T.tab('colour');
 await T.use(testCovers(n)); await document.fonts.ready;
 const ref=T.refc??=new OffscreenCanvas(W,H), rx=ref.getContext('2d',{willReadFrequently:true}); let texts=[];
 if(!T.patched){T.patched=1; const f=CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText=function(t,x,y){ if(this.canvas===cv){const m=this.measureText(t),q=this.getTransform(),pt=(a,b)=>{const p=q.transformPoint({x:a,y:b});return [p.x,p.y]}; T.log.push({t,q:[pt(x-m.actualBoundingBoxLeft,y-m.actualBoundingBoxAscent),pt(x+m.actualBoundingBoxRight,y-m.actualBoundingBoxAscent),pt(x+m.actualBoundingBoxRight,y+m.actualBoundingBoxDescent),pt(x-m.actualBoundingBoxLeft,y+m.actualBoundingBoxDescent)],w:m.width})} return f.call(this,t,x,y)}}
 const quad=p=>{const c=Math.cos(p.a||0),s=Math.sin(p.a||0),h=p.s/2; return [[-h,-h],[h,-h],[h,h],[-h,h]].map(([x,y])=>[p.x+h+x*c-y*s,p.y+h+x*s+y*c])};
 const hit=(A,B)=>{let least=1e9; for(const Q of [A,B]) for(let i=0;i<4;i++){const [a,b]=[Q[i],Q[(i+1)%4]],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,nx=-(b[1]-a[1])/l,ny=(b[0]-a[0])/l,pr=P=>P.map(p=>p[0]*nx+p[1]*ny),u=pr(A),v=pr(B); const o=Math.min(Math.max(...u),Math.max(...v))-Math.max(Math.min(...u),Math.min(...v)); if(o<=0) return 0; least=Math.min(least,o)} return least};
 for(const [layout] of LAYOUTS) for(const size of [...(SIZES[layout]||'m')]) for(const clock of [true,false]) for(const [gi,[bg,tint]] of grounds.entries()){
  Object.assign(S,{layout,size,clock,bg,tint:tint||'',fade:gi%2===0,arrange:'played'}); T.log=[]; const name=[W,layout,size,clock?'lock':'home',n,bg].join(' '), err=(k,v)=>bad.push([k,name,v]);
  try{ T.sync(); T.draw() }catch(e){ err('throws',String(e)); continue }
  done++; const {t,use}=T.shown; texts=T.log;
  if(!t.length||t.length!==use.length) err('empty/count',[t.length,use.length]);
  const Q=t.map(quad);
  t.forEach((p,i)=>{ if(![p.x,p.y,p.s].every(Number.isFinite)||p.s<20) err('size',p.s);
   for(const [x,y] of Q[i]){ if(x<-.6||y<-.6||x>W+.6||y>H+.6) err('outside',[i,x-W,y-H,x,y].map(v=>+v.toFixed(1))); if(clock&&y<H*.275-.6) err('above',[i,y/H]) }
   if(p.disc){ const {x,y,r}=p.disc; if(x-r<-.6||x+r>W+.6||y-r<-.6) err('disc outside',[x-r,W-x-r,y-r]); if(clock&&y-r<H*.275-.6) err('disc above',(y-r)/H) }
   if(p.ledge){ const l=p.ledge; if(l.x<0||l.x+l.w>W+.5||l.y>H) err('ledge outside',l) ; if(Math.abs(l.y-p.y-p.s)>1) err('floats',l.y-p.y-p.s)}
   for(let j=i+1;j<t.length;j++){ const o=hit(Q[i],Q[j]); if(o>.6) err('overlap',[i,j,o]) } });
  if(new Set(use.map(a=>a.id)).size!==use.length) err('dup');
  // count
  const cap=document.getElementById('cap').textContent, num=+(cap.match(/top (\d+) albums/)||[0,/top album/.test(cap)?1:-1])[1]; if(num!==use.length) err('caption',[cap,use.length]);
  if(layout!=='solo'&&!document.getElementById('sizerow').hidden){ const on=document.querySelector('#size :checked'); if(!on||+on.parentElement.textContent!==use.length) err('size button',[on?.parentElement.textContent,use.length]);
    const L=[...document.querySelectorAll('#size label')].map(l=>+l.textContent); if(new Set(L).size!==L.length) err('size dup',L) }
  // text
  const boxes=t.map((p,i)=>p.text&&{p,i}).filter(Boolean);
  if(boxes.length&&!texts.length) err('no text');
  for(const m of texts){ for(const [x,y] of m.q) if(x<0||y<0||x>W||y>H) err('text outside',[m.t,x,y]);
   if(clock) for(const [x,y] of m.q) if(y<H*.275) err('text above',[m.t,y/H]);
   Q.forEach((q,i)=>{const o=hit(m.q,q); if(o>1) err('text on cover',[m.t,i,o]) });
   if(boxes.length){ const tb=boxes[0].p.text; const mx=tb.turn?null:tb.x+tb.w; if(mx&&m.q.some(q=>q[0]>mx+W*.006||q[0]<tb.x-W*.012)) err('text box',[m.t,Math.max(...m.q.map(q=>q[0]))-mx,Math.min(...m.q.map(q=>q[0]))-tb.x]); if(tb.turn&&m.w>tb.w+1) err('text box',[m.t,m.w,tb.w]) } }
  for(let i=0;i<texts.length;i++) for(let j=i+1;j<texts.length;j++){ const o=hit(texts[i].q,texts[j].q); if(o>1) err('text on text',[texts[i].t,texts[j].t,+o.toFixed(1)]) }
  // pixels: every cover against a clean resize drawn alone, inset from the rounded corners
  const got=cx.getImageData(0,0,W,H).data; rx.setTransform(1,0,0,1,0,0); rx.clearRect(0,0,W,H); rx.imageSmoothingEnabled=true; rx.imageSmoothingQuality='high';
  const shelf=t.some(p=>p.ledge); t.forEach((p,i)=>{ const im=T.art.get(use[i].id).im; if(p.r||shelf){ rx.save(); rx.translate(p.x+p.s/2,p.y+p.s/2); if(p.a) rx.rotate(p.a); rx.drawImage(im,-p.s/2,-p.s/2,p.s,p.s); rx.restore() } else { const x=rd(p.x,W),y=rd(p.y,H),w=rd(p.x+p.s,W)-x,h=rd(p.y+p.s,H)-y; if(Math.abs(w-h)>2) err('not square',[w,h]); rx.drawImage(im,x,y,w,h) } });
  const want=rx.getImageData(0,0,W,H).data; let over=0,first; const cor=t.map(p=>Math.min(W/390*3.5,p.s*.035));
  t.forEach((p,i)=>{ const c=Math.cos(p.a||0),s=Math.sin(p.a||0),h=p.s/2,q=Q[i],x0=Math.max(0,Math.floor(Math.min(...q.map(v=>v[0])))),x1=Math.min(W-1,Math.ceil(Math.max(...q.map(v=>v[0])))),y0=Math.max(0,Math.floor(Math.min(...q.map(v=>v[1])))),y1=Math.min(H-1,Math.ceil(Math.max(...q.map(v=>v[1])))),R=(p.r||shelf)?cor[i]:0;
   for(let y=y0;y<=y1;y++) for(let x=x0;x<=x1;x++){ const dx=x+.5-p.x-h,dy=y+.5-p.y-h,u=Math.abs(dx*c+dy*s),v=Math.abs(dy*c-dx*s),e=1.6; if(!R&&!p.a){ if(x<rd(p.x,W)||x>=rd(p.x+p.s,W)||y<rd(p.y,H)||y>=rd(p.y+p.s,H)) continue } else if(u>h-e||v>h-e||(u>h-R-e&&v>h-R-e)) continue; const k=(y*W+x)*4; if(Math.abs(got[k]-want[k])>3||Math.abs(got[k+1]-want[k+1])>3||Math.abs(got[k+2]-want[k+2])>3){ over++; first??=[i,x,y,got[k],got[k+1],got[k+2],want[k],want[k+1],want[k+2]] } } });
  if(over) err('cover painted over',[over,first]);
  // edge to edge layouts: ground showing in the seam between touching covers, and a thin strip at an edge
  const strips=[]; const flat=t.filter(p=>!p.r&&!shelf&&!p.a); if(flat.length){ const l=Math.min(...flat.map(p=>rd(p.x,W))),r=W-Math.max(...flat.map(p=>rd(p.x+p.s,W))),b=H-Math.max(...flat.map(p=>rd(p.y+p.s,H))),u=Math.min(...flat.map(p=>rd(p.y,H))); if(Math.max(l,r,b,u)-Math.min(l,r,b,u)>2) for(const [k,v] of [['left',l],['right',r],['bottom',b],['top',u]]) if(v>.5&&v<W*.02) strips.push([k,+v.toFixed(1)]); if(strips.length) err('thin strip',strips) }
 }
 return {done,bad};
}'''
t0=time.time(); tot=0; bad=[]
G=[['deep'],['light'],['black'],['own','#7a6a35'],['white'],['rich']]
with dev(w,h,s,app=app) as g:
    print(d,g.evaluate('[T.W,T.H]'),g.errors,flush=True)
    for n in (1,2,3,5,9,14,24,45):
        for gs in ([G[0:3],G[3:6]] if n in (3,14) else [G[0:2]]):
            r=g.evaluate(JS,{'n':n,'grounds':gs,'fixed':len(sys.argv)>2}); tot+=r['done']; bad+=r['bad']
        print(d,n,tot,len(bad),round(time.time()-t0),flush=True)
    print(g.errors)
json.dump({'checked':tot,'bad':bad},open(V/f'out/prog_{tag}.json','w'),ensure_ascii=False,indent=0)
from collections import Counter
print(tot,Counter(b[0] for b in bad))
seen={}
for b in bad:
    k=(b[0],' '.join(b[1].split()[1:4])); seen.setdefault(k,[0,b]); seen[k][0]+=1
for k,(c,b) in seen.items(): print(k,c,b[1],b[2])
