// Görev R: odanın TV alt paneli taslakları. Yardımcılar (R, FR, T, S, bar...) task_q/page.js'den gelir.
const PW=602,PH=47,C4=['r','b','y','g'].map(k=>COL[k]),NUM=['11999','11791','11686','12468'],FILL=[1,.7,.45,.85];
const mod=(g,x,w)=>{R(g,x,3,w,41,MID);R(g,x+1,4,w-2,39,WELL)};
// Renk şekilleri: üçgen, damla, elmas, kare (n: boy)
function orb(g,i,x,y,n){const c=C4[i],h=n/2;for(let j=0;j<n;j++)for(let k=0;k<n;k++){const dx=Math.abs(k+.5-h),t=(j+.5)/n;
    const on=i===0?dx<=t*h:i===1?(t<.5?dx<=t*h*1.5:Math.hypot(k+.5-h,j+.5-n*.62)<=n*.38):i===2?dx+Math.abs(j+.5-h)<=h:true;
    if(on)R(g,x+k,y+j,1,1,c)}
  R(g,x+Math.floor(h)-1,y+Math.floor(n*.55),2,2,'#ffffff99')}
// Sayı: rakamlar oyundaki gibi aralıklı (gap: yapışık hâle eklenen piksel)
function N(g,s,x,y,c,al='l',gap=2){const[,q]=cv(9,9),ws=[...s].map(ch=>T(q,ch,0,0,c,'l',2)+2+gap),w=ws.reduce((a,b)=>a+b)-2-gap;
  let p=al==='r'?x-w:al==='c'?Math.round(x-w/2):x;[...s].forEach((ch,i)=>{T(g,ch,p,y,c,'l',2);p+=ws[i]})}
const note=(g,x,y,c)=>{R(g,x+3,y,1,8,c);R(g,x+3,y,5,2,c);R(g,x+7,y,1,7,c);R(g,x+1,y+7,3,2,c);R(g,x+5,y+6,3,2,c)};
const spk=(g,x,y,c)=>{R(g,x,y+3,2,4,c);R(g,x+2,y+2,1,6,c);R(g,x+3,y+1,1,8,c);R(g,x+4,y,1,10,c);R(g,x+6,y+3,1,4,c);R(g,x+8,y+1,1,8,c)};
const steps=(g,x,y,n)=>{for(let i=0;i<10;i++)R(g,x+i*7,y+9-i,5,5+i,i<n?WHITE:OFF)};
function slots(g){mod(g,300,298);[['w',3],['r',9],['b',6],['y',7],['g',10]].forEach(([c,f],i)=>{const x=306+i*58,sel=i==0;R(g,x,6,54,35,sel?COL[c]:MID);R(g,x+1,7,52,33,sel?'#282a32':'#12141C');R(g,x+2,8,50,2,sel?COL[c]:OFF);T(g,''+(i+1),x+4,13,GREY);S(g,'WeaponIcons',f,x+19,15,{tint:COL[c]})})}
function now(g){mod(g,4,110);mod(g,120,362);mod(g,488,110);R(g,10,15,46,22,'#101814');T(g,'CH',13,16,GREY);T(g,'04',24,25,'#5CE07A');
  [[62,15],[62,27]].forEach(([x,y])=>{R(g,x,y,10,8,MID);R(g,x+3,y+3,4,2,GREY)});R(g,84,15,22,22,MID);R(g,94,17,2,9,WHITE);
  C4.forEach((c,i)=>{const x=126+i*89;R(g,x,8,84,31,OFF);R(g,x,8,84,2,c);orb(g,i,x+5,20,10);N(g,NUM[i],x+16,17,c,'l',1)});
  T(g,'VOL',494,10,GREY);for(let i=0;i<8;i++)R(g,494+i*6,38-4-i*2,4,4+i*2,i<6?WHITE:OFF);
  [[552,13],[552,29]].forEach(([x,y])=>{R(g,x,y,12,10,MID);R(g,x+3,y+4,6,2,GREY)});for(let i=0;i<5;i++)R(g,572,12+i*6,20,2,MID)}
