// Görev Q taslakları: oyunun kendi sprite'ları, fontu ve bombe formülü (CrtEffect.DistortUV) ile çizilir.
const WHITE='#F2F2F2',GREY='#8A8FA8',SOFT='#B8BDD1',DARK='#2A2E45',MID='#3A3F5C',WELL='#0C0D13',OFF='#242736';
const COL={w:'#F2F2F2',r:'#E43B44',b:'#3B7DDD',y:'#F4C430',g:'#3FBF5F'};
const cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d',{willReadFrequently:true});g.imageSmoothingEnabled=false;return[c,g]};
const R=(g,x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};
const FR=(g,x,y,w,h,c)=>{R(g,x,y,w,1,c);R(g,x,y+h-1,w,1,c);R(g,x,y,1,h,c);R(g,x+w-1,y,1,h,c)};
// Font 1 bit çizilir (oyundaki gibi keskin). align: l, c, r ; y: harflerin tepesi
function T(g,s,x,y,c,al='l',k=1){
  const[a,b]=cv(400,24);b.font='16px m5';b.fillStyle='#fff';b.textBaseline='alphabetic';let w=0;
  for(const ch of s){b.fillText(ch,2+w,16);w+=Math.ceil(b.measureText(ch).width)}w-=1;
  const d=b.getImageData(0,0,400,24).data;g.fillStyle=c;
  const ox=al==='c'?Math.round(x-w*k/2):al==='r'?x-w*k:x;
  for(let j=0;j<24;j++)for(let i=0;i<400;i++)if(d[(j*400+i)*4+3]>110)g.fillRect(ox+(i-2)*k,y+(j-9)*k,k,k);
  return w*k}
function S(g,name,f,x,y,{tint,k=1,flip,alpha=1,crop}={}){
  const m=SPR[name],w=m.w,h=m.h,[a,b]=cv(w,h);b.drawImage(m.img,f*w,0,w,h,0,0,w,h);
  if(tint){b.globalCompositeOperation='multiply';b.fillStyle=tint;b.fillRect(0,0,w,h);b.globalCompositeOperation='destination-in';b.drawImage(m.img,f*w,0,w,h,0,0,w,h)}
  g.save();g.globalAlpha=alpha;if(flip){g.translate(x+w*k,y);g.scale(-1,1);x=0;y=0}
  const cw=crop??w;if(cw>0)g.drawImage(a,0,0,cw,h,x,y,cw*k,h*k);g.restore()}
function ring(g,cx,cy,r,k,on,off,sz=2,n=40){for(let i=0;i<n;i++){const a=-Math.PI/2+i/n*Math.PI*2;R(g,Math.round(cx+Math.cos(a)*r-sz/2),Math.round(cy+Math.sin(a)*r-sz/2),sz,sz,i<k*n?on:off)}}

// ---- bombe ----
const W=640,H=400;
function dist(u,v){let x=(u-.5)/.98,y=(v-.5)/.98,rx=x*.88,ry=y,ru=Math.hypot(rx,ry),th=48*Math.PI/180,sg=2*Math.tan(th/2),f=Math.tan(ru*th)/(ru*sg+1e-5);return[x+.5+rx*(f-1),y+.5+ry*(f-1)]}
const inside=(x,y)=>{const[a,b]=dist((x+.5)/W,(y+.5)/H);return a>=0&&a<=1&&b>=0&&b<=1};
const TOP=[...Array(W)].map((_,x)=>{for(let y=0;y<90;y++)if(inside(x,y))return y;return 90});
const topSafe=x=>TOP[Math.max(0,Math.min(W-1,Math.round(x)))];
const LEFT=y=>{for(let x=0;x<W;x++)if(inside(x,y))return x};

