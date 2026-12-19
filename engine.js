/* Ground Zero HUD engine: draws a pixel game screen inside a Claude chat widget.
   Usage: GZ.render(element, data). See README.md for the data format. */
(function(){
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296}}
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let CV=null;
/* ---------- sprites ---------- */
const SPR = {
dec:[
"...kkkkk...",
"..kcccccck.",
"..khhhhhhk.",
"..khsssshk.",
"..ksksksSk.",
"..ksssssSk.",
"...ksSSsk..",
"..kTtttTk..",
".kssttttssk",
"ksSmttttmSsk",
"ksSttttttSsk",
"ksmtTtttmSsk",
"kss.tttt.ssk",
"..kppppppk..",
"..kppppppk..",
"..kpp..ppk..",
"..kpP..Ppk..",
"..kpp..ppk..",
"..kpP..Ppk..",
"..kpp..ppk..",
"..kbbb.bbbk.",
"..kbbb.bbbk."],
keys:[
"..kkkk..",
".kHHHHk.",
"kHHHHHHk",
"kHsssHHk",
"kHkskHHk",
".Hsss.H.",
"..kss...",
".kJJJJk.",
"kJJJJJJk",
"ksJJJJsk",
"ksJJJJsk",
".kJJJJk.",
"..LL.LL.",
"..LL.LL.",
"..LL.LL.",
"..bb.bb."],
gen:[
"..kkk..",
".kHHHk.",
"kHHHHHk",
"kHsssHk",
".kssk..",
"..sss..",
".kJJJk.",
"kJJJJJk",
"sJJJJJs",
"sJJJJJs",
"sJJJJJs",
".kLLLk.",
".kL.Lk.",
".kL.Lk.",
".kL.Lk.",
".bb.bb."]
};
const BASEPAL = {k:'#120c16',c:'#2b2b36',h:'#141018',s:'#e0b48c',S:'#b98a66',t:'#8c8f99',T:'#6b6e78',m:'#cfd8e2',p:'#4a5232',P:'#363c24',b:'#1b1918'};
const KEYSPAL = {H:'#1b1020',J:'#2b1d33',L:'#1a1420',s:'#e9c7a8'};
function spriteDown(g,rows,x,yb,pal){
  const h=rows.length;rows.forEach((r,j)=>{for(let i=0;i<r.length;i++){const ch=r[i];if(ch==='.')continue;const col=pal[ch]||BASEPAL[ch];if(!col)continue;g.fillStyle=col;g.fillRect(x+j,yb-r.length+i+ (r.length-4),1,1)}});
  g.fillStyle='#5a0f14';g.fillRect(x+3,yb,6,1);
}
function sprite(g,rows,x,yb,pal,scaleY){
  const h=rows.length, y0=yb-h;
  rows.forEach((r,j)=>{for(let i=0;i<r.length;i++){const ch=r[i];if(ch==='.')continue;const col=pal[ch]||BASEPAL[ch];if(!col)continue;g.fillStyle=col;g.fillRect(x+i,y0+j,1,1)}});
}

/* ---------- scene ---------- */
const W=160,H=96,GY=86;
const SKY={
 night:['#0c0814','#120c1e','#1a1129','#251633','#2f1a37'],
 dusk:['#1d1030','#3a1a3e','#6b2a44','#a8443e','#d8743a'],
 day:['#5f7f9f','#7c9cb8','#9db7c9','#bccdd4','#d3d6cc'],
 dawn:['#22203a','#4a3a5a','#8a5a6a','#c98a72','#e8b58a']
};
let S=null, parts=[], drops=[], skyline=null, near=null, frame=0;

function buildWorld(sc){
  const r=rng(sc.seed||31);
  skyline=[];let x=-4;
  while(x<W){const w=6+Math.floor(r()*12),h=18+Math.floor(r()*34);const win=[];
    for(let yy=GY-h-14+3;yy<GY-16;yy+=3)for(let xx=x+1;xx<x+w-1;xx+=2)if(r()<.22)win.push([xx,yy,r()<.08]);
    skyline.push({x,w,h,win,ant:r()<.25});x+=w+(r()<.3?1:0)}
  near=[];x=-6;
  while(x<W){const w=14+Math.floor(r()*20),h=24+Math.floor(r()*22);const win=[];
    for(let yy=GY-h+4;yy<GY-10;yy+=5)for(let xx=x+3;xx<x+w-3;xx+=5)win.push([xx,yy,r()<.35,r()<.06]);
    near.push({x,w,h,win,tone:r()<.5?'#241a2c':'#2a1f30',sign:r()<.3?Math.floor(r()*3):-1});x+=w+2+Math.floor(r()*4)}
  parts=[];drops=[];
  for(let i=0;i<70;i++)drops.push([r()*W,r()*H,2+r()*2]);
}

function drawSky(g,kind){
  if(kind==='indoor'){g.fillStyle='#3a2a30';g.fillRect(0,0,W,H);return}
  const c=SKY[kind]||SKY.night, bh=Math.ceil(70/c.length);
  c.forEach((col,i)=>{g.fillStyle=col;g.fillRect(0,i*bh,W,bh+1);
    if(i<c.length-1){g.fillStyle=c[i+1];for(let x=(i%2);x<W;x+=2)g.fillRect(x,i*bh+bh-1,1,1)}});
  g.fillStyle=c[c.length-1];g.fillRect(0,70,W,H-70);
  if(kind==='night'){const r=rng(7);g.fillStyle='#cfc6e0';for(let i=0;i<22;i++){const sx=Math.floor(r()*W),sy=Math.floor(r()*30);if((frame+i*7)%40>2)g.fillRect(sx,sy,1,1)}
    g.fillStyle='#e9e2c8';g.fillRect(132,8,6,6);g.fillRect(131,9,8,4);g.fillStyle=c[1];g.fillRect(135,8,4,4)}
}
function drawSkyline(g,kind){
  const far=kind==='day'?'#6c7b8c':'#1c1426', lit=kind==='day'?'#8796a6':'#e6bf62';
  skyline.forEach(b=>{g.fillStyle=far;g.fillRect(b.x,GY-b.h-14,b.w,b.h);
    if(b.ant){g.fillRect(b.x+(b.w>>1),GY-b.h-20,1,6);if(frame%24<12){g.fillStyle='#e8312f';g.fillRect(b.x+(b.w>>1),GY-b.h-21,1,1)}}
    b.win.forEach(([x,y,n])=>{g.fillStyle=n?'#56c2c4':lit;g.globalAlpha=.55;g.fillRect(x,y,1,1);g.globalAlpha=1})});
}
function drawNear(g){
  near.forEach(b=>{g.fillStyle=b.tone;g.fillRect(b.x,GY-b.h,b.w,b.h);g.fillStyle='#120c16';g.fillRect(b.x,GY-b.h,b.w,1);
    b.win.forEach(([x,y,on,flick])=>{const o=on&&!(flick&&frame%30<4);g.fillStyle=o?'#d9a948':'#140e19';g.fillRect(x,y,2,3);if(o){g.fillStyle='#f2d98a';g.fillRect(x,y,1,1)}});
    if(b.sign>=0){const col=['#e8312f','#56c2c4','#d04ad0'][b.sign];if(frame%50>3){g.fillStyle=col;g.fillRect(b.x+2,GY-b.h+2,Math.min(8,b.w-4),2)}}});
}
function drawGround(g,set){
  if(set==='dock'){g.fillStyle='#4a3a30';g.fillRect(0,GY-2,W,4);g.fillStyle='#3a2c25';for(let x=0;x<W;x+=5)g.fillRect(x,GY-2,1,4);
    g.fillStyle='#13263a';g.fillRect(0,GY+2,W,H);g.fillStyle='#2a4a66';for(let y=GY+4;y<H;y+=3)for(let x=(y+frame)%9;x<W;x+=9)g.fillRect(x,y,4,1);
    g.fillStyle='#2a1f1a';for(let x=6;x<W;x+=18)g.fillRect(x,GY+2,2,8);return}
  if(set==='interior'){g.fillStyle='#4a3428';g.fillRect(0,GY-4,W,H);g.fillStyle='#3a281e';for(let x=0;x<W;x+=12)g.fillRect(x,GY-4,1,H);return}
  if(set==='roof'){g.fillStyle='#3a3240';g.fillRect(0,GY-6,W,H);g.fillStyle='#2a2430';g.fillRect(0,GY-6,W,2);return}
  g.fillStyle='#4a4250';g.fillRect(0,GY-4,W,4);g.fillStyle='#5a5262';g.fillRect(0,GY-4,W,1);
  g.fillStyle='#221c28';g.fillRect(0,GY,W,H);g.fillStyle='#8a7a5a';for(let x=4;x<W;x+=14)g.fillRect(x,GY+5,6,1);
}
function drawInterior(g){
  g.fillStyle='#2e2128';g.fillRect(0,GY-24,W,20);g.fillStyle='#22181e';g.fillRect(0,GY-24,W,1);
  g.fillStyle='#120c16';g.fillRect(56,14,48,32);g.fillStyle='#1a1129';g.fillRect(58,16,44,28);
  g.fillStyle='#d9a948';for(let i=0;i<10;i++)g.fillRect(60+i*4,30+(i*7)%10,1,1);
  g.fillStyle='#3a2a30';g.fillRect(79,16,2,28);g.fillRect(58,29,44,2);
}

