// Render local de la comedia con el cuerpo, óptica, tipografía y exportador del kit.
import {createRequire} from 'node:module';
import {createServer} from 'node:http';
import {readFileSync,writeFileSync,existsSync,mkdirSync,statSync,realpathSync} from 'node:fs';
import {dirname,join,resolve,extname,sep,basename} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawn,execFileSync} from 'node:child_process';
import {once} from 'node:events';
const prod = dirname(fileURLToPath(import.meta.url)), raiz=resolve(prod,'../..');
const mundo=join(raiz,'.local/motor/2-mundo'), art=join(raiz,'produccion/motor/4-historias',basename(prod)),out=join(raiz,'resultados',basename(prod),'v01');
const puppeteer=createRequire(join(mundo,'package.json'))('puppeteer-core');
const opt=(k,fallback)=>process.argv.includes('--'+k)?process.argv[process.argv.indexOf('--'+k)+1]:fallback;
const height=Number(opt('alto',640)),width=height*9/16, fps=30;
const fotos=opt('fotos',''), tag=opt('lote','previa'), begin=+opt('desde',0),end=+opt('hasta',120);
const carpeta=join(out,'control',tag);
if(!/^[a-z0-9-]+$/.test(tag)||![640,960,1280,1920].includes(height)||!(begin>=0&&begin<end&&end<=120)) throw Error('Parámetros inválidos');
mkdirSync(carpeta,{recursive:true});
const video=join(out,tag+'.mp4');
if(!fotos && existsSync(video)) throw Error('El máster ya existe. Seleccioná otro lote.');
const mime={'.ttf':'font/ttf','.html':'text/html;charset=utf-8','.js':'text/javascript;charset=utf-8','.json':'application/json'};
const html='<!doctype html><html lang="es"><meta charset="utf-8"><link rel="icon" href="data:,"><style>@font-face{font-family:"Lilita One";src:url("/kit/piezas/fuentes/LilitaOne.ttf")}body{margin:0;background:#182035;}canvas{height:100vh}</style><canvas id="cine"></canvas><script type="importmap">{"imports":{"three":"/kit/motor/lib/three.module.js","three/addons/":"/kit/motor/lib/addons/","motor/":"/kit/motor/"}}</script><script type="module">import("/obra/tomas.js").then(m=>m.montar('+width+','+height+')).then(()=>window.ready=true).catch(e=>window.fallo=String(e.stack||e))</script>';
let ff,nav,n=0,log='',errorFF='',final;
const srv=createServer(async(q,r)=>{
 try{
 if(q.method==='POST'&&q.url==='/cuadro'&&ff){
   const partes=[];for await(const x of q)partes.push(x);
   const cuadro=Buffer.concat(partes);if(cuadro.length!==width*height*1.5||errorFF)throw Error('Tamaño de cuadro inválido o FFmpeg detenido');
   if(!ff.stdin.write(cuadro))await Promise.race([once(ff.stdin,'drain'),final]);
   n++;r.writeHead(200).end();return;
 }
 if(q.url==='/'){r.writeHead(200,{'Content-Type':mime['.html']}).end(html);return}
 const url=q.url.split('?')[0];
 let base,urlRel;
 if(url==='/ritmo.json'){base=out;urlRel='ritmo.json'}
 else if(url.startsWith('/obra/')){base=art;urlRel=url.slice(6)}
 else if(url.startsWith('/kit/motor/')||url.startsWith('/kit/piezas/fuentes/')){base=mundo;urlRel=url.slice(5)}
 else {r.writeHead(404).end();return}
 const p=resolve(base,urlRel),tipo=mime[extname(p)];
 if(!tipo||!p.startsWith(base+sep)||!existsSync(p)||!realpathSync(p).startsWith(realpathSync(base)+sep)||!statSync(p).isFile()){r.writeHead(404).end();return}
 r.writeHead(200,{'Content-Type':tipo,'Cache-Control':'no-store'}).end(readFileSync(p));
 }catch(e){console.error(e.message);r.writeHead(500).end()}
});
await new Promise((ok,bad)=>srv.once('error',bad).listen(0,'127.0.0.1',ok));
try{
 const chrome=[process.env.REALS_BROWSER,process.env.ProgramFiles+'/Google/Chrome/Application/chrome.exe',process.env['ProgramFiles(x86)']+'/Microsoft/Edge/Application/msedge.exe','/usr/bin/chromium','/usr/bin/google-chrome'].find(p=>p&&existsSync(p));
 nav=await puppeteer.launch({executablePath:chrome,headless:true,protocolTimeout:7200000,args:['--enable-gpu','--ignore-gpu-blocklist','--hide-scrollbars','--js-flags=--expose-gc',...(process.platform==='win32'?['--use-angle=d3d11']:[])]});
 const page=await nav.newPage();
 page.on('pageerror',m=>console.error('Error en escena',m.message));
 page.on('console',m=>{if(m.type()==='error'||m.type()==='warn')console.error(m.text().slice(0,280))});
 page.on('requestfailed',q=>console.error('Fallo de carga',q.url().split('/').slice(3).join('/')));
 await page.goto('http://127.0.0.1:'+srv.address().port+'/');
 await page.waitForFunction('window.ready || window.fallo',{timeout:90000});
 const err=await page.evaluate(()=>window.fallo);if(err)throw Error(err);
 console.log(await page.evaluate(()=>{let gl=window.nucleo.renderer.getContext();return gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}));
 if(fotos){
  for (const t of fotos.split(',').map(Number)){
    if(!(t>=0&&t<120)) throw Error('Tiempo de cuadro inválido');
    let jpg=await page.evaluate(t=>{window.pelicula.en(t);return document.getElementById('cine').toDataURL('image/jpeg',.91).split(',')[1]},t);
    writeFileSync(join(carpeta,t.toFixed(2).padStart(6,'0')+'.jpg'),Buffer.from(jpg,'base64'));
  }
  console.log('Muestras',fotos.split(',').length,carpeta);
 } else {
  const exe=process.env.REALS_FFMPEG||execFileSync('python',['-B','-c','from reals.motor import ffmpeg;print(ffmpeg())'],{cwd:raiz,encoding:'utf8'}).trim();
  const frames=Math.round((end-begin)*fps), t0=Date.now();
  ff=spawn(exe,['-hide_banner','-loglevel','error','-n','-f','rawvideo','-pix_fmt','yuv420p','-s',width+'x'+height,'-r','30','-i','pipe:0','-an','-c:v','libx264','-crf','15','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-g','60','-threads','6',video],{windowsHide:true,stdio:['pipe','ignore','pipe']});
  ff.stdin.on('error',e=>errorFF=e.message);ff.stderr.on('data',d=>log+=d);final=once(ff,'close');
  await page.exposeFunction('avance',i=>console.log('Cuadro',i,'de',frames,'·',((Date.now()-t0)/1000).toFixed(1),'s'));
  const timer=setInterval(()=>console.log('Render',n,'/',frames,'·',Math.round((Date.now()-t0)*.001)+'s'),20000);
  try{
   await page.evaluate(async(args)=>(await import('motor/cuadros.js')).mandar(args),{de:begin,cuadros:frames,CPS:fps});
   ff.stdin.end();const [code]=await final;
   if(code||errorFF||n!==frames)throw Error('Revisar captura '+n+' '+errorFF+' '+log.slice(-400));
  }finally{clearInterval(timer)}
  console.log('Render completo',n,'cuadros en',((Date.now()-t0)/1000).toFixed(1)+'s');
 }
}finally{if(ff&&ff.exitCode===null)ff.kill();await nav?.close();srv.close();srv.closeAllConnections()}