function wall(g,x,y,w,h,c){g.save();g.shadowColor=c;g.shadowBlur=12;g.strokeStyle=c;g.lineWidth=2;g.strokeRect(x+1,y+1,w-2,h-2);g.restore();R(g,x+3,y+3,w-6,h-6,'#0d1420');g.strokeStyle='#fff8';g.lineWidth=1;g.strokeRect(x+1.5,y+1.5,w-3,h-3);R(g,x+1,y+h+3,w-2,3,c+'88')}
function scene(){const[c,g]=cv(W,H);R(g,0,0,W,H,'#0a0b13');
  for(let y=0;y<H;y+=42)for(let x=0;x<W;x+=42)if((x/42+y/42)%2)R(g,x,y,42,42,'#0c0d17');
  for(let y=10;y<H;y+=21)for(let x=10;x<W;x+=21){R(g,x-1,y,3,1,'#1a1c30');R(g,x,y-1,1,3,'#1a1c30')}
  const l=g.createRadialGradient(320,205,10,320,205,130);l.addColorStop(0,'#23264066');l.addColorStop(1,'#23264000');g.fillStyle=l;g.fillRect(0,0,W,H);
  wall(g,120,4,86,50,'#59C8FF');wall(g,420,110,66,56,'#59C8FF');wall(g,60,250,146,34,'#59C8FF');wall(g,540,20,60,40,'#F4C430');
  S(g,'Player',0,312,190);g.strokeStyle='#A9D4F0';g.setLineDash([6,4]);g.beginPath();g.arc(320,203,19,0,7);g.stroke();g.setLineDash([]);
  [[360,290],[340,316],[250,110]].forEach(p=>S(g,'Runner',4,p[0],p[1],{tint:COL.y}));S(g,'Runner',5,395,70,{tint:COL.r});
  const s=g.getImageData(0,0,W,H).data,[o,q]=cv(W,H),d=q.createImageData(W,H);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const[a,b]=dist((x+.5)/W,(y+.5)/H),i=(y*W+x)*4;d.data[i+3]=255;if(a<0||a>=1||b<0||b>=1)continue;const j=((b*H|0)*W+(a*W|0))*4;for(let k=0;k<3;k++)d.data[i+k]=s[j+k]}
  q.putImageData(d,0,0);return[o,q]}
function mask(g){const d=g.getImageData(0,0,W,H);for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4;if(!inside(x,y))d.data[i]=d.data[i+1]=d.data[i+2]=0;else if(y&1)for(let k=0;k<3;k++)d.data[i+k]*=.9}g.putImageData(d,0,0)}
function hpBar(g,x,cy,k=1,{shield=2,face=0,lag=0,low}={}){ // x: TV'nin solu, cy: dikey orta
  S(g,'HudTV',face,x,cy-9);bar(g,x+26,cy,k,shield,low)}
function bar(g,x,cy,k,shield=2,low,m=1){
  if(shield>1)S(g,'HudArmor',2,x,cy-8*m,{tint:'#A9D4F0',k:m});if(shield>0)S(g,'HudArmor',0,x,cy-8*m,{tint:'#A9D4F0',k:m});
  S(g,'HudBarBack',0,x+4*m,cy-4*m,{tint:'#85858f',k:m});S(g,'HudBarFill',0,x+5*m,cy-3*m,{k:m,crop:Math.round(84*k),tint:low?'#FF4D5E':undefined})}
function wave(g,cy){T(g,'WAVE 1 · ROUND 1/5',320,cy-6,WHITE,'c');R(g,255,cy+7,130,2,DARK);R(g,255,cy+7,52,2,WHITE)}
function dashGame(g,cx,cy,c=COL.b,k=1,off=DARK){g.fillStyle='#161927';g.beginPath();g.arc(cx,cy,16,0,7);g.fill();ring(g,cx,cy,15,k,c,off,2,60);S(g,'UpgradeIcons',3,cx-SPR.UpgradeIcons.w/2,cy-SPR.UpgradeIcons.h/2,{tint:c})}
function cards(g){const n=[['auto',3,'w',-.3],['flame',9,'r',-.14],['ice',6,'b',0],['lightning',7,'y',.14],['laser',10,'g',.3]];
  const dr=i=>{const[,f,c,a]=n[i],sel=i==2;g.save();g.translate(480+(i-2)*22,(sel?342:356)+Math.abs(i-2)*3);g.rotate(a);const w=sel?32:26,h=sel?42:32;R(g,-w/2,-h/2,w,h,COL[c]);R(g,-w/2+1,-h/2+1,w-2,h-2,sel?'#1d3f73':'#12141c');S(g,'WeaponIcons',f,-8,-8);T(g,''+(i+1),0,-h/2-9,sel?WHITE:GREY,'c');g.restore()};[0,4,1,3,2].forEach(dr)}