/* props */
function rect(g,c,x,y,w,h){g.fillStyle=c;g.fillRect(x,y,w,h)}
const DIG={3:["111","001","111","001","111"],1:["010","110","010","010","111"]};
function digits(g,str,x,y,c){g.fillStyle=c;[...str].forEach((d,i)=>{const m=DIG[d];if(!m)return;m.forEach((row,j)=>{for(let k=0;k<3;k++)if(row[k]==='1')g.fillRect(x+i*4+k,y+j,1,1)})})}
const PROP={
 lamp(g,p){const x=p.x;rect(g,'#3a3644',x,GY-36,1,36);rect(g,'#3a3644',x,GY-36,5,1);if(p.off){rect(g,'#2a2430',x+3,GY-35,3,1);return}rect(g,'#f2d98a',x+3,GY-35,3,1);
   g.globalAlpha=.18;g.fillStyle='#f2d98a';for(let j=0;j<30;j++){const w=Math.floor(j*.6)+2;g.fillRect(x+4-(w>>1),GY-34+j,w,1)}g.globalAlpha=1},
 truck(g,p){const x=p.x,y=GY-20;
   rect(g,'#120c16',x-1,y+3,48,16);rect(g,'#b8211f',x,y+4,46,13);rect(g,'#8a1715',x,y+14,46,3);
   rect(g,'#b8211f',x+33,y,13,17);rect(g,'#120c16',x+33,y,13,1);rect(g,'#7fb3c9',x+36,y+2,9,5);rect(g,'#bfe0ea',x+36,y+2,3,1);
   rect(g,'#efe6d4',x,y+10,46,1);digits(g,'31',x+16,y+5,'#efe6d4');
   rect(g,'#8a8a96',x+2,y+2,30,1);for(let i=0;i<30;i+=4)rect(g,'#8a8a96',x+2+i,y+1,1,2);
   rect(g,'#6b6e78',x+4,y+6,8,6);rect(g,'#4a4250',x+5,y+7,6,4);
   const on=frame%8<4;rect(g,on?'#ff3b3b':'#3b6bff',x+35,y-2,4,2);rect(g,on?'#3b6bff':'#ff3b3b',x+40,y-2,4,2);
   if(on){g.globalAlpha=.15;rect(g,'#ff3b3b',x+20,y-10,30,10);g.globalAlpha=1}
   [x+6,x+36].forEach(wx=>{rect(g,'#120c16',wx,y+15,7,6);rect(g,'#4a4250',wx+2,y+17,3,2)});
   rect(g,'#f2d98a',x+46,y+12,1,2)},
 van(g,p){const x=p.x,y=GY-16;rect(g,'#120c16',x-1,y-1,32,15);rect(g,'#d9d2c2',x,y,30,13);rect(g,'#7fb3c9',x+22,y+2,7,4);rect(g,'#e8312f',x+2,y+6,18,1);digits(g,'31',x+8,y+2,'#e8312f');
   [x+4,x+22].forEach(wx=>{rect(g,'#120c16',wx,y+11,6,5)})},
 shed(g,p){const x=p.x,w=p.w||40,h=p.h||28,y=GY-h;rect(g,'#120c16',x-1,y-1,w+2,h+1);rect(g,'#5a4a48',x,y,w,h);
   for(let yy=y+3;yy<GY;yy+=4)rect(g,'#4a3c3a',x,yy,w,1);
   rect(g,'#2a1f22',x+6,GY-16,8,16);rect(g,'#3a2e30',x+7,GY-15,6,15);
   for(let i=0;i<3;i++){const wx=x+20+i*8;if(wx+4>x+w)break;rect(g,'#120c16',wx,y+6,5,5);if(p.burnt){g.globalAlpha=.5+.3*Math.sin((frame+i*5)/3);rect(g,'#d86a2a',wx+1,y+8,3,2);g.globalAlpha=1}}
   if(p.burnt){rect(g,'#120c16',x,y,w,3);for(let i=0;i<w;i+=3)rect(g,'#120c16',x+i,y-((i*7)%4),2,2);rect(g,'#000',x+w-18,y,8,2);
     g.fillStyle='#120c16';for(let i=0;i<w;i++)if((i*13)%5===0)g.fillRect(x+i,y+3,1,(i%3)+1)}
   else{rect(g,'#3a3040',x-2,y-3,w+4,3)}},
 barrel(g,p){const x=p.x;rect(g,'#3a3644',x,GY-8,6,8);rect(g,'#4a4656',x,GY-6,6,1);PROP.fire(g,{x:x+1,y:GY-8,w:4})},
 fire(g,p){const w=p.w||6,by=p.y||GY;const cs=['#f8e27a','#f2a23a','#e8552a','#b8211f'];
   for(let i=0;i<w;i++){const h=3+Math.floor(Math.random()*(6+w/2));for(let j=0;j<h;j++){const c=cs[Math.min(3,Math.floor(j/h*4+Math.random()*.6))];g.fillStyle=c;g.fillRect(p.x+i,by-j-1,1,1)}}
   g.globalAlpha=.12;g.fillStyle='#f2a23a';g.fillRect(p.x-6,by-16,w+12,16);g.globalAlpha=1},
 smoke(g,p){if(!RM||parts.length<1){if(Math.random()<.6)parts.push({x:p.x+Math.random()*(p.w||16),y:p.y||GY-30,r:1+Math.random()*2,a:.55,vx:.15+Math.random()*.25})}},
 heli(g,p){const x=p.x,y=p.y||20;rect(g,'#120c16',x-1,y-1,24,9);rect(g,'#b8211f',x,y,22,7);rect(g,'#7fb3c9',x+15,y+1,5,3);digits(g,'31',x+4,y+1,'#efe6d4');
   rect(g,'#3a3644',x+22,y+3,10,1);rect(g,'#8a8a96',x-4+(frame%2)*4,y-3,30,1);rect(g,'#3a3644',x+4,y+7,1,2);rect(g,'#3a3644',x+16,y+7,1,2);rect(g,'#3a3644',x+2,y+9,18,1)},
 person(g,p){
   if(p.who==='dec'){if(p.down)spriteDown(g,SPR.dec,p.x,GY+1,{});else sprite(g,SPR.dec,p.x,GY+1,{});return}
   if(p.who==='keys'){if(p.down)spriteDown(g,SPR.keys,p.x,GY+1,KEYSPAL);else sprite(g,SPR.keys,p.x,GY+1,KEYSPAL);return}
   const pre=PEOPLE[p.who]||{};
   const pal=Object.assign({H:'#2a1c14',J:'#56463a',L:'#2b2f24'},pre,p.c||{});
   let rows=SPR.gen;
   const kid=p.kid||pre.kid,big=p.big||pre.big;
   if(kid)rows=rows.filter((_,i)=>![4,9,13].includes(i));
   if(big){rows=rows.map(r=>r.slice(0,4)+r[3]+r.slice(4));rows.splice(12,0,rows[12],rows[12])}
   if(p.down){spriteDown(g,rows,p.x,GY+1,pal);return}
   sprite(g,rows,p.x,GY+1,pal);
   if(pre.ov)pre.ov(g,p.x,GY+1-rows.length)}
};
function drawSmoke(g){
  parts.forEach(s=>{s.y-=.35;s.x+=s.vx;s.r+=.05;s.a-=.006});
  parts=parts.filter(s=>s.a>0&&s.y>-10).slice(-140);
  parts.forEach(s=>{g.globalAlpha=Math.max(0,s.a);g.fillStyle='#6e6474';const r=Math.round(s.r);g.fillRect(Math.round(s.x-r),Math.round(s.y-r/2),r*2,r);g.fillRect(Math.round(s.x-r/2),Math.round(s.y-r),r,r*2)});
  g.globalAlpha=1;
}
function drawWeather(g,w){
  if(w==='rain'){g.fillStyle='#8aa0c8';g.globalAlpha=.55;drops.forEach(d=>{d[1]+=d[2];d[0]-=.6;if(d[1]>H){d[1]=-4;d[0]=Math.random()*(W+20)}g.fillRect(Math.round(d[0]),Math.round(d[1]),1,3)});g.globalAlpha=1}
  if(w==='fog'){g.globalAlpha=.25;g.fillStyle='#a89bb0';for(let y=50;y<H;y+=6)g.fillRect(((frame>>1)+y*3)%40-40,y,W+80,3);g.globalAlpha=1}
  if(w==='cold'){g.fillStyle='#dfe8f2';g.globalAlpha=.6;drops.forEach(d=>{d[1]+=d[2]*.25;d[0]+=Math.sin((frame+d[2]*9)/10)*.2;if(d[1]>H)d[1]=-2;g.fillRect(Math.round(d[0]),Math.round(d[1]),1,1)});g.globalAlpha=1}
}