// 1: arenadaki dil. Solda büyük TV-yüz, ortada silah kutusu gibi orb kutuları, sağda gerçek ses ayarı
function p1(g){mod(g,4,58);S(g,'HudTV',0,12,5,{k:2});mod(g,68,418);
  C4.forEach((c,i)=>{const x=74+i*103;R(g,x,6,97,35,MID);R(g,x+1,7,95,33,'#12141C');R(g,x+2,8,93,2,c);orb(g,i,x+8,18,16);N(g,NUM[i],x+93,18,c,'r')});
  mod(g,492,106);note(g,500,10,GREY);steps(g,518,7,7);spk(g,500,27,GREY);steps(g,518,25,7)}
// 2: dört cam tüp. Her tüp odadaki tüpün doluluğunu gösterir
function p2(g){C4.forEach((c,i)=>{const x=4+i*149;mod(g,x,147);orb(g,i,x+9,8,14);N(g,NUM[i],x+138,8,c,'r');
    R(g,x+8,27,131,13,'#A9D4F0');R(g,x+9,28,129,11,'#0a0b10');R(g,x+6,29,3,9,GREY);R(g,x+138,29,3,9,GREY);
    const w=Math.round(125*FILL[i]);R(g,x+11,30,w,7,c);R(g,x+11,31,w,1,'#ffffff88');R(g,x+11,36,w,1,'#00000055');
    for(let k=0;k<w-6;k+=17)R(g,x+15+k,33+(k%3),2,2,'#ffffff66');if(w<125)R(g,x+10+w,30,1,7,'#fff');
    for(let k=1;k<4;k++)R(g,x+8+Math.round(k*131/4),27,1,13,'#A9D4F066')})}
// 3: solda dört sayaç, sağda tura götürülen silahlar (arenadaki kutuların aynısı)
function p3(g){mod(g,4,290);C4.forEach((c,i)=>{const x=8+i*71;R(g,x,6,69,35,MID);R(g,x+1,7,67,33,'#12141C');R(g,x+2,8,65,2,c);orb(g,i,x+30,11,9);N(g,NUM[i],x+35,23,c,'c',1)});slots(g)}
// ---- 2. tur: şu anki panel + 1. taslak, daha televizyon gibi ----
// Köşesi kırık küçük tüp ekran: renkli fosfor zemin, tarama çizgisi, camda parlama
function crt(g,x,y,w,h,c,draw){
  R(g,x+2,y,w-4,h,'#4A5070');R(g,x,y+2,w,h-4,'#4A5070');R(g,x+1,y+1,w-2,h-2,'#4A5070');R(g,x+2,y+h-1,w-4,1,'#23263a');
  const X=x+3,Y=y+3,W=w-6,H=h-6;g.save();g.beginPath();g.rect(X+1,Y,W-2,H);g.rect(X,Y+1,W,H-2);g.clip();
  R(g,X,Y,W,H,'#07080d');const l=g.createRadialGradient(X+W/2,Y+H/2,4,X+W/2,Y+H/2,W*.62);l.addColorStop(0,c+'66');l.addColorStop(1,c+'14');g.fillStyle=l;g.fillRect(X,Y,W,H);
  draw(X,Y,W,H);for(let j=Y+1;j<Y+H;j+=2)R(g,X,j,W,1,'rgba(0,0,0,.2)');
  R(g,X+3,Y+2,9,1,'#ffffff77');R(g,X+2,Y+3,1,4,'#ffffff77');R(g,X+W-6,Y+H-3,3,1,'#ffffff33');g.restore()}
