// Görev R (odanın TV alt paneli) taslaklarını üretir: node Tools/aseprite/task_r/build.js  -> docs/mockups/R/*.png
const fs=require('fs'),path=require('path'),os=require('os'),{execFileSync:run}=require('child_process');
const root=path.resolve(__dirname,'../../..'),tmp=fs.mkdtempSync(path.join(os.tmpdir(),'taskr-')),out=path.join(root,'docs/mockups/R');
const ase=process.env.ASEPRITE||'C:/Users/HP/Desktop/Aseprite-v1.3.18.2-Windows/Aseprite-v1.3.18.2-Windows/aseprite.exe';
const edge='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',b64=f=>'data:image/png;base64,'+fs.readFileSync(f,'base64'),SPR={};
for(const n of ['HudTV','HudBarFill','HudBarBack','HudArmor','HudShield','WeaponIcons','Player','Runner','UpgradeIcons']){
  const p=path.join(tmp,n+'.png'),j=path.join(tmp,n+'.json');
  run(ase,['-b',path.join(root,'Assets/Art/Aseprite',n+'.aseprite'),'--sheet',p,'--sheet-type','horizontal','--data',j]);
  const s=Object.values(JSON.parse(fs.readFileSync(j)).frames)[0].sourceSize;SPR[n]={src:b64(p),w:s.w,h:s.h}}
SPR.oda={src:b64(path.join(__dirname,'oda.png'))}; // oyundan ekran görüntüsü
const font='data:font/ttf;base64,'+fs.readFileSync(path.join(root,'Assets/Art/Fonts/m5x7.ttf'),'base64');
fs.mkdirSync(out,{recursive:true});
// Edge'in çıktısı Windows'ta terminale bağlanmıyor: sayfa resmi küçük yerel sunucuya geri yollar
const http=require('http'),{spawn}=require('child_process'),pages=process.argv[2]?process.argv.slice(2):['panel','oda','panel2','oda2','panel3','oda3','panel4','oda4'],left=new Set(pages);
const js=fs.readFileSync(path.join(__dirname,'../task_q/page.js'),'utf8').split('// ---- bombe ----')[0]+fs.readFileSync(path.join(__dirname,'page.js'),'utf8');
const srv=http.createServer((q,r)=>{const page=q.url.slice(1);
  if(!pages.includes(page)){r.writeHead(404);return r.end()}
  if(q.method==='GET'){r.setHeader('content-type','text/html; charset=utf-8');return r.end(`<meta charset=utf-8><body><script>const PAGE='${page}',FONT='${font}',SPR=${JSON.stringify(SPR)};\n${js}</script>`)}
  let b='';q.on('data',d=>b+=d).on('end',()=>{r.end();
    if(b.startsWith('data:')){fs.writeFileSync(path.join(out,page+'.png'),Buffer.from(b.split(',')[1],'base64'));console.log(page,'ok')}else{console.error(page,b);process.exitCode=1}
    left.delete(page);if(!left.size)done()})});
let kids=[];
const done=()=>{clearTimeout(limit);kids.forEach(k=>k.kill());srv.close();srv.closeAllConnections();setTimeout(()=>{try{fs.rmSync(tmp,{recursive:true,force:true})}catch{}},1500)};
const limit=setTimeout(()=>{console.error('zaman aşımı:',[...left].join());process.exitCode=1;done()},50000);
srv.listen(0,'127.0.0.1',()=>{for(const p of pages)kids.push(spawn(edge,['--headless','--disable-gpu','--no-first-run','--remote-debugging-port=0','--user-data-dir='+path.join(tmp,'edge-'+p),`http://127.0.0.1:${srv.address().port}/${p}`],{stdio:'ignore'}))});