/* v2: sets */
const INDOOR={interior:1,bay:1,counter:1};
function drawBay(g){
  r2(g,'#4a2420',0,0,W,GY-4);
  g.fillStyle='#3a1c19';for(let y=3;y<GY-4;y+=4)for(let x=((y>>2)%2)*4;x<W;x+=8)g.fillRect(x,y,1,1);
  for(let y=4;y<GY-4;y+=4){g.fillStyle='#3e1e1b';g.fillRect(0,y,W,1)}
  r2(g,'#120c16',96,14,62,GY-18);r2(g,'#1a1129',98,16,58,GY-20);
  g.fillStyle='#e6bf62';const rr=rng(5);for(let i=0;i<26;i++){g.globalAlpha=.5;g.fillRect(98+Math.floor(rr()*58),18+Math.floor(rr()*40),1,1)}g.globalAlpha=1;
  r2(g,'#2c2a30',98,16,58,4);for(let x=98;x<156;x+=6)r2(g,'#3a3644',x,16,1,4);
  r2(g,'#8a8a96',94,12,66,2);
  digits(g,'31',40,8,'#efe6d4');r2(g,'#e8312f',36,15,20,1);
  for(let i=0;i<3;i++){r2(g,'#6b5a4a',6+i*9,40,7,2);for(let j=0;j<5;j++)r2(g,j%2?'#8a1715':'#b8211f',6+i*9,42+j*2,7,2)}
  r2(g,'#1a1214',6,30,24,8);r2(g,'#3a2a2a',7,31,22,6);
  r2(g,'#3a3640',0,GY-4,W,H);r2(g,'#f2c14e',0,GY+2,W,1);g.fillStyle='#2e2a34';for(let x=0;x<W;x+=14)g.fillRect(x,GY-4,1,H);
  r2(g,'#d9d2c2',0,0,W,1);for(let x=20;x<W;x+=40){r2(g,'#3a3644',x,0,1,5);r2(g,'#f2d98a',x-2,5,5,1)}
}
function drawCounter(g){
  r2(g,'#2a1c22',0,0,W,GY-4);g.fillStyle='#22161c';for(let x=0;x<W;x+=10)g.fillRect(x,0,1,GY);
  for(let s=0;s<2;s++){r2(g,'#4a3428',10,22+s*16,60,2);for(let i=0;i<8;i++){r2(g,['#c9a24a','#7a3a2a','#d9d2c2','#5a7a5a'][(i+s)%4],12+i*7,16+s*16,5,6)}}
  r2(g,'#3a3644',112,0,1,12);r2(g,'#6b1a1a',108,12,9,11);r2(g,'#4a1010',108,14,9,1);r2(g,'#4a1010',108,19,9,1);r2(g,'#c9a24a',111,23,3,2);
  r2(g,'#120c16',86,26,20,10);r2(g,'#d9a948',88,28,16,6);
  r2(g,'#3a3044',0,GY-4,W,H);
}
function drawCounterFront(g){
  r2(g,'#120c16',0,GY-3,W,1);r2(g,'#6b4a34',0,GY-2,W,3);r2(g,'#4a3428',0,GY+1,W,H);
  g.fillStyle='#3a281e';for(let x=0;x<W;x+=16)g.fillRect(x,GY+1,1,H);
  [20,50,80,110,140].forEach(x=>r2(g,'#8a1715',x-3,GY+6,7,2));
  r2(g,'#8a8a96',38,GY-8,10,6);r2(g,'#6b6e78',38,GY-3,10,1);
}
function drawRoof(g){
  r2(g,'#3a3240',0,GY-6,W,H);r2(g,'#2a2430',0,GY-8,W,3);r2(g,'#4a4250',0,GY-9,W,1);
  r2(g,'#2a2430',118,GY-34,18,20);r2(g,'#3a3040',120,GY-32,14,16);for(let i=0;i<4;i++)r2(g,'#2a2430',121,GY-30+i*4,12,1);
  r2(g,'#3a3644',122,GY-14,1,8);r2(g,'#3a3644',132,GY-14,1,8);
  r2(g,'#4a4656',14,GY-14,14,8);r2(g,'#3a3644',15,GY-13,12,6);r2(g,'#6b6e78',18,GY-12,6,4);
}
function drawCranes(g,kind){const c=kind==='day'?'#6c7b8c':'#1a1224';[[20,26],[120,30]].forEach(([x,h])=>{r2(g,c,x,GY-h-14,2,h);r2(g,c,x-14,GY-h-14,34,2);r2(g,c,x+18,GY-h-12,1,10)})}
function r2(g,c,x,y,w,h){g.fillStyle=c;g.fillRect(x,y,w,h)}

/* v2: people */
const PEOPLE={
 rina:{H:'#3a2418',J:'#6b6a5a',L:'#2a2a30',s:'#c99a72',ov:(g,x,y)=>{r2(g,'#8a8a96',x-2,y+8,1,8);r2(g,'#8a8a96',x+8,y+8,1,8);r2(g,'#8a8a96',x-3,y+8,2,1);r2(g,'#8a8a96',x+8,y+8,2,1);r2(g,'#3a2418',x+6,y+3,2,4)}},
 mateo:{H:'#141012',J:'#4c5a3a',L:'#2b2f24',s:'#b07a52',ov:(g,x,y)=>{r2(g,'#2a2a30',x-3,y+8,12,1);r2(g,'#4a4656',x+7,y+7,3,1)}},
 rooster:{H:'#c0392b',J:'#2a2420',L:'#1f1f24',ov:(g,x,y)=>{r2(g,'#c0392b',x+3,y-2,1,3);r2(g,'#e8552a',x+3,y-3,1,1)}},
 nico:{H:'#20160f',J:'#24324a',L:'#2b2f3a',s:'#c08a64',ov:(g,x,y)=>{r2(g,'#8a8a96',x+2,y+6,1,2);r2(g,'#8a8a96',x+4,y+6,1,2);r2(g,'#b8211f',x+6,y+10,3,3);r2(g,'#efe6d4',x+7,y+11,1,1)}},
 dell:{H:'#8a8a8a',J:'#e8e2d2',L:'#2a2a30',s:'#d6a888',ov:(g,x,y)=>{r2(g,'#cfd8e2',x,y+9,1,2);r2(g,'#56463a',x+1,y+6,5,1)}},
 abbess:{H:'#e8e4dc',J:'#6b8aa8',L:'#6b8aa8',s:'#6b4630',ov:(g,x,y)=>{r2(g,'#8a6a4a',x,y+6,2,5);r2(g,'#8a6a4a',x+5,y+6,2,5);r2(g,'#c9a24a',x+3,y+8,1,2)}},
 sayer:{H:'#b7a68e',J:'#8a7a3a',L:'#8a7a3a',big:1,ov:(g,x,y)=>{r2(g,'#e8e2a0',x,y+12,8,1);r2(g,'#e8e2a0',x+1,y+17,2,1);r2(g,'#e8e2a0',x+5,y+17,2,1)}},
 kid:{H:'#2a1c14',J:'#5a3a6a',L:'#2b2f3a',kid:1}
};

