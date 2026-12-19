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
   if(p.who==='dec'){sprite(g,SPR.dec,p.x,GY+1,{});return}
   if(p.who==='keys'){sprite(g,SPR.keys,p.x,GY+1,KEYSPAL);return}
   const pal=Object.assign({H:'#2a1c14',J:'#56463a',L:'#2b2f24'},p.c||{});
   let rows=SPR.gen;
   if(p.kid)rows=rows.filter((_,i)=>![4,9,13].includes(i));
   if(p.big){rows=rows.map(r=>r.slice(0,4)+r[3]+r.slice(4));rows.splice(12,0,rows[12],rows[12])}
   if(p.down){spriteDown(g,rows,p.x,GY+1,pal);return}
   sprite(g,rows,p.x,GY+1,pal)}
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
function drawScene(){
  const cv=CV,g=cv.getContext('2d');g.imageSmoothingEnabled=false;
  const sc=S.scene,set=sc.set||'street',sky=sc.sky||'night';
  drawSky(g,set==='interior'?'indoor':sky);
  if(set==='interior')drawInterior(g);
  else{drawSkyline(g,sky);if(set==='street')drawNear(g)}
  drawGround(g,set);
  const ps=sc.props||[];
  ps.filter(p=>p.t!=='person'&&p.t!=='fire').forEach(p=>PROP[p.t]&&PROP[p.t](g,p));
  drawSmoke(g);
  ps.filter(p=>p.t==='fire').forEach(p=>PROP.fire(g,p));
  ps.filter(p=>p.t==='person').forEach(p=>PROP.person(g,p));
  drawWeather(g,sc.weather);
  if(sky==='night'&&set!=='interior'){g.globalAlpha=.08;g.fillStyle='#000';for(let y=0;y<H;y+=2)g.fillRect(0,y,W,1);g.globalAlpha=1}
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
.gz .ask{color:#f2c14e;display:block;margin-top:4px}
.gz .roll{margin-top:8px;font-size:13px;color:#f2c14e}
.gz button.ch,.gz button.ch:hover{display:block!important;width:100%!important;text-align:left!important;margin-top:8px!important;background:#2a1f33!important;color:#f4ecdb!important;opacity:1!important;border:2px solid #8a6a9a!important;border-radius:6px!important;font-size:15px!important;line-height:1.35!important;padding:12px!important;height:auto!important;font-family:inherit!important}
.gz button.ch span{color:#e8312f}
.gz .own{display:flex;gap:6px;margin-top:10px}
.gz .own input{flex:1;font-size:16px}
.gz button.go,.gz button.go:hover{background:#e8312f!important;color:#fff!important;opacity:1!important;border:0!important;font-family:inherit!important;padding:0 14px!important}
.gz .err{font-size:13px;color:#ff8a7a;min-height:16px;margin-top:4px}`;
function bar(label,v,color){if(!v)return'';const [a,b]=v;return '<div class="row" style="margin-top:4px"><span style="width:34px">'+label+'</span><div class="bar"><i style="width:'+Math.max(0,Math.min(100,a/b*100))+'%;background:'+color+'"></i></div><span>'+esc(a)+'/'+esc(b)+'</span></div>'}
function send(t){if(typeof window.sendPrompt==='function')window.sendPrompt(t)}
function render(el,data){
  S={scene:data.scene||{}};
  if(!document.getElementById('gz-css')){const st=document.createElement('style');st.id='gz-css';st.textContent=CSS;document.head.appendChild(st)}
  const b=data.bars||{};
  el.innerHTML='<div class="gz">'+
    '<div class="row" style="margin-bottom:6px"><span style="color:#e8312f">'+esc(data.title||S.scene.place||'')+'</span><span>'+esc(data.right||'')+'</span></div>'+
    '<canvas width="160" height="96" role="img" aria-label="'+esc(S.scene.place||'Scene')+'"></canvas>'+
    '<div style="margin-top:4px">'+bar('HP',b.hp,'#e8312f')+bar('SP',b.sp,'#b9b3a6')+bar('HUM',b.hum,'#56c2c4')+'</div>'+
    (data.order?'<div class="chips">'+data.order.map(o=>'<span class="chip'+(o.now?' now':'')+(o.foe?' foe':'')+(o.out?' out':'')+'">'+esc(o.n)+(o.i!=null?' '+esc(o.i):'')+'</span>').join('')+'</div>':'')+
    (data.chips?'<div class="chips">'+data.chips.map(c=>'<span class="chip">'+esc(c)+'</span>').join('')+'</div>':'')+
    '<div class="box">'+(data.who?'<b>'+esc(data.who)+':</b> ':'')+esc(data.text||'')+'<span class="ask">'+esc(data.ask||'What do you do?')+'</span></div>'+
    (data.roll?'<div class="roll">\ud83c\udfb2 '+esc(data.roll)+'</div>':'')+
    (data.choices||[]).map((c,i)=>'<button class="ch" data-i="'+i+'"><span>\u25b6</span> '+esc(c)+' \u2197</button>').join('')+
    '<div class="own"><input placeholder="Or write your own\u2026" aria-label="Write your own move"><button class="go">Send \u2197</button></div><div class="err"></div></div>';
  CV=el.querySelector('canvas');
  el.querySelectorAll('button.ch').forEach(bt=>bt.addEventListener('click',()=>send(data.choices[+bt.dataset.i])));
  const inp=el.querySelector('.own input'),err=el.querySelector('.err');
  inp.addEventListener('input',()=>err.textContent='');
  const go=()=>{const t=inp.value.trim();if(!t){err.textContent='Write a move first';return}send(t)};
  el.querySelector('button.go').addEventListener('click',go);
  inp.addEventListener('keydown',e=>{if(e.key==='Enter')go()});
  buildWorld(S.scene);
  if(RM){for(let i=0;i<30;i++)drawScene()}else{const loop=()=>{frame++;drawScene();setTimeout(()=>requestAnimationFrame(loop),83)};loop()}
}
window.GZ={render,version:'1'};
})();