function bottom(g,fix){dashGame(g,fix?56:46,fix?346:360);cards(g);const y=fix?376:392;T(g,'0:16',320,y-10,WHITE,'c');[[275,'y'],[298,'y'],[345,'b']].forEach(([x,c])=>{g.fillStyle=COL[c];g.beginPath();const t=fix?376:388;g.moveTo(x-4,t);g.lineTo(x+4,t);g.lineTo(x,t+6);g.fill()})}
const STRIP='rgba(5,6,10,.94)';
function view(kind){const[c,g]=scene();
  if(kind==='now'){R(g,0,0,W,30,STRIP);R(g,0,29,W,1,MID);hpBar(g,30,13);T(g,'150',156,8,WHITE);wave(g,12);T(g,'ARCADE',606,12,SOFT,'r');bottom(g,false)}
  if(kind==='A'){R(g,0,0,W,42,STRIP);R(g,0,41,W,1,MID);hpBar(g,34,27);T(g,'150',160,22,WHITE);wave(g,22);T(g,'ARCADE',602,22,SOFT,'r');bottom(g,true)}
  if(kind==='B'){const pl=(x,y,w,h)=>{R(g,x+1,y,w-2,h,'rgba(8,9,15,.88)');R(g,x,y+1,w,h-2,'rgba(8,9,15,.88)');R(g,x+1,y,w-2,1,MID);R(g,x+1,y+h-1,w-2,1,MID);R(g,x,y+1,1,h-2,MID);R(g,x+w-1,y+1,1,h-2,MID)};
    pl(28,18,156,24);hpBar(g,33,30);T(g,'150',159,25,WHITE);pl(246,12,148,24);wave(g,22);pl(554,18,54,24);T(g,'ARCADE',581,25,SOFT,'c');bottom(g,true)}
  if(kind==='C'){const[l,q]=cv(W,60);R(q,0,0,W,34,STRIP);R(q,0,33,W,1,MID);hpBar(q,34,16);T(q,'150',160,11,WHITE);wave(q,14);T(q,'ARCADE',602,11,SOFT,'r');
    for(let x=0;x<W;x++)if(topSafe(x)<30)g.drawImage(l,x,0,1,60,x,topSafe(x)-1,1,60);bottom(g,true)}
  mask(g);return c}

// ---- TV paneli (602x47) ----
const PW=602,PH=47;
function mod(g,x,w){R(g,x,3,w,41,MID);R(g,x+1,4,w-2,39,WELL)}
function slots(g){mod(g,300,298);[['w',3],['r',9],['b',6],['y',7],['g',10]].forEach(([c,f],i)=>{const x=306+i*58,sel=i==2;R(g,x,6,54,35,sel?COL[c]:MID);R(g,x+1,7,52,33,sel?'#1b2c4a':'#12141C');R(g,x+2,8,50,2,sel?COL[c]:OFF);T(g,''+(i+1),x+4,13,GREY);S(g,'WeaponIcons',f,x+19,15,{tint:COL[c]})})}
// st: {hp 0-1, n sayı, dash 0-1, face, low}
function panel(kind,st){const[c,g]=cv(PW,PH);R(g,0,0,PW,PH,'#0a0b10');slots(g);const dc=st.dash>=1?COL.b:'#2f4a77',hc=st.low?'#FF4D5E':WHITE;
  if(kind==='now'){mod(g,4,186);mod(g,194,100);T(g,'HP',10,8,GREY);T(g,'DSH',200,8,GREY);for(let i=0;i<13;i++){const a=Math.PI*(1-i/12);R(g,Math.round(66+Math.cos(a)*26),Math.round(37-Math.sin(a)*26),i%3?2:3,i%3?2:3,i<=Math.ceil(st.hp*12)?(i<3?'#FF4D5E':WHITE):OFF)}
    g.strokeStyle=hc;g.beginPath();g.moveTo(66.5,37);const a=Math.PI*(1-st.hp);g.lineTo(66.5+Math.cos(a)*22,37-Math.sin(a)*22);g.stroke();R(g,64,35,5,5,GREY);R(g,124,16,60,22,MID);R(g,125,17,58,20,'#07080C');T(g,st.n,154,18,hc,'c',2);
    ring(g,256,24,14,st.dash,st.dash>=1?WHITE:GREY,OFF,2,20);const pc=st.dash>=1?WHITE:OFF;for(let i=0;i<14;i++){const b=-Math.PI/2+.55+i/13*(Math.PI*2-1.1);R(g,Math.round(255+Math.cos(b)*6),Math.round(23+Math.sin(b)*6),2,2,pc)}R(g,255,16,2,8,pc)}
  if(kind==='1'){mod(g,4,214);mod(g,222,72);S(g,'HudTV',st.face,10,5,{k:2});bar(g,60,15,st.hp,st.sh,st.low);T(g,st.n,61,25,hc,'l',2);
    for(let i=0;i<2;i++)S(g,'HudShield',i<st.sh?0:1,i*13+130,28,{tint:'#A9D4F0'});
    dashGame(g,258,23.5,dc,st.dash,OFF)}
  if(kind==='2'){mod(g,4,214);mod(g,222,72);S(g,'HudTV',st.face,9,14);bar(g,34,23,st.hp,st.sh,st.low);R(g,140,10,70,27,MID);R(g,141,11,68,25,'#07080C');T(g,st.n,175,14,hc,'c',2);
    // atılma: silah yuvasıyla aynı tuş, ikon alttan yukarı renkle dolar
    R(g,231,6,54,35,st.dash>=1?COL.b:MID);R(g,232,7,52,33,'#12141C');const f=Math.round(33*st.dash);R(g,232,40-f,52,f,'#1b2c4a');if(st.dash<1)R(g,232,40-f,52,1,COL.b);S(g,'UpgradeIcons',3,258-SPR.UpgradeIcons.w/2,23-SPR.UpgradeIcons.h/2,{tint:st.dash>=1?WHITE:GREY})}
  if(kind==='3'){mod(g,4,290);S(g,'HudTV',st.face,9,5,{k:2});bar(g,56,23.5,st.hp,st.sh,st.low,2);const dx=260;dashGame(g,268,23.5,dc,st.dash,OFF)}
  return c}
