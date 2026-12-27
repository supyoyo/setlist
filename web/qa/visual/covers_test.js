/* 45 test covers: real detail plus dark, white, gray and loud edges; names long, short, Japanese, Arabic, Hebrew */
{const N=['Ok','The Extraordinarily Long and Winding Record of Everything We Forgot to Say Last Summer (Deluxe Edition)','夜明けの海を歩く人たちのための長い子守唄','أغاني الليل الطويلة','X','Unpronounceableness','שירים על הים','Ágætis Þögn','東京','Songs, Vol. 2 (Remastered)'],
 P=['Bo','An Orchestra With A Very Long Name From Somewhere','山田太郎とオーケストラ','فيروز الصغيرة','Y','Jonathanson','להקה','Sigrún','ミドリ','The Pair'];
window.testCovers=n=>Array.from({length:n},(_,i)=>({id:'q'+i,name:N[i%10],artist:P[i%10],type:'album',url:'https://open.spotify.com/album/q'+i,draw:(x,s)=>{
  const kind=i%5,h=(i*67)%360; x.fillStyle=['#050506','#ffffff','#808080',`hsl(${h} 100% 50%)`,`hsl(${h} 45% 30%)`][kind]; x.fillRect(0,0,s,s);
  const g=x.createLinearGradient(0,0,s,s); g.addColorStop(0,`hsl(${h} 70% 60%)`); g.addColorStop(1,`hsl(${(h+90)%360} 60% 35%)`); x.fillStyle=g; x.fillRect(s*.12,s*.12,s*.76,s*.76);
  x.fillStyle='rgba(255,255,255,.85)'; for(let k=0;k<9;k++) x.fillRect(s*(.16+k*.08),s*.2,s*.02+k,s*.6); x.fillStyle='#111'; x.font=`700 ${s*.3}px sans-serif`; x.textAlign='center'; x.fillText(i+1,s/2,s*.62);
  x.fillStyle='#e11'; x.fillRect(0,0,s*.03,s*.03); x.fillStyle='#1e1'; x.fillRect(s*.97,0,s*.03,s*.03); x.fillStyle='#11e'; x.fillRect(0,s*.97,s*.03,s*.03); x.fillStyle='#ee1'; x.fillRect(s*.97,s*.97,s*.03,s*.03);
 }}));}
