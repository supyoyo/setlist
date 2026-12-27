// Each album gets its own pressing: a colored record made from its cover's colors. The cover itself is never changed.
const mk=(t,c)=>{const e=document.createElement(t);if(c)e.className=c;return e};
const lin=v=>(v/=255)<=.04045?v/12.92:((v+.055)/1.055)**2.4;
function lab(r,g,b){r=lin(r);g=lin(g);b=lin(b);const l=Math.cbrt(.4122*r+.5363*g+.0515*b),m=Math.cbrt(.2119*r+.6807*g+.1074*b),s=Math.cbrt(.0883*r+.2817*g+.63*b);return[.2105*l+.7936*m-.0041*s,1.978*l-2.4286*m+.4506*s,.0259*l+.7828*m-.8087*s]}
function unlab([L,a,b]){const l=(L+.3963*a+.2158*b)**3,m=(L-.1056*a-.0639*b)**3,s=(L-.0895*a-1.2915*b)**3,f=v=>{v=v<=.0031308?12.92*v:1.055*v**(1/2.4)-.055;return Math.max(0,Math.min(255,Math.round(v*255)))};return[f(4.0767*l-3.3077*m+.231*s),f(-1.2685*l+2.6098*m-.3413*s),f(-.0042*l-.7034*m+1.7076*s)]}
const rgb=c=>`rgb(${unlab(c).join(' ')})`, chroma=c=>Math.hypot(c[1],c[2]), far=(a,b)=>Math.hypot((a[0]-b[0])*.9,(a[1]-b[1])*2.2,(a[2]-b[2])*2.2);
// The colors that cover the most ground, kept well apart
function palette(a){const c=mk('canvas');c.width=c.height=40;const x=c.getContext('2d',{willReadFrequently:true}),big=mk('canvas');big.width=big.height=320;a.draw(big.getContext('2d'),320);x.imageSmoothingQuality='high';x.drawImage(big,0,0,40,40);const d=x.getImageData(0,0,40,40).data,bins=new Map();
 for(let i=0;i<d.length;i+=4){const p=lab(d[i],d[i+1],d[i+2]),k=[p[0]*7|0,Math.round(p[1]*16),Math.round(p[2]*16)].join();const b=bins.get(k)||[0,0,0,0];b[0]++;b[1]+=p[0];b[2]+=p[1];b[3]+=p[2];bins.set(k,b)}
 const all=[...bins.values()].filter(b=>b[0]>9).map(b=>({n:b[0],c:[b[1]/b[0],b[2]/b[0],b[3]/b[0]]})).sort((p,q)=>q.n*(.25+chroma(q.c)*9)-p.n*(.25+chroma(p.c)*9)),out=[];
 for(const p of all){if(out.every(q=>far(p.c,q)>.2))out.push(p.c);if(out.length===4)break}while(out.length<3)out.push([out[0][0]>.55?.25:.85,out[0][1]*.4,out[0][2]*.4]);return out}