/* v2: effects */
PROP.flash=function(g,p){if(frame%6<3){r2(g,'#fff6c0',p.x,p.y,2,2);r2(g,'#f2c14e',p.x-2,p.y,1,2);r2(g,'#f2c14e',p.x+3,p.y,1,2);r2(g,'#f2c14e',p.x,p.y-2,2,1);r2(g,'#f2c14e',p.x,p.y+3,2,1)}};
PROP.hit=function(g,p){if(frame%8<5){g.fillStyle='#ff5a3a';[[0,0],[-2,-1],[2,-2],[-1,2],[3,1]].forEach(([a,b])=>g.fillRect(p.x+a,p.y+b,1,1))}};
PROP.water_tower=function(g,p){r2(g,'#2a2430',p.x,GY-40,16,14);r2(g,'#3a3040',p.x+1,GY-39,14,12);r2(g,'#2a2430',p.x,GY-42,16,2);r2(g,'#2a2430',p.x+2,GY-26,1,20);r2(g,'#2a2430',p.x+13,GY-26,1,20)};

/* v5: image mode. Canvas is 640x360 device px, but all data coordinates live in a
   320x180 logical space (ctx scaled 2x). Sprites may be horizontal strips of frames. */
const BASE=(document.currentScript&&document.currentScript.src||'').replace(/engine\.js.*$/,'');
const IMG={};
function img(p){
  if(!IMG[p]){
    const i=new Image();
    try{i.crossOrigin='anonymous'}catch(e){}
    i.onload=()=>{i._lt=performance.now()};
    i.onerror=()=>{i._err=true};
    i.src=BASE+p;IMG[p]=i;
  }
  return IMG[p];
}
const loaded=i=>!!(i&&i.complete&&i.naturalWidth>0);
const failed=i=>!!(i&&(i._err||(i.complete&&!i.naturalWidth)));
const W2=320,H2=180;let parts2=[],drops2=[];
let T0=performance.now(); /* animation clock: restarts on render and on every page change */

const LOOP_POSES={stand:1,crutch:1,idle:1,walk:1,aim:1,guard:1,hurt:1,limp:1};
const DEF_FPS={stand:3,crutch:3,idle:3,walk:8};
/* v9 (192 px strips with in-betweens): faster playback so the extra frames read as smooth motion */
const HD_FPS={stand:6,crutch:6,idle:6,walk:12,aim:5,guard:5,hurt:5,limp:9};
/* v9: sprites are tinted by the room's light so they sit in the backdrop. scene.amb overrides; amb:false turns it off */
const BG_AMB={station:'#a6a6d6',docks:'#b0b0de',kitchen:'#ecdfd8',okoro:'#e6d6cc',dell:'#e6d6cc',counter:'#e6d6cc',agnes:'#e2d8d0',bay:'#dccfc6',alley:'#a2a2d0',street:'#a8a8d4',roof:'#a4a4d6',kess:'#dde6ea',pumphouse:'#cdc4bb',terminal:'#d8d3c8',market:'#dad0c8',achebe:'#dbe8f0'};
function ambOf(bg){bg=String(bg||'');if(BG_AMB[bg])return BG_AMB[bg];const b=bg.replace(/_(day|rain|fire)$/,'');if(!BG_AMB[b])return null;return /_day$/.test(bg)?null:/_fire$/.test(bg)?'#e8b494':BG_AMB[b]}
function poseOf(name){const k=String(name||'').lastIndexOf('_');return k<0?'':name.slice(k+1)}
function animFrame(p,pose,n,t,hd){
  if(p.frame!=null&&!isNaN(+p.frame))return Math.max(0,Math.min(n-1,+p.frame|0));
  if(n<=1)return 0;
  const loop=p.loop!=null?!!p.loop:!!(LOOP_POSES[pose]&&(hd||(pose!=='aim'&&pose!=='guard')));
  if(RM)return loop?0:n-1;
  const fps=+p.fps||(hd?(HD_FPS[pose]||12):(DEF_FPS[pose]||10));
  const idx=Math.floor(t/1000*fps);
  return loop?idx%n:Math.min(n-1,idx);
}
let FLASHCV=null;
function flashFrame(sp,sx,fh){
  if(!FLASHCV)FLASHCV=document.createElement('canvas');
  const t=FLASHCV;if(t.width!==fh||t.height!==fh){t.width=fh;t.height=fh}
  const c=t.getContext('2d');c.globalCompositeOperation='source-over';c.clearRect(0,0,fh,fh);
  c.drawImage(sp,sx,0,fh,fh,0,0,fh,fh);
  c.globalCompositeOperation='source-atop';c.fillStyle='rgba(255,255,255,.75)';c.fillRect(0,0,fh,fh);
  return t;
}
let AMBCV=null;
function ambFrame(sp,sx,fh,c){
  if(!AMBCV)AMBCV=document.createElement('canvas');
  const t=AMBCV;if(t.width!==fh||t.height!==fh){t.width=fh;t.height=fh}
  const x=t.getContext('2d');x.globalCompositeOperation='source-over';x.clearRect(0,0,fh,fh);
  x.drawImage(sp,sx,0,fh,fh,0,0,fh,fh);
  x.globalCompositeOperation='multiply';x.fillStyle=c;x.fillRect(0,0,fh,fh);
  x.globalCompositeOperation='destination-in';x.drawImage(sp,sx,0,fh,fh,0,0,fh,fh);
  x.globalCompositeOperation='source-over';
  return t;
}
const POR=['dec','keys','rina','mateo','rooster','nico','dell','abbess','sayer','agnes','keys_home','lowell','oscar','brandauer','iyer','kid'];
function drawSprite(g,p,feet){
  const now=performance.now(),base=img('spr/'+p.s+'.png');
  let sp=base,pose=poseOf(p.s),x=p.x,moving=false,walk=null,t0=Math.max(T0,base._lt||0);
  if(p.move&&p.move.to!=null){
    if(p.walkWith){
      const wn=typeof p.walkWith==='string'?p.walkWith:String(p.s).replace(/_[^_]*$/,'_walk');
      walk=img('spr/'+wn+'.png');
    }
    const secs=Math.max(.05,+p.move.secs||1);
    const mt0=Math.max(T0,base._lt||0,(walk&&loaded(walk)&&walk._lt)||0);
    const f=RM?1:Math.max(0,Math.min(1,(now-mt0)/1000/secs));
    x=Math.round(p.x+(p.move.to-p.x)*f);moving=f<1;
    if(moving&&walk&&loaded(walk)){sp=walk;pose='walk';t0=mt0}
  }
  if(!loaded(sp))return;
  const fh=sp.naturalHeight,n=Math.max(1,Math.round(sp.naturalWidth/fh));
  const hd=fh>100,oy=hd?-90.5:-90;
  const fi=animFrame(p,pose,n,Math.max(0,now-t0),hd),k=p.sc||1,fy=Math.round(feet+(p.z||0));x=Math.round(x);
  {const rw=Math.round((String(p.s).endsWith('_down')?26:12)*k);g.globalAlpha=.35;g.fillStyle='#000';g.fillRect(x-rw+2,fy-1,rw*2-4,1);g.fillRect(x-rw,fy,rw*2,1);g.fillRect(x-rw+2,fy+1,rw*2-4,1);g.globalAlpha=1;}
  let src=sp,sx=fi*fh;const sc_=S.scene||{},amb=sc_.amb===false?null:(S.amb||sc_.amb||ambOf(S.bg||sc_.bg));
  g.save();g.translate(x,fy);g.scale(p.flip?-k:k,k);
  if(amb&&hd){let a=null;try{a=ambFrame(sp,sx,fh,amb)}catch(e){}if(a)g.drawImage(a,0,0,fh,fh,-48,oy,96,96);else g.drawImage(src,sx,0,fh,fh,-48,oy,96,96)}
  else g.drawImage(src,sx,0,fh,fh,-48,oy,96,96);
  if(p.hit&&frame%8<4){g.globalAlpha=.5;g.drawImage(flashFrame(sp,sx,fh),0,0,fh,fh,-48,oy,96,96);g.globalAlpha=1}
  g.restore();
}
function drawImageScene(g){
  const sc=S.scene,feet=sc.feet||160,bg=img('bg/'+(S.bg||sc.bg)+'.png');
  g.imageSmoothingEnabled=false;
  if(loaded(bg))g.drawImage(bg,0,0,W2,H2);else{g.fillStyle='#120c16';g.fillRect(0,0,W2,H2)}
  const ps=S.props||[];
  ps.filter(p=>p.t==='glow').forEach(p=>{const r=g.createRadialGradient(p.x,p.y,0,p.x,p.y,p.r||30);r.addColorStop(0,p.c||'rgba(255,200,120,.35)');r.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=r;g.fillRect(p.x-(p.r||30),p.y-(p.r||30),(p.r||30)*2,(p.r||30)*2)});
  const sprites=ps.filter(p=>p.t==='p').sort((a,b)=>(a.z||0)-(b.z||0));
  sprites.forEach(p=>{try{drawSprite(g,p,feet)}catch(e){}});
  /* fire: half-logical-pixel cells so flames are fine-grained at 2x */
  ps.filter(p=>p.t==='fire').forEach(p=>{const w=p.w||10,by=p.y||feet;const cs=['#fff2a0','#f8c040','#f07a2a','#c02818'];
    for(let i=0;i<w*2;i++){const h=8+Math.floor(Math.random()*(20+w));for(let j=0;j<h;j++){g.fillStyle=cs[Math.min(3,Math.floor(j/h*4+Math.random()*.5))];g.fillRect(p.x+i/2,by-(j+1)/2,.5,.5)}}});
  ps.filter(p=>p.t==='smoke').forEach(p=>{if(Math.random()<.7)parts2.push({x:p.x+Math.random()*(p.w||20),y:p.y||feet-40,r:2+Math.random()*3,a:.5,vx:.2+Math.random()*.3})});
  parts2.forEach(q=>{q.y-=.5;q.x+=q.vx;q.r+=.08;q.a-=.006});parts2=parts2.filter(q=>q.a>0).slice(-180);
  parts2.forEach(q=>{g.globalAlpha=q.a;g.fillStyle='#7a7084';g.beginPath();g.arc(q.x,q.y,q.r,0,7);g.fill()});g.globalAlpha=1;
  ps.filter(p=>p.t==='flash').forEach(p=>{if(frame%6<3){g.fillStyle='#fff6c0';g.fillRect(p.x-3,p.y-3,6,6);g.fillStyle='rgba(255,220,120,.7)';g.fillRect(p.x-10,p.y-1,20,3);g.fillRect(p.x-1,p.y-10,3,20);g.globalAlpha=.22;g.fillStyle='#ffd070';g.beginPath();g.arc(p.x,p.y,34,0,7);g.fill();g.globalAlpha=1}});
  ps.filter(p=>p.t==='hit').forEach(p=>{if(frame%8<5){g.fillStyle='#ff5a3a';[[0,0],[-5,-3],[5,-4],[-3,5],[6,2],[1,-7],[-6,1]].forEach(([a,b])=>g.fillRect(p.x+a,p.y+b,1.5,1.5))}});
  ps.filter(p=>p.t==='light').forEach(p=>{if(!p.blink||frame%(p.blink)<p.blink/2){g.globalAlpha=p.a||.25;g.fillStyle=p.c||'#ff3030';g.fillRect(0,0,W2,H2);g.globalAlpha=1}});
  if(sc.weather==='rain'){
    if(!drops2.length)for(let i=0;i<150;i++)drops2.push([Math.random()*W2,Math.random()*H2,3+Math.random()*3]);
    g.fillStyle='#b4c8ec';g.globalAlpha=.55;
    drops2.forEach(d=>{d[1]+=d[2];d[0]-=.8;if(d[1]>H2){d[1]=-6;d[0]=Math.random()*(W2+30)}g.fillRect(Math.round(d[0]*2)/2,Math.round(d[1]*2)/2,1,3)});
    g.globalAlpha=1}
  if(sc.tint){g.globalAlpha=sc.tint[1]||.15;g.fillStyle=sc.tint[0];g.fillRect(0,0,W2,H2);g.globalAlpha=1}
}

