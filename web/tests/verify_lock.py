import sys,pathlib,time,json
sys.path.insert(0,'/home/claude/sleeves/ut')
from harness import phone
h=pathlib.Path('dist/index.html').read_text(); i=h.rindex('\n}\n</script>')
pathlib.Path('/tmp/lv.html').write_text(h[:i]+'\nObject.assign(window,{tiles,LAYOUTS,SIZES});\n'+h[i:])
JS=r"""()=>{ const bad=[],sum={}; let slow=0,done=0;
 const corners=p=>{const c=Math.cos(p.a||0),s=Math.sin(p.a||0),h=p.s/2;return [[-h,-h],[h,-h],[h,h],[-h,h]].map(([x,y])=>[p.x+h+x*c-y*s,p.y+h+x*s+y*c])};
 const hit=(A,B,e)=>{ for(const P of [A,B]) for(let i=0;i<2;i++){ const d=[P[i+1][0]-P[i][0],P[i+1][1]-P[i][1]],l=Math.hypot(...d),f=q=>(q[0]*d[0]+q[1]*d[1])/l,a=A.map(f),b=B.map(f); if(Math.min(Math.max(...a),Math.max(...b))-Math.max(Math.min(...a),Math.min(...b))<e) return false } return true };
 for (const [W,H] of [[1290,2796],[1170,2532],[1206,2622],[1125,2436],[750,1334],[1080,1920],[1290,1720],[138,300]]) for (const [l] of LAYOUTS) for (const size of ['x','l','m','s',undefined]) for (let n=0;n<=45;n++) {
  const t0=performance.now(), t=tiles(W,H,n,{layout:l,size,clock:true}); slow=Math.max(slow,performance.now()-t0); done++;
  const id=[l,size,n,W+'x'+H].join(' '), e=Math.max(1.01,W*.001);
  if (n&&!t.length || !n&&t.length || t.length>n) bad.push(id+' count '+t.length);
  const c=t.map(corners);
  t.forEach((p,i)=>{ if (![p.x,p.y,p.s].every(Number.isFinite)||p.s<W*.04) bad.push(id+' size '+p.s);
   for(const [x,y] of c[i]) if (x<-e||x>W+e||y>H+e||y<H*.275-e) { bad.push(`${id} off ${x|0},${y|0}`); break }
   if (p.disc && (p.disc.y-p.disc.r<H*.275-e||p.disc.x+p.disc.r>W)) bad.push(id+' disc');
   if (p.text && p.text.x+p.text.w>W*.95) bad.push(id+' text');
   for(let j=0;j<i;j++) if (hit(c[i],c[j],e)) bad.push(id+' overlap '+i+','+j) });
 } return {done,slow,n:bad.length,bad:bad.slice(0,12)} }"""
with phone(linked=True,app='/tmp/lv.html') as g: print(json.dumps(g.evaluate(JS),indent=1),g.errors)