const rand=s=>()=>((s=Math.imul(s^s>>>15,2246822519)^Math.imul(s^s>>>13,3266489917))>>>0)/4294967296;
const STYLES=['splatter','marble','split','clear','smoke'];
function pressing(a,S,style){const c=mk('canvas');c.width=c.height=S;const x=c.getContext('2d'),R=S/2,p=a.pal,rnd=rand(a.name.length*7919+a.artist.charCodeAt(0)*104729+17);x.translate(R,R);x.save();x.beginPath();x.arc(0,0,R-1,0,7);x.clip();
 const fill=(k,al=1)=>{x.globalAlpha=al;x.fillStyle=rgb(k);x.fillRect(-R,-R,S,S);x.globalAlpha=1};
 if(style==='split'){fill(p[0]);x.fillStyle=rgb(p[1]);x.rotate(-.5);x.fillRect(-R,0,S,R);x.rotate(.5)}
 else if(style==='clear'){const q=p[0];fill([Math.max(.42,Math.min(.74,q[0])),q[1],q[2]],.78);const g=x.createRadialGradient(0,0,R*.3,0,0,R);g.addColorStop(0,'rgb(255 255 255/.2)');g.addColorStop(.8,'rgb(255 255 255/0)');g.addColorStop(1,'rgb(0 0 0/.28)');x.fillStyle=g;x.fillRect(-R,-R,S,S)}
 else if(style==='splatter'){fill(p[0]);for(let i=0;i<150;i++){const t=rnd()*7,r0=R*(.36+rnd()*.6),l=R*(.02+rnd()**3*.32),w=R*(.004+rnd()**2*.028);x.fillStyle=rgb(p[1+(rnd()*(p.length-1)|0)]);x.save();x.rotate(t);x.beginPath();x.ellipse(r0,0,l,w,0,0,7);x.fill();x.restore()}}
 else{const N=460,m=mk('canvas');m.width=m.height=N;const y=m.getContext('2d'),im=y.createImageData(N,N),A=p[0],B=style==='smoke'?[.16,p[0][1]*.2,p[0][2]*.2]:p[1],f=[...Array(6)].map(()=>rnd()*7);
  for(let j=0;j<N;j++)for(let i=0;i<N;i++){const u=i/N-.5,v=j/N-.5,r=Math.hypot(u,v)*2,t=Math.atan2(v,u);let w=Math.sin(2*t+f[0]+r*8+1.5*Math.sin(3*t-r*6+f[1]))+.6*Math.sin(7*t+f[2]-r*11+1.4*Math.sin(2*t+r*9+f[3]))+.35*Math.sin(13*t+r*17+f[4]);w=1/(1+Math.exp(-w*(style==='smoke'?3:11)));const q=unlab(A.map((z,k)=>z+(B[k]-z)*w)),o=(j*N+i)*4;im.data[o]=q[0];im.data[o+1]=q[1];im.data[o+2]=q[2];im.data[o+3]=255}
  y.putImageData(im,0,0);x.imageSmoothingQuality='high';x.drawImage(m,-R,-R,S,S)}
 x.restore();
 for(let r=R*.4,i=0;r<R*.965;r+=S/300,i++){const gap=i%21===20;x.lineWidth=S/(gap?230:900);x.strokeStyle=gap?'rgb(0 0 0/.34)':i%2?'rgb(0 0 0/.13)':'rgb(255 255 255/.1)';x.beginPath();x.arc(0,0,r,0,7);x.stroke()}
 x.lineWidth=S/260;x.strokeStyle='rgb(255 255 255/.3)';x.beginPath();x.arc(0,0,R-S/260,0,7);x.stroke();
 const q=R*.34,dark=p[0][0]<.5;x.fillStyle=dark?'#f3efe6':'#17181c';x.beginPath();x.arc(0,0,q,0,7);x.fill();x.fillStyle=dark?'#17181c':'#f3efe6';x.textAlign='center';
 const L=[''];x.font=`700 ${q*.19}px "Instrument Sans",system-ui,sans-serif`;for(const w of a.name.split(' ')){const u=(L.at(-1)+' '+w).trim();x.measureText(u).width<q*1.35?L[L.length-1]=u:L.push(w)}L.slice(0,3).forEach((t,i,z)=>x.fillText(t,0,-q*(.24+.22*(z.length-1-i)),q*1.5));x.font=`500 ${q*.15}px "Instrument Sans",system-ui,sans-serif`;x.fillText(a.artist,0,q*.52,q*1.4);
 x.fillStyle='#0b0b0d';x.beginPath();x.arc(0,0,q*.08,0,7);x.fill();return c}
function sheen(x,X,Y,R,k=1){const g=x.createConicGradient(.35,X,Y);for(const[a,b]of[[0,0],[.05,0],[.1,.3],[.16,0],[.52,0],[.6,.22],[.67,0],[1,0]])g.addColorStop(a,`rgb(255 255 255/${b*k})`);x.save();x.beginPath();x.arc(X,Y,R*.99,0,7);x.arc(X,Y,R*.35,0,7,true);x.fillStyle=g;x.fill();x.restore()}