/* v9.1: on a narrow screen (a phone) the view zooms in on the people so they are not tiny.
   Returns [zoom, left, top] in logical px. scene.zoom: false = never, a number = force it. scene.cam = centre x. */
function viewOf(cv){
  const sc=S.scene||{},n=Math.max(1,Math.round(cv.width/W2)),feet=sc.feet||160;
  if(sc.zoom===false)return[1,0,0];
  const ps=(S.props||[]).filter(p=>p.t==='p');if(!ps.length)return[1,0,0];
  let lo=1e9,hi=-1e9;ps.forEach(p=>{[p.x,p.move&&p.move.to].forEach(x=>{if(x!=null&&!isNaN(+x)){lo=Math.min(lo,+x);hi=Math.max(hi,+x)}})});
  const fit=W2/(hi-lo+92);let z=1;
  if(typeof sc.zoom==='number')z=Math.max(1,Math.min(2,sc.zoom));
  else if((cv.clientWidth||640)<480){let odd=0;for(let m=2*n;m>n;m--){const c=m/n;if(c>fit)continue;if(m%2===0){z=c;break}if(!odd)odd=c}if(z===1&&odd)z=odd}
  if(z===1)return[1,0,0];
  const vw=W2/z,vh=H2/z,cx=sc.cam!=null&&!isNaN(+sc.cam)?+sc.cam:(lo+hi)/2;
  return[z,Math.max(0,Math.min(W2-vw,cx-vw/2)),Math.max(0,Math.min(H2-vh,feet-84))];
}
function drawScene(){
  const cv=CV;if(!cv)return;
  const g=cv.getContext('2d');
  g.setTransform(1,0,0,1,0,0);g.imageSmoothingEnabled=false;
  if(S.scene.bg){
    const k=cv.width/W2,v=viewOf(cv),kz=k*v[0];
    g.fillStyle='#120c16';g.fillRect(0,0,cv.width,cv.height);
    g.setTransform(kz,0,0,kz,-Math.round(v[1]*kz),-Math.round(v[2]*kz));g.imageSmoothingEnabled=false;
    try{drawImageScene(g)}catch(e){}
    g.setTransform(1,0,0,1,0,0);return}
  const sc=S.scene,set=sc.set||'street',sky=sc.sky||'night',ind=INDOOR[set];
  drawSky(g,ind?'indoor':sky);
  if(set==='interior')drawInterior(g);
  else if(set==='bay')drawBay(g);
  else if(set==='counter')drawCounter(g);
  else{drawSkyline(g,sky);if(set==='street')drawNear(g);if(set==='dock')drawCranes(g,sky)}
  if(set==='roof')drawRoof(g);else if(!ind||set==='interior')drawGround(g,set);
  const ps=S.props||[];
  ps.filter(p=>p.t!=='person'&&p.t!=='fire'&&!p.front).forEach(p=>PROP[p.t]&&PROP[p.t](g,p));
  drawSmoke(g);
  ps.filter(p=>p.t==='fire').forEach(p=>PROP.fire(g,p));
  ps.filter(p=>p.t==='person').forEach(p=>PROP.person(g,p));
  if(set==='counter')drawCounterFront(g);
  ps.filter(p=>p.front).forEach(p=>PROP[p.t]&&PROP[p.t](g,p));
  drawWeather(g,sc.weather);
  if(sky==='night'&&!ind){g.globalAlpha=.08;g.fillStyle='#000';for(let y=0;y<H;y+=2)g.fillRect(0,y,W,1);g.globalAlpha=1}
}