const FULL={hp:1,n:'150',dash:1,face:0,sh:2},HURT={hp:.24,n:'36',dash:.55,face:3,sh:1,low:true};
function stack(items,k,pad,title){const w=Math.max(...items.map(i=>i.c.width))*k+pad*2,h=items.reduce((a,i)=>a+i.c.height*k+(i.t?34:8),pad*2);const[c,g]=cv(w,h);R(g,0,0,w,h,'#1c2033');let y=pad;
  for(const i of items){if(i.t){T(g,i.t,pad,y+4,WHITE,'l',2);y+=30}g.drawImage(i.c,pad,y,i.c.width*k,i.c.height*k);y+=i.c.height*k+(i.t?4:8)}return c}
function tvFull(kind,st){const[c,g]=cv(640,360),[s]=scene();g.drawImage(s,0,14,640,372,19,10,602,290);R(g,24,10,592,34,STRIP);R(g,24,43,592,1,MID);T(g,'WAVE 1 · ROUND 1/5',320,22,WHITE,'c');T(g,'ARCADE',596,24,SOFT,'r');g.drawImage(SPR.CrtBezelB1.img,0,0);g.drawImage(panel(kind,st),19,306);return c}
const PAGES={
 ust:()=>stack([{t:'ŞU AN',c:view('now')},{t:'A',c:view('A')},{t:'B',c:view('B')},{t:'C',c:view('C')}],2,16),
 panel:()=>stack([['ŞU AN','now'],['1','1'],['2','2'],['3','3']].flatMap(([t,k])=>[{t,c:panel(k,FULL)},{c:panel(k,HURT)}]),2,16),
 tv:()=>stack([['1','1'],['2','2'],['3','3']].map(([t,k])=>({t,c:tvFull(k,FULL)})),2,16)};
(async()=>{const f=new FontFace('m5',`url(${FONT})`);await f.load();document.fonts.add(f);
 for(const n in SPR){const i=new Image();i.src=SPR[n].src;await i.decode();SPR[n].img=i;SPR[n].w??=i.width;SPR[n].h??=i.height}
 await fetch('/'+PAGE,{method:'POST',body:PAGES[PAGE]().toDataURL('image/png')})})().catch(e=>fetch('/'+PAGE,{method:'POST',body:'ERR '+e.stack}));
