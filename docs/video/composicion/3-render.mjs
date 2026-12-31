// Renderiza composicion.html con Chrome sin ventana, por tramos en paralelo.
// node 3-render.mjs <tmp> [trabajos=5]            → <tmp>/video.mp4 y <tmp>/sfx.json
// node 3-render.mjs <tmp> cuadros 3.2,10,…        → <tmp>/c_<t>.jpg (revisión)
import {spawn,execFileSync} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';
const [,,TMP,b,lista]=process.argv,AQUI=import.meta.dirname,rev=b==='cuadros',FPS=30;fs.mkdirSync(TMP,{recursive:true});
const CHROME=process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
async function abrir(i){const dir=path.join(TMP,'perfil'+i);fs.rmSync(path.join(dir,'DevToolsActivePort'),{force:true});
  const c=spawn(CHROME,['--headless=new','--remote-debugging-port=0','--user-data-dir='+dir,'--hide-scrollbars','--force-color-profile=srgb','about:blank'],{stdio:'ignore'});
  let l;for(let k=0;k<100&&!l;k++){await new Promise(r=>setTimeout(r,100));try{const pt=fs.readFileSync(path.join(dir,'DevToolsActivePort'),'utf8').split('\n')[0];l=(await(await fetch(`http://127.0.0.1:${pt}/json`)).json()).find(x=>x.type==='page')}catch{}}
  const ws=new WebSocket(l.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let n=0;const q={};ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id)q[d.id](d)};
  const s=(method,params={})=>new Promise(r=>{q[++n]=r;ws.send(JSON.stringify({id:n,method,params}))});
  const ev=async e=>{const r=(await s('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true})).result;if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails.exception?.description));return r.result.value};
  await s('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:1,mobile:false});await s('Page.enable');await s('Page.navigate',{url:'file://'+AQUI+'/composicion.html#limpio'});
  for(let k=0;k<50&&!(await ev('!!window.seek&&document.readyState=="complete"'));k++)await new Promise(r=>setTimeout(r,100));
  await ev('Promise.all([...document.images].map(i=>i.decode())).then(()=>document.fonts.ready).then(()=>1)');
  return{ev,foto:async t=>{await ev(`seek(${t})`);return Buffer.from((await s('Page.captureScreenshot',{format:'jpeg',quality:96,optimizeForSpeed:true})).result.data,'base64')},fin:async()=>{await s('Browser.close');c.kill()}}}
if(rev){const p=await abrir('r');for(const t of lista.split(','))fs.writeFileSync(path.join(TMP,`c_${t}.jpg`),await p.foto(+t));await p.fin();process.exit()}
const J=+(b||5),t0=Date.now();const total=Math.round(JSON.parse(fs.readFileSync(AQUI+'/tiempos.json')).duracion*FPS);
await Promise.all([...Array(J).keys()].map(async i=>{const p=await abrir(i),a=Math.floor(total*i/J),z=Math.floor(total*(i+1)/J);
  if(!i)fs.writeFileSync(TMP+'/sfx.json',await p.ev('JSON.stringify(SFX)'));
  const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-c:v','libx264','-threads','2','-preset','medium','-crf','20','-tune','animation','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',`${TMP}/p${i}.mp4`].map(String),{stdio:['pipe','inherit','inherit']});
  const fin=new Promise((r,x)=>f.on('close',c=>c?x(Error('ffmpeg '+c)):r()));
  for(let n=a;n<z;n++)if(!f.stdin.write(await p.foto(n/FPS)))await new Promise(r=>f.stdin.once('drain',r));f.stdin.end();await fin;await p.fin()}));
fs.writeFileSync(TMP+'/l.txt',[...Array(J).keys()].map(i=>`file 'p${i}.mp4'`).join('\n'));
execFileSync('ffmpeg',['-y','-loglevel','error','-f','concat','-i',TMP+'/l.txt','-c','copy',TMP+'/video.mp4']);console.log(total,'cuadros en',((Date.now()-t0)/1000).toFixed(0),'s');process.exit();