/* ---------- v5: sound (WebAudio, all synthesized) ---------- */
const AU={ctx:null,master:null,noise:null,on:false,amb:null,ambName:''};
try{AU.on=localStorage.getItem('gz_sound')==='1'}catch(e){}
function auEnsure(){
  try{
    const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return null;
    if(!AU.ctx){
      const c=new AC();
      const comp=c.createDynamicsCompressor();
      comp.threshold.value=-14;comp.knee.value=20;comp.ratio.value=12;comp.attack.value=.003;comp.release.value=.2;
      const m=c.createGain();m.gain.value=.35;m.connect(comp);comp.connect(c.destination);
      const len=c.sampleRate*2,buf=c.createBuffer(1,len,c.sampleRate),d=buf.getChannelData(0);
      for(let i=0;i<len;i++)d[i]=Math.random()*2-1;
      AU.ctx=c;AU.master=m;AU.noise=buf;
    }
    if(AU.ctx.state==='suspended'){const pr=AU.ctx.resume();if(pr&&pr.catch)pr.catch(()=>{})}
    return AU.ctx;
  }catch(e){return null}
}
function auRunning(){return !!(AU.on&&AU.ctx&&AU.ctx.state==='running')}
/* envelope: linear attack, optional hold, exponential decay to silence at t+dur */
function env(t,a,peak,dur,hold,dest){
  const c=AU.ctx,g=c.createGain(),end=t+dur;
  g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(peak,t+a);
  if(hold)g.gain.setValueAtTime(peak,t+a+hold);
  g.gain.exponentialRampToValueAtTime(.0001,end);
  g.connect(dest||AU.master);return g;
}
function tone(type,f0,f1,t,dur,vol,a,hold){
  const c=AU.ctx,o=c.createOscillator();o.type=type;
  o.frequency.setValueAtTime(f0,t);if(f1!==f0)o.frequency.exponentialRampToValueAtTime(f1,t+dur);
  o.connect(env(t,a||.004,vol,dur,hold));o.start(t);o.stop(t+dur+.05);
}
function noise(t,dur,vol,ftype,f0,f1,q,a){
  const c=AU.ctx,s=c.createBufferSource();s.buffer=AU.noise;
  const f=c.createBiquadFilter();f.type=ftype||'lowpass';f.frequency.setValueAtTime(f0||1000,t);
  if(f1&&f1!==f0)f.frequency.exponentialRampToValueAtTime(f1,t+dur);
  f.Q.value=q||.7;s.connect(f);f.connect(env(t,a||.003,vol,dur));
  s.start(t,Math.random());s.stop(t+dur+.05);
}
function shot(t,v){noise(t,.16,.8*v,'bandpass',3000,700,.6);noise(t,.05,.5*v,'highpass',4000,4000);tone('sine',95,32,t,.32,.9*v)}
const SFX={
  punch(t){tone('sine',160,50,t,.13,.9);noise(t,.09,.5,'lowpass',1400,300)},
  kick(t){tone('sine',110,32,t,.28,1);noise(t,.2,.45,'lowpass',900,180)},
  shot(t){shot(t,1)},
  smg(t){shot(t,.8);shot(t+.07,.8);shot(t+.14,.8)},
  horn(t){tone('sawtooth',392,392,t,.85,.3,.03,.6);tone('sawtooth',494,494,t,.85,.3,.03,.6);tone('square',196,196,t,.85,.12,.03,.6)},
  radio(t){tone('square',1700,1700,t,.02,.25);noise(t+.03,.28,.3,'bandpass',2800,2800,1.2,.01);tone('square',1100,1100,t+.32,.03,.2)},
  hit(t){noise(t,.11,.75,'bandpass',1900,500,.8);tone('triangle',220,70,t,.16,.8)},
  door(t){for(let i=0;i<6;i++)noise(t+i*.04,.06,.3,'bandpass',1500+Math.random()*2500,1000,7);
    tone('square',180,150,t,.2,.12);noise(t+.26,.2,.7,'lowpass',700,150);tone('sine',80,35,t+.26,.35,1)},
  glass(t){for(let i=0;i<12;i++){const d=Math.random()*.4;noise(t+d,.05+Math.random()*.06,.28,'highpass',4500+Math.random()*3000,6000,1);
    if(i%3===0)tone('sine',3000+Math.random()*3500,2500,t+d,.08,.08)}},
  siren(t){const c=AU.ctx,o=c.createOscillator();o.type='triangle';
    o.frequency.setValueAtTime(600,t);o.frequency.linearRampToValueAtTime(1000,t+.75);o.frequency.linearRampToValueAtTime(600,t+1.5);
    const g=c.createGain();g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(.3,t+.05);g.gain.setValueAtTime(.3,t+1.4);g.gain.linearRampToValueAtTime(.0001,t+1.5);
    o.connect(g);g.connect(AU.master);o.start(t);o.stop(t+1.55)},
  beep(t){tone('square',880,880,t,.07,.16)}
};
function sfxPlay(names){
  if(!names||!AU.on||!AU.ctx)return;
  const go=()=>(Array.isArray(names)?names:[names]).forEach(n=>{try{if(SFX[n])SFX[n](AU.ctx.currentTime+.01)}catch(e){}});
  if(AU.ctx.state==='running')go();else{try{Promise.resolve(AU.ctx.resume()).then(go).catch(()=>{})}catch(e){}}
}
/* ambient loops: each builder returns {stop()} */
function ambBus(){
  const c=AU.ctx,bus=c.createGain(),nodes=[],timers=[];bus.gain.setValueAtTime(.0001,c.currentTime);bus.gain.linearRampToValueAtTime(1,c.currentTime+.4);bus.connect(AU.master);
  const api={bus,nodes,timers,
    noiseLoop(ftypes,gain){let last=c.createBufferSource();last.buffer=AU.noise;last.loop=true;const src=last;
      ftypes.forEach(([ty,f,q])=>{const b=c.createBiquadFilter();b.type=ty;b.frequency.value=f;b.Q.value=q||.7;last.connect(b);last=b});
      const g=c.createGain();g.gain.value=gain;last.connect(g);g.connect(bus);src.start();nodes.push(src);return g},
    osc(type,f,gain){const o=c.createOscillator();o.type=type;o.frequency.value=f;const g=c.createGain();g.gain.value=gain;o.connect(g);g.connect(bus);o.start();nodes.push(o);return o},
    stop(){timers.forEach(clearInterval);try{bus.gain.cancelScheduledValues(c.currentTime);bus.gain.setValueAtTime(bus.gain.value,c.currentTime);bus.gain.linearRampToValueAtTime(.0001,c.currentTime+.15)}catch(e){}
      setTimeout(()=>{nodes.forEach(n=>{try{n.stop()}catch(e){}});try{bus.disconnect()}catch(e){}},250)}};
  return api;
}
const AMB={
  rain(){const a=ambBus();a.noiseLoop([['highpass',900],['lowpass',7000]],.16);a.noiseLoop([['lowpass',420]],.1);return a},
  fire(){const a=ambBus();a.noiseLoop([['lowpass',650]],.1);
    a.timers.push(setInterval(()=>{try{if(AU.ctx&&AU.ctx.state==='running'&&Math.random()<.4){const t=AU.ctx.currentTime;noise(t,.015+Math.random()*.03,.12+Math.random()*.2,'highpass',2000+Math.random()*3000,2500,1)}}catch(e){}},90));return a},
  city(){const a=ambBus();a.noiseLoop([['lowpass',170]],.32);a.osc('sine',55,.07);a.osc('sine',82,.025);
    const h=a.osc('sawtooth',110,.01);return a},
  hum(){const a=ambBus();a.osc('sine',60,.09);a.osc('sine',120,.06);a.osc('sine',180,.03);a.osc('triangle',240,.012);
    a.noiseLoop([['bandpass',3500,3]],.01);return a}
};
function ambStop(){if(AU.amb){try{AU.amb.stop()}catch(e){}AU.amb=null}AU.ambName=''}
function ambApply(){
  try{
    const name=(S&&S.scene&&S.scene.ambient)||'';
    if(!AU.on||!AU.ctx||!name||!AMB[name]){ambStop();return}
    if(AU.amb&&AU.ambName===name)return;
    ambStop();AU.amb=AMB[name]();AU.ambName=name;
  }catch(e){}
}
function sndLabel(){return AU.on?'SOUND ON':'SOUND OFF'}
function sndRefresh(){try{document.querySelectorAll('.gz button.snd').forEach(b=>{b.textContent=sndLabel();b.setAttribute('aria-pressed',AU.on?'true':'false')})}catch(e){}}
function sndToggle(){
  AU.on=!AU.on;
  try{localStorage.setItem('gz_sound',AU.on?'1':'0')}catch(e){}
  sndRefresh();
  if(AU.on){
    const c=auEnsure();ambApply();
    if(c){try{Promise.resolve(c.resume()).then(()=>sfxPlay('beep')).catch(()=>{})}catch(e){}}
  }else ambStop();
}