const face=(g,x)=>S(g,'HudTV',0,x,5,{k:2});
// Yuvarlak düğme: çevresindeki ışıklar kademeyi gösterir
function knob(g,cx,cy,n){for(let i=0;i<10;i++){const a=Math.PI*(.75+1.5*i/9);R(g,Math.round(cx+Math.cos(a)*15)-1,Math.round(cy+Math.sin(a)*15)-1,2,2,i<n?WHITE:OFF)}
  for(let j=-10;j<=10;j++)for(let i=-10;i<=10;i++){const d=Math.hypot(i,j);if(d<=10.3)R(g,cx+i,cy+j,1,1,d>9?'#6a7196':d>7?MID:(j<-2?'#4A5070':'#3f4563'))}
  const a=Math.PI*(.75+1.5*(n-1)/9);for(let r=3;r<9;r++)R(g,Math.round(cx+Math.cos(a)*r)-1,Math.round(cy+Math.sin(a)*r)-1,2,2,WHITE)}
const grille=(g,x,y,w,h)=>{for(let j=0;j<h;j+=4)for(let i=(j/4%2)*2;i<w;i+=4)R(g,x+i,y+j,2,2,MID)};
// A: dört küçük tüp ekran
function pA(g){mod(g,4,58);face(g,12);
  C4.forEach((c,i)=>crt(g,68+i*105,3,102,41,c,(X,Y,W)=>{orb(g,i,X+6,Y+10,16);N(g,NUM[i],X+W-4,Y+11,c,'r')}));
  mod(g,492,106);note(g,500,10,GREY);steps(g,518,7,7);spk(g,500,27,GREY);steps(g,518,25,7)}
// B: tek uzun ekran, yanında gerçek düğmeler
function pB(g){mod(g,4,58);face(g,12);
  crt(g,68,3,398,41,'#4A58D8',(X,Y,W)=>C4.forEach((c,i)=>{const x=X+4+i*98;if(i)R(g,x-3,Y+6,1,23,'#8f9bff55');orb(g,i,x+3,Y+10,15);N(g,NUM[i],x+91,Y+11,c,'r')}));
  mod(g,472,126);knob(g,495,24,7);knob(g,555,24,7);note(g,515,30,GREY);spk(g,576,29,GREY)}
// C: A'nın ekranları, solda kanal göstergesi de var; sağda düğmeler
function pC(g){mod(g,4,98);face(g,10);crt(g,62,8,36,31,'#5CE07A',(X,Y)=>{T(g,'CH',X+15,Y+2,'#8fd9a0','c');T(g,'04',X+15,Y+13,'#5CE07A','c')});
  C4.forEach((c,i)=>crt(g,106+i*94,3,92,41,c,(X,Y,W)=>{orb(g,i,X+3,Y+12,12);N(g,NUM[i],X+W-2,Y+11,c,'r',1)}));
  mod(g,486,112);knob(g,507,24,7);knob(g,561,24,7);note(g,526,30,GREY);spk(g,581,29,GREY)}
// 3. tur: 1'in sade kutuları + şu anki panelin CH ekranı; parlak cam yok
function pS(g){mod(g,4,104);face(g,11);R(g,64,12,36,23,'#101814');T(g,'CH',68,14,GREY);T(g,'04',96,22,'#5CE07A','r');
  mod(g,114,372);C4.forEach((c,i)=>{const x=119+i*91;R(g,x,6,89,35,MID);R(g,x+1,7,87,33,'#12141C');R(g,x+2,8,85,2,c);orb(g,i,x+6,20,12);N(g,NUM[i],x+84,18,c,'r',1)});
  mod(g,492,106);note(g,500,10,GREY);steps(g,518,7,7);spk(g,500,27,GREY);steps(g,518,25,7)}
// 4. tur, düz çizgide iki farklı fikir
// D: TV kumandasının dört renkli düğmesi (kırmızı, yeşil, sarı, mavi): düz dolu renk, koyu yazı
const INK='#12141C';
function pD(g){mod(g,4,58);face(g,11);mod(g,68,418);C4.forEach((c,i)=>{const x=74+i*103;R(g,x+1,8,95,33,'#05060a');R(g,x+1,7,95,30,c);R(g,x,8,97,28,c);R(g,x+1,7,95,1,'#ffffff66');R(g,x+1,35,95,2,'#00000055');
   const k=C4[i];C4[i]=INK;orb(g,i,x+7,16,12);C4[i]=k;N(g,NUM[i],x+91,14,INK,'r')});
  mod(g,492,106);note(g,500,10,GREY);steps(g,518,7,7);spk(g,500,27,GREY);steps(g,518,25,7)}
