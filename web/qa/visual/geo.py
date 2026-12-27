"""Geometry only, every n from 0 to 45 on every iPhone and iPad size, and the thumbnail against the result. python geo.py [app]"""
import sys,collections; from common import *
app=hooked(sys.argv[1],'geo_x.html') if len(sys.argv)>1 else hooked(APP,'geo.html')
JS=r'''()=>{const out=[],{tiles,SIZES,LAYOUTS}=T; let c=0; const pct=t=>t;
for(const [W,H] of [[1179,2556],[1320,2868],[1206,2622],[1290,2796],[1170,2532],[1260,2736],[1125,2436],[1242,2688],[828,1792],[1080,2340],[750,1334],[1125,2001],[1242,2208],[1536,2048],[1640,2360],[1668,2388],[2048,2732]])
for(const [l] of LAYOUTS) for(const size of [...(SIZES[l]||'m')]) for(const clock of [true,false]) for(let n=0;n<=45;n++){ let t; const o={layout:l,size,clock},nm=[W+'x'+H,l,size,clock?'lock':'home'].join(' '); c++;
 try{t=tiles(W,H,n,o)}catch(e){out.push(['throws',nm,n,String(e)]);continue}
 if(!n){ if(t.length) out.push(['tiles for zero albums',nm,n,t.length]); continue}
 if(!t.length||t.length>n) out.push(['count',nm,n,t.length]);
 const h=300,w=Math.round(300*W/H),u=tiles(w,h,n,o); if(u.length!==t.length) out.push(['thumb count differs',nm,n,[u.length,t.length]]);
 else { const far=Math.max(...t.map((p,i)=>Math.max(Math.abs(p.x/W-u[i].x/w)*W,Math.abs(p.y/H-u[i].y/h)*W,Math.abs(p.s/W-u[i].s/w)*W)))/W; if(far>.03) out.push(['thumb differs',nm,n,+far.toFixed(3)]) }
 const b=t.some(p=>p.r||p.ledge||p.a);
 for(const p of t){ if(p.x<-.6||p.y<-.6||p.x+p.s>W+.6||p.y+p.s>H+.6) if(!p.a) out.push(['outside',nm,n,[p.x,p.y,W-p.x-p.s,H-p.y-p.s]]);if(clock&&p.y<H*.275-.6&&!p.a) out.push(['above',nm,n,p.y/H])}
 if(!b){ const l=Math.min(...t.map(p=>p.x)),r=W-Math.max(...t.map(p=>p.x+p.s)),d=H-Math.max(...t.map(p=>p.y+p.s)),y=Math.min(...t.map(p=>p.y)); const e=Object.entries({l,r,d,top:clock?0:y}).filter(([k,v])=>Math.round(v)>0&&v<W*.03).map(([k,v])=>k+':'+v.toFixed(1)); if(e.length) out.push(['strip',nm,n,e]);
  // hairline gaps between touching covers after rounding
  for(let i=0;i<t.length;i++) for(let j=0;j<t.length;j++) if(i!==j){ const a=t[i],q=t[j],R=Math.round; const gx=R(q.x)-R(a.x+a.s),oy=Math.min(a.y+a.s,q.y+q.s)-Math.max(a.y,q.y); if(oy>5&&gx!==0&&gx<4&&gx>-4) out.push(['seam x',nm,n,gx]); const gy=R(q.y)-R(a.y+a.s),ox=Math.min(a.x+a.s,q.x+q.s)-Math.max(a.x,q.x); if(ox>5&&gy!==0&&gy<4&&gy>-4) out.push(['seam y',nm,n,gy]) } }
}
return {c,out}}'''
with dev(393,852,1,app=app) as g: r=g.evaluate(JS)
print(r['c'],collections.Counter(x[0] for x in r['out']))
s={}
for k,nm,n,v in r['out']: s.setdefault((k,nm),[]).append((n,v))
for (k,nm),v in s.items(): print(k,'|',nm,'| n',v[0][0],'-',v[-1][0],'x',len(v),v[0][1])