const LOOKS={
 dec:{skin:'#e0b48c',hair:'#141018',style:'cap',cap:'#2b2b36',top:'#8c8f99',bg:'#3a1a1a',eyes:'#3f9a5a',extra:'chrome'},
 keys:{skin:'#e9c7a8',hair:'#1b1020',style:'bob',top:'#2b1d33',bg:'#3a2245'},
 rina:{skin:'#c99a72',hair:'#3a2418',style:'pony',top:'#6b5a3a',bg:'#3a2d22'},
 mateo:{skin:'#b07a52',hair:'#141012',style:'buzz',top:'#4c5a3a',bg:'#26301f'},
 rooster:{skin:'#e0b48c',hair:'#c0392b',style:'mohawk',top:'#2a2420',bg:'#3a1d1a'},
 nico:{skin:'#c08a64',hair:'#20160f',style:'short',top:'#24324a',bg:'#1d2a3a',extra:'stetho'},
 dell:{skin:'#d6a888',hair:'#8a8a8a',style:'buzz',top:'#e8e2d2',bg:'#3a2a22',extra:'chrome'},
 abbess:{skin:'#6b4630',hair:'#e8e4dc',style:'short',top:'#6b8aa8',bg:'#22303a'},
 sayer:{skin:'#d6a888',hair:'#b7a68e',style:'short',top:'#8a7a3a',bg:'#2e2a1a'}
};
function face(cv,L){
  const g=cv.getContext('2d');g.imageSmoothingEnabled=false;const r=(c,x,y,w,h)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};
  r(L.bg||'#2a2030',0,0,16,16);r(L.top||'#444',2,13,12,3);r(L.top||'#444',4,12,8,1);
  r(L.skin||'#c99a72',6,11,4,2);r(L.skin||'#c99a72',4,4,8,8);r('rgba(0,0,0,.18)',11,5,1,7);
  r('#120c16',5,7,2,1);r('#120c16',9,7,2,1);r('#f4efe6',6,7,1,1);r('#f4efe6',10,7,1,1);
  if(L.eyes){r(L.eyes,5,7,1,1);r(L.eyes,9,7,1,1)}
  r('rgba(0,0,0,.35)',7,10,2,1);const h=L.hair||'#222';
  switch(L.style){
    case 'cap':r(L.cap||'#2b2b36',3,2,10,3);r('#120c16',3,4,10,1);r(L.cap||'#2b2b36',2,4,2,1);r(h,4,5,1,3);r(h,11,5,1,3);break;
    case 'bob':r(h,3,2,10,3);r(h,3,4,2,8);r(h,11,4,2,8);r(h,5,4,4,2);break;
    case 'mohawk':r(h,7,0,2,5);break;
    case 'buzz':r(h,4,3,8,2);break;
    case 'pony':r(h,4,2,8,3);r(h,4,4,1,3);r(h,12,4,2,6);break;
    default:r(h,4,2,8,3);r(h,4,4,1,2);r(h,11,4,1,2);
  }
  if(L.extra==='stetho'){r('#8a8a96',5,12,1,2);r('#8a8a96',10,12,1,2);r('#8a8a96',6,14,4,1)}
  if(L.extra==='chrome'){r('#cfd8e2',2,14,1,1);r('#cfd8e2',13,14,1,1);r('#cfd8e2',3,13,1,1)}
}

