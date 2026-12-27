import sys; sys.path.insert(0,'/home/claude/sleeves/ut')
from harness import phone
with phone(app='/home/claude/sleeves/swarm/home/dist/index.html') as g:
    r=g.evaluate("""()=>{const SZ={ranked:'m',wall:'lms',grid:'xlms',spotlight:'xlm',steps:'lms',spiral:'m',scatter:'lms',poster:'lms',solo:'sml',shelf:'lms',record:'m'};
    const bad=[],reach={},counts={};let checks=0,slow=0;
    const pts=p=>{const c=Math.cos(p.a||0),s=Math.sin(p.a||0),h=p.s/2;return [[-h,-h],[h,-h],[h,h],[-h,h]].map(([x,y])=>[p.x+h+x*c-y*s,p.y+h+x*s+y*c])};
    const sep=(A,B)=>{for(const P of[A,B])for(let i=0;i<2;i++){const ex=P[i+1][0]-P[i][0],ey=P[i+1][1]-P[i][1],l=Math.hypot(ex,ey),f=Q=>Q.map(q=>(q[0]*ex+q[1]*ey)/l),a=f(A),b=f(B);if(Math.max(...a)<=Math.min(...b)+.6||Math.max(...b)<=Math.min(...a)+.6)return true}return false};
    for(const [W,H] of [[1179,2556],[1290,2796],[1170,2532],[1206,2622],[1320,2868],[1080,1920],[750,1334],[1536,2048],[1668,2388]])for(const l in SZ){const cs={};for(const z of SZ[l])for(let n=1;n<=40;n++){checks++;
      const t0=performance.now(),t=homeTiles(W,H,n,{layout:l,size:z,clock:false});slow=Math.max(slow,performance.now()-t0);const id=[W+'x'+H,l,z,n].join(' ');
      if(!t.length||t.length>n)bad.push(id+' count '+t.length);const q=t.map(pts);
      if(t.some(p=>!(p.s>8)))bad.push(id+' tiny');
      for(const p of t){if(p.ledge&&t.some(q=>q.y<p.ledge.y+W*.013-.6&&q.y+q.s>p.ledge.y+.6))bad.push(id+' ledge over cover');if(p.disc&&p.disc.y-p.disc.r<0)bad.push(id+' disc')}
      q.forEach((P,i)=>{if(P.some(([x,y])=>x<-1||y<-1||x>W+1||y>H+1))bad.push(id+' outside');for(let j=0;j<i;j++)if(!sep(P,q[j]))bad.push(id+' overlap')});
      const ys=q.flat().map(p=>p[1]),top=Math.min(...ys)/W,bot=(H-Math.max(...ys))/W;
      if(!['solo','shelf','record'].includes(l)&&n>1&&Math.max(top,bot)>.21){const k=[(W/H).toFixed(2),l,z].join(' ');(reach[k]??=[]).push(n+':'+Math.max(top,bot).toFixed(2))}
      if(n===40||n===20)(cs[n]??=[]).push(z+t.length)}
      if([1179,1080,1536].includes(W))counts[W+' '+l]=JSON.stringify(cs)}
    return {checks,slow,bad:bad.slice(0,20),nbad:bad.length,reach,counts}}""")
    for k in('checks','slow','nbad','bad'): print(k,r[k])
    for k in('reach','counts'):
        for a,b in r[k].items(): print(k,a,b if isinstance(b,str) else ' '.join(b[:14]))