// E: konsol kasetleri: her renk, etiketi kendi renginde bir oyun kaseti
function pE(g){mod(g,4,58);face(g,11);mod(g,68,418);C4.forEach((c,i)=>{const x=74+i*103;
   R(g,x,8,97,29,'#4A5070');R(g,x+1,7,95,30,'#4A5070');R(g,x+2,9,93,26,'#363c58');for(let k=0;k<3;k++){R(g,x+3,14+k*6,4,2,'#20243a');R(g,x+90,14+k*6,4,2,'#20243a')}
   R(g,x+20,37,57,4,'#20243a');for(let k=0;k<13;k++)R(g,x+23+k*4,38,2,3,'#c9a24a'); // altın temas uçları
   R(g,x+10,11,77,22,'#0C0D13');R(g,x+10,11,77,3,c);orb(g,i,x+13,19,10);N(g,NUM[i],x+85,17,c,'r',1)});
  mod(g,492,106);note(g,500,10,GREY);steps(g,518,7,7);spk(g,500,27,GREY);steps(g,518,25,7)}
function panel(f){const[c,g]=cv(PW,PH);R(g,0,0,PW,PH,'#0a0b10');f(g);return c}
// Oyundaki panel ışımasının yaklaşığı
function glow(g,c,x,y,k){const w=c.width*k,h=c.height*k;g.imageSmoothingEnabled=false;g.filter='saturate(1.3)';g.drawImage(c,x,y,w,h);
  g.globalCompositeOperation='lighter';g.globalAlpha=.4;g.filter='saturate(1.4) contrast(1.35) blur(5px)';g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.drawImage(c,x,y,w,h);g.restore();g.filter='none';g.globalAlpha=1;g.globalCompositeOperation='source-over'}
const L1=[['ŞU AN',now],['1',p1],['2',p2],['3',p3]],L2=[['ŞU AN',now],['A',pA],['B',pB],['C',pC]],L3=[['ŞU AN',now],['YENİ',pS]],L4=[['OYUNDAKİ',pS],['D',pD],['E',pE]],L=PAGE.endsWith('4')?L4:PAGE.endsWith('3')?L3:PAGE.endsWith('2')?L2:L1;
const PAGES={
 panel:()=>{const k=2.5,p=20,W=PW*k+p*2,[c,g]=cv(W,L.length*(PH*k+44)+p);R(g,0,0,W,c.height,'#1c2033');L.forEach(([t,f],i)=>{const y=p+i*(PH*k+44);T(g,t,p,y,WHITE,'l',2);glow(g,panel(f),p,y+26,k)});return c},
 oda:()=>{const im=SPR.oda.img,p=20,[c,g]=cv(im.width+p*2,(L.length-1)*(im.height+50)+p);R(g,0,0,c.width,c.height,'#1c2033');
  L.slice(1).forEach(([t,f],i)=>{const y=p+i*(im.height+50);T(g,t,p,y,WHITE,'l',2);g.drawImage(im,p,y+28);const k=1458/594;glow(g,panel(f),p+60-4*k,y+28+762-3*k,k)});return c}};
PAGES.panel2=PAGES.panel;PAGES.oda2=PAGES.oda;PAGES.panel3=PAGES.panel;PAGES.oda3=PAGES.oda;PAGES.panel4=PAGES.panel;PAGES.oda4=PAGES.oda;
(async()=>{const f=new FontFace('m5',`url(${FONT})`);await f.load();document.fonts.add(f);
 for(const n in SPR){const i=new Image();i.src=SPR[n].src;await i.decode();SPR[n].img=i;SPR[n].w??=i.width;SPR[n].h??=i.height}
 await fetch('/'+PAGE,{method:'POST',body:PAGES[PAGE]().toDataURL('image/png')})})().catch(e=>fetch('/'+PAGE,{method:'POST',body:'ERR '+e.stack}));