const CSS=`.gz{background:#120c16;color:#efe6d4;border-radius:12px;padding:10px;font-family:ui-monospace,Menlo,Consolas,monospace}
.gz canvas{width:100%;aspect-ratio:160/96;image-rendering:pixelated;display:block;border-radius:6px}
.gz .row{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:13px}
.gz .bar{height:8px;background:#2d2333;border-radius:2px;flex:1}
.gz .bar i{display:block;height:100%;border-radius:2px}
.gz .chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.gz .chip{font-size:12px;padding:2px 6px;border-radius:4px;border:1px solid #3b2c44}
.gz .chip.now{border-color:#f2c14e;color:#f2c14e}.gz .chip.foe{border-color:#7a2a2a}.gz .chip.out{text-decoration:line-through;opacity:.5}
.gz .box{border:2px solid #efe6d4;border-radius:4px;padding:10px;margin-top:8px;font-size:15px;line-height:1.5}
.gz .box b{color:#e8312f;font-weight:400}
.gz .box{position:relative;cursor:pointer;min-height:120px}
.gz .pg{display:flex;justify-content:space-between;align-items:center;margin-top:6px;font-size:13px;color:#a89bb0}
.gz .pg button,.gz .pg button:hover{background:#2a1f33!important;color:#f4ecdb!important;border:1px solid #5a4466!important;opacity:1!important;font-family:inherit!important;padding:6px 12px!important;min-height:36px!important}
.gz .nx{position:absolute;right:8px;bottom:4px;color:#e8312f;animation:gzb .7s steps(2) infinite}
@keyframes gzb{50%{transform:translateY(3px)}}
.gz .rl{display:block;margin-top:6px;font-size:13px;color:#f2c14e}
.gz .tb{display:flex;gap:10px;align-items:flex-start}
.gz .tb canvas{width:52px;height:52px;aspect-ratio:1;flex:none;border:2px solid #efe6d4;border-radius:4px}
.gz .ask{color:#f2c14e;display:block;margin-top:4px}
.gz .roll{margin-top:8px;font-size:13px;color:#f2c14e}
.gz button.ch,.gz button.ch:hover{display:block!important;width:100%!important;text-align:left!important;margin-top:8px!important;background:#2a1f33!important;color:#f4ecdb!important;opacity:1!important;border:2px solid #8a6a9a!important;border-radius:6px!important;font-size:15px!important;line-height:1.35!important;padding:12px!important;height:auto!important;font-family:inherit!important}
.gz button.ch span{color:#e8312f}
.gz .own{display:flex;gap:6px;margin-top:10px}
.gz .own input{flex:1;font-size:16px}
.gz button.go,.gz button.go:hover{background:#e8312f!important;color:#fff!important;opacity:1!important;border:0!important;font-family:inherit!important;padding:0 14px!important}
.gz .err{font-size:13px;color:#ff8a7a;min-height:16px;margin-top:4px}
.gz .rr{display:flex;align-items:center;gap:8px}
.gz button.snd,.gz button.snd:hover{background:#2a1f33!important;color:#f4ecdb!important;border:1px solid #5a4466!important;opacity:1!important;font-family:inherit!important;font-size:11px!important;min-height:36px!important;min-width:44px!important;padding:0 8px!important;border-radius:6px!important}
.gz .tb canvas.pf{image-rendering:pixelated}`;
function bar(label,v,color){if(!v)return'';const [a,b]=v;return '<div class="row" style="margin-top:4px"><span style="width:34px">'+label+'</span><div class="bar"><i style="width:'+Math.max(0,Math.min(100,a/b*100))+'%;background:'+color+'"></i></div><span>'+esc(a)+'/'+esc(b)+'</span></div>'}
function send(t){try{if(typeof window.sendPrompt==='function')window.sendPrompt(t)}catch(e){}}
let GEN=0;
function render(el,data){
  const myGen=++GEN;
  S={scene:data.scene||{}};
  S.props=S.scene.props||[];S.bg=S.scene.bg;S.amb=null;
  parts=[];drops=[];parts2=[];drops2=[];T0=performance.now();
  if(!document.getElementById('gz-css')){const st=document.createElement('style');st.id='gz-css';st.textContent=CSS;document.head.appendChild(st)}
  const b=data.bars||{};
  const pages=(data.pages&&data.pages.length?data.pages:[{who:data.who,text:data.text||'',roll:data.roll,face:data.face}]);
  el.innerHTML='<div class="gz">'+
    '<div class="row" style="margin-bottom:6px"><span style="color:#e8312f">'+esc(data.title||S.scene.place||'')+'</span><span class="rr" style="padding-right:96px"><span>'+esc(data.right||'')+'</span></span></div>'+
    (S.scene.bg?'<canvas width="640" height="360" style="aspect-ratio:320/180" role="img" aria-label="'+esc(S.scene.place||'Scene')+'"></canvas>':'<canvas width="160" height="96" role="img" aria-label="'+esc(S.scene.place||'Scene')+'"></canvas>')+
    '<div style="margin-top:4px">'+bar('HP',b.hp,'#e8312f')+bar('SP',b.sp,'#b9b3a6')+bar('HUM',b.hum,'#56c2c4')+'</div>'+
    (data.order?'<div class="chips">'+data.order.map(o=>'<span class="chip'+(o.now?' now':'')+(o.foe?' foe':'')+(o.out?' out':'')+'">'+esc(o.n)+(o.i!=null?' '+esc(o.i):'')+'</span>').join('')+'</div>':'')+
    (data.chips?'<div class="chips">'+data.chips.map(c=>'<span class="chip">'+esc(c)+'</span>').join('')+'</div>':'')+
    '<div class="box" role="button" tabindex="0" aria-label="Next page"></div><div class="pg"><button class="pv">\u25c0 Back</button><span class="pn"></span><button class="snd" aria-pressed="'+(AU.on?'true':'false')+'" aria-label="Toggle sound">'+sndLabel()+'</button><button class="nxb">Next \u25b6</button></div>'+
    (data.choices||[]).map((c,i)=>'<button class="ch" data-i="'+i+'"><span>\u25b6</span> '+esc(c)+' \u2197</button>').join('')+
    '<div class="own"><input placeholder="Or write your own\u2026" aria-label="Write your own move"><button class="go">Send \u2197</button></div><div class="err"></div></div>';
  CV=el.querySelector('.gz canvas');
  /* keep every logical pixel a whole number of device pixels */
  const fitGrid=()=>{try{if(!S.scene.bg)return;const w=CV.parentElement.clientWidth,dpr=window.devicePixelRatio||1,n=Math.max(1,Math.floor(w*dpr/320)),cw=n*320/dpr;CV.style.width=cw+'px';CV.style.height=(cw*180/320)+'px';CV.style.margin='0 auto';const bw=Math.max(2,Math.min(8,n))*320;if(CV.width!==bw){CV.width=bw;CV.height=bw*180/320}}catch(e){}};
  fitGrid();try{window.addEventListener('resize',fitGrid)}catch(e){}
  const box=el.querySelector('.box'),pn=el.querySelector('.pn');let cur=0,shown=-1;
  function portrait(P){
    const pc=box.querySelector('canvas.pf');if(!pc)return;
    try{
      const pf=P.face||LOOKS[String(P.who||'').toLowerCase()];
      const nm=String(P.por||P.who||'').toLowerCase().replace(/[^a-z0-9_-]/g,'');
      const tryImg=nm&&(P.por||(!P.face&&POR.indexOf(nm)>=0));
      const drawFace=()=>{if(pf){pc.width=16;pc.height=16;pc.style.display='';face(pc,pf)}else pc.style.display='none'};
      const drawIm=im=>{pc.width=128;pc.height=128;pc.style.display='';const c=pc.getContext('2d');c.imageSmoothingEnabled=false;c.drawImage(im,0,0,128,128)};
      if(!tryImg){drawFace();return}
      const im=img('por/'+nm+'.png');
      if(loaded(im))drawIm(im);
      else if(failed(im))drawFace();
      else{drawFace();
        im.addEventListener('load',()=>{try{if(pc.isConnected&&loaded(im))drawIm(im)}catch(e){}});
        im.addEventListener('error',()=>{try{if(pc.isConnected)drawFace()}catch(e){}})}
    }catch(e){}
  }
  function show(i){
    cur=Math.max(0,Math.min(pages.length-1,i));const P=pages[cur],last=cur===pages.length-1;
    const nm0=String(P.por||P.who||'').toLowerCase();
    const wantPf=!!(P.face||LOOKS[String(P.who||'').toLowerCase()]||nm0);
    box.innerHTML='<div class="tb">'+(wantPf?'<canvas class="pf" width="16" height="16"></canvas>':'')+'<div>'+(P.who?'<b>'+esc(P.who)+':</b> ':'')+esc(P.text||'')+(P.roll?'<span class="rl">\ud83c\udfb2 '+esc(P.roll)+'</span>':'')+(last?'<span class="ask">'+esc(data.ask||'What do you do?')+'</span>':'')+'</div></div>'+(last?'':'<span class="nx">\u25bc</span>');
    portrait(P);
    pn.textContent=(cur+1)+' / '+pages.length;
    el.querySelector('.pv').style.visibility=cur?'visible':'hidden';el.querySelector('.nxb').style.visibility=last?'hidden':'visible';
    if(cur!==shown){
      shown=cur;
      let pr=S.scene.props||[],pb=S.scene.bg,pa=null;
      for(let k=0;k<=cur;k++){if(pages[k]&&pages[k].props)pr=pages[k].props;if(pages[k]&&pages[k].bg){pb=pages[k].bg;pa=pages[k].amb||null}}
      S.bg=pb;S.amb=pa;
      if(pr!==S.props)T0=performance.now();
      S.props=pr;
      if(P.sfx)sfxPlay(P.sfx);
    }
  }
  /* iOS: audio may only start inside a user gesture, so wake it on the first tap in the widget */
  el.addEventListener('click',()=>{try{if(AU.on&&(!AU.ctx||AU.ctx.state!=='running')){auEnsure();ambApply()}}catch(e){}},true);
  el.querySelector('button.snd').addEventListener('click',e=>{e.stopPropagation();try{sndToggle()}catch(x){}});
  box.addEventListener('click',()=>show(cur+1));box.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();show(cur+1)}});
  el.querySelector('.pv').addEventListener('click',()=>show(cur-1));el.querySelector('.nxb').addEventListener('click',()=>show(cur+1));
  show(0);
  el.querySelectorAll('button.ch').forEach(bt=>bt.addEventListener('click',()=>{sfxPlay('beep');send(data.choices[+bt.dataset.i])}));
  const inp=el.querySelector('.own input'),err=el.querySelector('.err');
  inp.addEventListener('input',()=>err.textContent='');
  const go=()=>{const t=inp.value.trim();if(!t){err.textContent='Write a move first';return}send(t)};
  el.querySelector('button.go').addEventListener('click',go);
  inp.addEventListener('keydown',e=>{if(e.key==='Enter')go()});
  buildWorld(S.scene);
  ambApply();
  if(RM){for(let i=0;i<30;i++)drawScene()}else{let lt=0;const loop=ts=>{if(myGen!==GEN)return;if(!lt||ts-lt>=62){lt=ts||1;frame++;try{drawScene()}catch(e){}}requestAnimationFrame(loop)};requestAnimationFrame(loop)}
}
window.GZ={render,version:'9.2',_sfx:{play:sfxPlay,names:Object.keys(SFX),ambients:Object.keys(AMB),AU,ensure:auEnsure,toggle:sndToggle}};
})();
